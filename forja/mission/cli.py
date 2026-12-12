"""Comandos de misión sobre el almacén, el runner y las vistas de FORJA."""

import json
from pathlib import Path
import sqlite3
import sys

from . import MissionError, codex, process, quota, shell
from .db import init_mission, local_path, private_directory, read_mission, validate_id
from .evidence import collect_outputs
from .handoff import build_handoff, verified_input_ids
from .plan import add_tasks
from .report import mission_report
from .runner import run_mission
from .state import task_row
from .store import MissionStore, unmet_dependencies


_RUN_MESSAGES = (
    "Todas las tareas están completadas",
    "Hay tareas fallidas o canceladas",
    "Hay un bloqueo persistente",
    "Queda trabajo en espera",
    "La base ya tiene un runner activo",
)
_OPERATOR = "forja:operador"


def _read_json(path, role):
    source = local_path(path)
    try:
        return json.loads(source.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise MissionError(f"{role}: JSON inválido (línea {exc.lineno}, columna {exc.colno})") from exc
    except (ValueError, RecursionError) as exc:
        raise MissionError(f"{role}: se requiere un documento JSON en UTF-8") from exc
    except OSError as exc:
        raise MissionError(f"{role}: no se pudo leer el archivo") from exc


def _print_json(document):
    print(json.dumps(document, indent=2, ensure_ascii=False))


def _init(store, args):
    init_mission(store.path, store.mission_id, _read_json(args.manifest, "Manifiesto"))
    print(f"Misión {store.mission_id} registrada")


def _add(store, args):
    batch = _read_json(args.file, "Lote")
    add_tasks(store.path, store.mission_id, batch)
    print(f"Tareas registradas: {len(batch)}")


def _status_document(conn):
    mission = read_mission(conn)
    unmet = {}
    for row in unmet_dependencies(conn):
        dependency = {field: row[field] for field in ("prerequisite_id", "state", "block_reason")}
        unmet.setdefault(row["task_id"], []).append(dependency)

    tasks = []
    for row in conn.execute(
        "SELECT id, block_id, base_sha, agent, executor, state, priority, block_reason "
        "FROM task ORDER BY seq"
    ):
        task = dict(row)
        task["unmet_dependencies"] = unmet.get(task["id"], [])
        task["waiting"] = None
        if task["state"] in ("pending", "ready"):
            if task["unmet_dependencies"]:
                task["waiting"] = "dependencies"
            elif task["executor"] == "manual":
                task["waiting"] = "manual"
            elif mission["paused"]:
                task["waiting"] = "paused"
        tasks.append(task)
    return {
        "schema": "forja.mission-status/1",
        "mission_id": mission["id"],
        "base_sha": mission["base_sha"],
        "paused": bool(mission["paused"]),
        "event_seq": conn.execute("SELECT COALESCE(MAX(seq), 0) FROM event").fetchone()[0],
        "tasks": tasks,
    }


def _status(store, args):
    with store.read() as conn:
        status = _status_document(conn)
    if args.json:
        _print_json(status)
        return
    admission = "pausada" if status["paused"] else "activa"
    print(f"Misión {store.mission_id} · admisión {admission} · evento {status['event_seq']}")
    for task in status["tasks"]:
        details = []
        if task["block_reason"] is not None:
            details.append(f"bloqueo {task['block_reason']}")
        if task["waiting"] == "manual":
            details.append("espera cierre manual")
        if task["unmet_dependencies"]:
            deps = ", ".join(
                f"{dep['prerequisite_id']} ({dep['state']})" for dep in task["unmet_dependencies"]
            )
            details.append(f"depende de {deps}")
        print(" · ".join([f"{task['id']} {task['state']}", *details]))


def _run(store, args):
    grants = args.allow_codex
    if "all" in grants and grants != ["all"]:
        raise MissionError("Usa --allow-codex all por sí solo o indica IDs de tarea")
    code = run_mission(store, allow_codex="all" if grants == ["all"] else grants)
    print(f"Misión {store.mission_id} · {_RUN_MESSAGES[code]}")
    return code


def _set_paused(store, args):
    paused = args.mission_command == "pause"
    store.set_paused(paused, args.reason)
    print("Admisión pausada" if paused else "Admisión reanudada")


def _handoff(store, args):
    _print_json(build_handoff(store, args.task))


def _complete(store, args):
    with store.read() as conn:
        task = task_row(conn, args.task)
        mission = read_mission(conn)
    if task["executor"] != "manual":
        raise MissionError("Solo se pueden cerrar manualmente tareas del ejecutor manual")
    outputs = collect_outputs(mission, task, authority=_OPERATOR, paths=args.evidence)
    inputs = verified_input_ids(build_handoff(store, args.task))
    store.complete_manual(args.task, evidence=outputs, input_ids=inputs)
    print(f"Tarea {args.task} completada")


def _reconciliation_evidence(store, args):
    if not args.evidence:
        return ()
    with store.read() as conn:
        mission = read_mission(conn)
        task = dict(task_row(conn, args.task))
    scope = Path(mission["scope_root"])
    outputs = []
    paths = set()
    for value in args.evidence:
        resolved = local_path(value, root=scope)
        if resolved in paths:
            raise MissionError("Evidencia de reconciliación repetida")
        paths.add(resolved)
        path = Path(value)
        relative = (path if path.is_absolute() else scope / path).relative_to(scope)
        outputs.append({"path": relative.as_posix(), "kind": "reconciliation"})
    # El contrato temporal aplica el mismo verificador y la raíz del plan. El plan de
    # salidas permanece intacto y estas referencias solo se guardan en el evento.
    config = json.loads(task["config_json"])
    task["config_json"] = json.dumps({**config, "outputs": outputs})
    return collect_outputs(mission, task, authority=_OPERATOR)


def _check_quota(mission):
    decision = quota.admit("codex", json.loads(mission["quota_policy_json"]))
    if decision["code"] != 0:
        raise MissionError(f"Cuota: {decision['reason']}")
    return decision


def _verify_block(store, blocked):
    task = blocked.task
    cause = task["block_reason"]
    if cause in ("process_uncertain", "effect_uncertain"):
        # El almacén exige reconciliación y, si procede, el recibo de fin del árbol.
        return True

    with store.read() as conn:
        mission = read_mission(conn)
        attempt = None
        if cause == "evidence":
            attempt = conn.execute(
                "SELECT a.usage_json FROM event e JOIN attempt a ON e.attempt_id = a.id WHERE e.seq = ?",
                (blocked.event_seq,),
            ).fetchone()
    if cause in ("evidence", "profile"):
        handoff = build_handoff(store, task["id"])
        verified_input_ids(handoff)
    if attempt is not None and json.loads(attempt["usage_json"] or "{}").get("process_status") != "not_started":
        collect_outputs(mission, task, authority=_OPERATOR)

    config = json.loads(task["config_json"])
    scope = Path(mission["scope_root"])
    if cause == "quota":
        _check_quota(mission)
    elif cause == "profile":
        decision = _check_quota(mission)
        profile = codex.qualify(config, scope)
        codex.prepare(config, scope, handoff, qualification=profile, quota=decision)
    elif cause == "scope":
        if task["executor"] == "codex":
            codex.qualify(config, scope)
        else:
            shell.prepare(config, scope)
    elif cause == "supervisor":
        qualification = process.qualify(private_directory(store.path))
        if qualification.qualified is not True:
            raise MissionError(qualification.reason)
    elif cause == "process_receipt":
        receipt = process.prepare_receipt(private_directory(store.path))
        Path(receipt).unlink()
    elif cause != "evidence":
        raise MissionError("No hay una comprobación para la causa de este bloqueo")
    return True


def _reconcile(store, args):
    evidence = _reconciliation_evidence(store, args)
    action = store.resolve if args.mission_command == "resolve" else store.cancel
    action(
        args.task, args.reason, evidence=evidence, prove_end=process.prove_end,
        verify=lambda blocked: _verify_block(store, blocked),
    )
    state = "desbloqueada" if args.mission_command == "resolve" else "cancelada"
    print(f"Tarea {args.task} {state}")


def _report(store, args):
    markdown = mission_report(store, output=args.output)
    if args.output is None:
        print(markdown, end="")
    else:
        print("Informe guardado en el área privada de la misión")


def _dispatch(args):
    try:
        if hasattr(args, "task"):
            validate_id(args.task, "id de tarea")
        store = MissionStore(args.db, args.mission_id)
        return args.mission_handler(store, args) or 0
    except (MissionError, FileNotFoundError) as exc:
        detail = str(exc)
    except OSError as exc:
        detail = f"Error de E/S ({exc.winerror if hasattr(exc, 'winerror') else exc.errno})"
    except sqlite3.Error as exc:
        detail = f"Error de SQLite ({getattr(exc, 'sqlite_errorname', type(exc).__name__)})"
    except (ValueError, RuntimeError):
        detail = "Formato o ruta de misión inválidos"
    print(f"forja mission {args.mission_command}: {detail}", file=sys.stderr)
    return 2


def register_mission(subparsers):
    mission = subparsers.add_parser("mission", help="registro y ejecución de misiones locales")
    mission.add_argument("--db", metavar="PATH", help="ruta de la base local fuera de Git")
    commands = mission.add_subparsers(dest="mission_command", required=True)

    def command(name, handler, help_text, *, task=False):
        parser = commands.add_parser(name, help=help_text, description=help_text)
        parser.add_argument("mission_id", metavar="ID", help="identificador de misión")
        if task:
            parser.add_argument("task", metavar="TASK", help="identificador de tarea")
        parser.set_defaults(func=_dispatch, mission_handler=handler)
        return parser

    command("init", _init, "registrar la misión").add_argument("--manifest", required=True, metavar="FILE")
    command("add", _add, "registrar un lote de tareas").add_argument("--file", required=True, metavar="FILE")
    command("status", _status, "consultar estado y causas de espera").add_argument("--json", action="store_true")
    command("run", _run, "ejecutar un ciclo finito").add_argument(
        "--allow-codex", action="append", default=[], metavar="TASK",
        help="conceder un intento a la tarea indicada, o usar all para todas las tareas Codex",
    )
    for name, description in (("pause", "pausar admisiones"), ("resume", "reanudar admisiones")):
        command(name, _set_paused, description).add_argument("--reason", required=True, metavar="TEXT")
    command("handoff", _handoff, "consultar las referencias de entrada", task=True)
    command("complete", _complete, "cerrar una tarea manual", task=True).add_argument(
        "--evidence", action="append", default=[], metavar="PATH",
        help="ruta de una salida declarada, una opción por salida",
    )
    for name, description in (("resolve", "resolver un bloqueo"), ("cancel", "cancelar una tarea")):
        operator = command(name, _reconcile, description, task=True)
        operator.add_argument("--reason", required=True, metavar="TEXT")
        operator.add_argument("--evidence", action="append", default=[], metavar="PATH",
                              help="archivo de reconciliación dentro del alcance de la tarea")
    command("report", _report, "emitir el informe Markdown").add_argument("--output", metavar="FILE")
