"""Comandos de especificaciones y sincronización de FORJA."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys

from forja.mission import MissionError
from forja.mission.db import mission_path, validate_id, validate_sha

from . import openspec, tasks


_READ_ONLY = {
    "--version", "--help", "help", "list", "show", "validate", "status", "instructions", "schemas", "templates",
}


def _json(value) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def _emit(result) -> int:
    print(result.stdout, end="")
    print(result.stderr, end="", file=sys.stderr)
    return result.returncode


def _setup(args) -> int:
    pin = openspec.read_pin()
    errors = []
    node = None
    try:
        node = openspec.probe_node()
        openspec.check_node(node, pin)
    except openspec.OpenSpecError as exc:
        errors.append(str(exc))

    installed = False
    if not args.check and not errors:
        try:
            installed = openspec.install_managed(pin, node)
        except (openspec.OpenSpecError, OSError) as exc:
            errors.append(str(exc))
    installation, rejected = openspec.resolve_installation(pin)
    if installation is None:
        errors.append(f"OpenSpec {pin.version} no está disponible. Ejecuta forja setup")
    if args.json:
        print(_json({
            "version": pin.version,
            "node": {"path": str(node.path), "version": node.version} if node else None,
            "node_engine": pin.node_engine,
            "installation": {"path": str(installation.path), "source": installation.source}
            if installation else None,
            "managed_path": str(pin.install_dir),
            "installed": installed,
            "rejected": rejected,
            "errors": errors,
        }), end="")
    else:
        print(f"Node {node.version} · {node.path}" if node else "Node no disponible")
        print(f"OpenSpec fijado {pin.version} · Node {pin.node_engine}")
        if installation:
            print(f"OpenSpec disponible · {installation.source} · {installation.path}")
        if installed:
            print(f"Instalación gestionada creada en {pin.install_dir}")
        for line in rejected + errors:
            print(line, file=sys.stderr)
    return int(bool(errors))


def _root(value: str | None) -> Path:
    if value is not None:
        root = Path(value).resolve(strict=True)
        if not root.is_dir():
            raise ValueError(f"La raíz de proyecto no es un directorio: {root}")
        return root
    cwd = Path.cwd()
    return next((path for path in (cwd, *cwd.parents) if (path / ".git").exists()), cwd)


def _change_name(value: str) -> str:
    if value.lower() == "archive":
        raise ValueError("archive es un directorio reservado de OpenSpec")
    return validate_id(value, "nombre de cambio")


def _change_dir(root: Path, name: str) -> Path:
    directory = root / "openspec" / "changes" / _change_name(name)
    if directory.resolve() != directory:
        raise tasks.TaskInputError(f"El directorio del cambio debe estar en su ruta canónica: {directory}")
    return directory


def _task_file(root: Path, name: str) -> Path:
    path = _change_dir(root, name) / "tasks.md"
    if path.is_symlink():
        raise tasks.TaskInputError(f"tasks.md no puede ser un enlace simbólico: {path}")
    if not path.resolve().is_relative_to(root):
        raise tasks.TaskInputError(f"El archivo de tareas queda fuera del proyecto: {path}")
    return path


def _states(root: Path, args, name: str, *, strict: bool = True) -> dict[str, str] | None:
    mission_id = args.mission or name
    path = mission_path(mission_id, args.db)
    if path.exists():
        return tasks.task_states(path, mission_id, root)
    if strict:
        _require_explicit_base(args, mission_id, path)
    return None


def _require_explicit_base(args, mission_id: str, path: Path) -> None:
    # Una base pedida de forma explícita y ausente no equivale a «cambio sin misión» (REV2 N1).
    if args.db or args.mission:
        raise tasks.TaskInputError(f"No se encontró la base de la misión {mission_id}: {path}")


def _line_numbers(boxes) -> str:
    return ", ".join(str(box.line) for box in boxes)


def _sync(root, args) -> int:
    document = tasks.TaskFile.read(_task_file(root, args.name))
    linked = any(box.ids for box in document.checkboxes)
    # Con enlaces se proyecta; sin enlaces, una base pedida explícitamente debe existir (REV3-3).
    states = _states(root, args, args.name) if linked or args.db or args.mission else None
    projection = tasks.project(document, states)
    if projection.conflicts:
        print(f"Conflictos en tasks.md, líneas {_line_numbers(projection.conflicts)}", file=sys.stderr)
        return 2
    if args.write:
        projection.apply(document)
        print(f"Casillas sincronizadas: {len(projection.pending)}")
        return 0
    print(f"Casillas pendientes de sincronizar: {len(projection.pending)}")
    return projection.code


def _plan(root, args) -> int:
    base = validate_sha(args.base_sha)
    document = tasks.TaskFile.read(_task_file(root, args.name))
    batch, edits = tasks.plan(document, base)
    data = _json(batch)
    if not batch:
        if args.output is None:
            print(data, end="", flush=True)
        print("No hay tareas nuevas para el lote", file=sys.stderr)
        return 0
    if args.output is None:
        print(data, end="", flush=True)
    else:
        output = Path(args.output).absolute()
        if output.resolve() == document.path.resolve() or (
            output.exists() and output.samefile(document.path)
        ):
            raise tasks.TaskInputError("--output debe ser distinto de tasks.md")
        try:
            if not args.force and os.path.lexists(output):
                raise FileExistsError(output)
            tasks.atomic_write(output, data.encode("utf-8"), replace=args.force)
        except FileExistsError as exc:
            raise tasks.TaskInputError(f"El archivo {output} ya existe. Usa --force para reemplazarlo") from exc
    if args.write:
        document.write(edits)
    return 0


def _archive(root, args) -> int:
    name = _change_name(args.name)
    _change_dir(root, name)
    states = _states(root, args, name, strict=False)
    runtime = openspec.resolve_openspec()
    validated = _emit(runtime.run(
        ["validate", name, "--strict", "--type", "change", "--no-interactive"], cwd=root,
    ))
    if validated:
        return validated
    result = runtime.run(["status", "--change", name, "--json"], cwd=root)
    if result.returncode:
        return _emit(result)
    print(result.stderr, end="", file=sys.stderr)
    status = json.loads(result.stdout)
    if not isinstance(status, dict) or status.get("changeName") != name or not isinstance(status.get("schemaName"), str):
        raise openspec.OpenSpecError("OpenSpec no devolvió el esquema del cambio solicitado")
    if status["schemaName"] != "spec-driven":
        raise tasks.TaskInputError(f"El archivo requiere el esquema spec-driven. Esquema del cambio: {status['schemaName']}")
    if (root / "openspec" / "schemas" / "spec-driven").exists():
        # Una definición local puede redefinir el seguimiento con el mismo nombre (REV2 N2).
        raise tasks.TaskInputError("El archivo requiere el esquema spec-driven incorporado; "
                                   "el proyecto define uno local en openspec/schemas/spec-driven")
    if openspec.user_schema_dir("spec-driven").exists():
        # También un esquema de usuario en el área aislada tendría precedencia (REV3-1).
        raise tasks.TaskInputError("El archivo requiere el esquema spec-driven incorporado; hay uno de "
                                   f"usuario en {openspec.user_schema_dir('spec-driven')}")
    if states is None:
        _require_explicit_base(args, args.mission or name, mission_path(args.mission or name, args.db))
    document = tasks.TaskFile.read(_task_file(root, name))
    projection = tasks.project(document, states)
    if projection.incomplete:
        ids = sorted({task_id for box in projection.incomplete for task_id in box.ids
                      if states[task_id] != "completed"})
        print(f"Tareas enlazadas sin completar: {', '.join(ids)}", file=sys.stderr)
        return 2
    # Cola drenada: sin tareas pendientes, listas, en curso ni bloqueadas. Una fallida es terminal
    # (la sustituye su replanificación y el informe la conserva); las enlazadas exigen `completed`.
    active = sorted(task_id for task_id, state in (states or {}).items()
                    if state in ("pending", "ready", "running", "blocked"))
    if active:
        print(f"La cola de misión tiene tareas abiertas: {', '.join(active)}", file=sys.stderr)
        return 2
    open_boxes = [box for box in document.checkboxes if not box.ids and not box.checked]
    if open_boxes:
        print(f"Casillas abiertas en tasks.md, líneas {_line_numbers(open_boxes)}", file=sys.stderr)
        return 2
    projection.apply(document)
    return _emit(runtime.run(["archive", name, "-y"], cwd=root))


def _local_status(root: Path, args, name: str) -> dict:
    path = _task_file(root, name)
    document = tasks.TaskFile.read(path) if path.exists() else None
    boxes = document.checkboxes if document else ()
    linked = sum(bool(box.ids) for box in boxes)
    drift = {"available": document is not None, "pending": [], "conflicts": [], "error": None}
    error = None
    states = None
    try:
        states = _states(root, args, name)
        if document:
            projection = tasks.project(document, states)
            drift["pending"] = [box.line for box in projection.pending]
            drift["conflicts"] = [box.line for box in projection.conflicts]
    except (MissionError, OSError, ValueError, RuntimeError) as exc:
        error = str(exc)
    return {
        "level": "misión" if states is not None or linked or error else "cambio",
        "mission_id": (args.mission or name) if states is not None or linked or error else None,
        "queue": dict(sorted(Counter(states.values()).items())) if states is not None else None,
        "tasks": {"total": len(boxes), "checked": sum(box.checked for box in boxes), "linked": linked,
                  "drift": None if error else drift, **({"error": error} if error else {})},
    }


def _status(root, args) -> int:
    runtime = openspec.resolve_openspec()
    target = ["--change", _change_name(args.name)] if args.name else ["--all"]
    result = runtime.run(["status", *target, "--json"], cwd=root)
    if result.returncode:
        return _emit(result)
    print(result.stderr, end="", file=sys.stderr)
    try:
        payload = json.loads(result.stdout)
        changes = [payload] if args.name else payload["changes"]
        names = [entry["changeName"] for entry in changes]
        if not isinstance(changes, list) or not all(isinstance(name, str) for name in names):
            raise TypeError("lista de cambios inválida")
        if args.name and names != [args.name]:
            raise ValueError("el cambio devuelto no coincide con el solicitado")
    except (ValueError, KeyError, TypeError) as exc:
        raise openspec.OpenSpecError(f"OpenSpec devolvió un estado JSON inesperado: {exc}") from exc
    if len(changes) > 1 and (args.mission or args.db):
        raise ValueError("Indica el nombre del cambio para consultar estado con --mission o --db")
    for entry, name in zip(changes, names):
        entry["forja"] = _local_status(root, args, name)
    code = 3 if args.name and changes[0]["forja"]["tasks"]["drift"] is None else 0
    if args.json:
        print(_json(payload), end="")
        return code
    if not changes:
        print("No hay cambios activos")
    for entry in changes:
        local = entry["forja"]
        print(f"{entry['changeName']} · nivel {local['level']}")
        for artifact in entry.get("artifacts", []):
            print(f"  {artifact['id']}: {artifact['status']}")
        if local["queue"] is not None:
            counts = ", ".join(f"{state} {count}" for state, count in local["queue"].items())
            print(f"  Cola {local['mission_id']} · {counts or 'sin tareas'}")
        info = local["tasks"]
        drift = info["drift"]
        if drift is None:
            print("  Deriva: desconocida")
            print(f"  {info['error']}")
        elif drift["available"]:
            print(f"  Casillas marcadas: {info['checked']}/{info['total']} · enlazadas {info['linked']}")
            print(f"  Deriva: {len(drift['pending'])} pendientes · {len(drift['conflicts'])} conflictos")
        else:
            print("  tasks.md todavía no está disponible")
    return code


def _delegate(root, args) -> int:
    command = args.change_command
    flags = ["--json"] if args.json else []
    directory = None
    if command == "new":
        directory = _change_dir(root, args.name)
        flags = [*(["--description", args.description] if args.description is not None else []), *flags]
        argv = ["new", "change", _change_name(args.name), *flags]
    elif command == "list":
        argv = ["list", *(["--specs"] if args.specs else []), *flags]
    elif command == "instructions":
        argv = ["instructions", args.artifact, "--change", _change_name(args.name), *flags]
    elif command == "show":
        argv = ["show", validate_id(args.name, "nombre de cambio o spec"), "--no-interactive", *flags]
        if args.type:
            argv.extend(["--type", args.type])
    else:
        target = ["--all"] if args.all else [validate_id(args.name, "nombre de cambio o spec")]
        argv = ["validate", *target, "--strict", "--no-interactive", *flags]
    result = openspec.resolve_openspec().run(argv, cwd=root)
    if directory is not None and not result.returncode:
        if not directory.is_dir() or directory.resolve() != directory:
            raise openspec.OpenSpecError(f"OpenSpec no creó el cambio en {directory}")
    return _emit(result)


def _change(args) -> int:
    try:
        return args.handler(_root(args.root), args)
    except (MissionError, OSError, ValueError, RuntimeError) as exc:
        print(f"forja change {args.change_command}: {exc}", file=sys.stderr)
        return 3


def _setup_command(args) -> int:
    try:
        return _setup(args)
    except (OSError, ValueError, RuntimeError) as exc:
        if args.json:
            print(_json({"errors": [str(exc)]}), end="")
        else:
            print(f"forja setup: {exc}", file=sys.stderr)
        return 1


def _passthrough(args) -> int:
    argv = args.argv[1:] if args.argv[:1] == ["--"] else args.argv
    try:
        if not argv or argv[0] not in _READ_ONLY or (argv[0].startswith("--") and len(argv) != 1):
            raise ValueError("Solo se admiten comandos de diagnóstico de lectura. Usa forja change")
        if any(arg.split("=", 1)[0] in ("--store", "--store-path") for arg in argv[1:]):
            raise ValueError("El diagnóstico usa la raíz local. Consulta forja change")
        return _emit(openspec.resolve_openspec().run(argv, cwd=_root(None)))
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"forja openspec: {exc}", file=sys.stderr)
        return 3


def _common(parser, *, defaults=None):
    parser.add_argument("--root", metavar="PATH", default=defaults, help="raíz del proyecto")
    parser.add_argument("--mission", metavar="ID", default=defaults, help="ID de misión (por defecto, el cambio)")
    parser.add_argument("--db", metavar="PATH", default=defaults, help="ruta de la base SQLite local")


def register_change(subparsers):
    setup = subparsers.add_parser("setup", help="instalar el OpenSpec fijado en FORJA_HOME")
    setup.add_argument("--check", action="store_true", help="comprobar Node y OpenSpec sin escribir")
    setup.add_argument("--json", action="store_true", help="mostrar el diagnóstico en JSON")
    setup.set_defaults(func=_setup_command)

    change = subparsers.add_parser("change", help="operar cambios y especificaciones con FORJA")
    _common(change)
    commands = change.add_subparsers(dest="change_command", required=True)

    def command(name, help_text, *, handler=_delegate, named=False, json_flag=False):
        parser = commands.add_parser(name, help=help_text, description=help_text)
        _common(parser, defaults=argparse.SUPPRESS)
        if named:
            parser.add_argument("name", metavar="NOMBRE")
        if json_flag:
            parser.add_argument("--json", action="store_true", help="mostrar la salida en JSON")
        parser.set_defaults(func=_change, handler=handler)
        return parser

    command("new", "crear un cambio", named=True, json_flag=True).add_argument("--description", metavar="TEXTO")
    command("list", "listar cambios o specs", json_flag=True).add_argument("--specs", action="store_true")
    command("show", "mostrar un cambio o una spec", named=True, json_flag=True).add_argument(
        "--type", choices=("change", "spec"), help="tipo de artefacto cuando el nombre es ambiguo",
    )
    instructions = command("instructions", "obtener la guía de un artefacto", json_flag=True)
    instructions.add_argument("artifact", metavar="ARTEFACTO")
    instructions.add_argument("--change", dest="name", metavar="NOMBRE", required=True)
    command("status", "consultar artefactos, cola y deriva de casillas", handler=_status, json_flag=True).add_argument(
        "name", nargs="?", metavar="NOMBRE",
    )
    validate = command("validate", "validar en modo estricto", json_flag=True)
    target = validate.add_mutually_exclusive_group(required=True)
    target.add_argument("name", nargs="?", metavar="NOMBRE")
    target.add_argument("--all", action="store_true", help="validar todos los cambios y specs")
    plan = command("plan", "generar un lote de misión desde tasks.md", handler=_plan, named=True)
    plan.add_argument("--base-sha", required=True, metavar="SHA")
    plan.add_argument("--output", metavar="PATH", help="guardar el lote JSON (por defecto, salida estándar)")
    plan.add_argument("--force", action="store_true", help="permitir que --output reemplace un lote existente")
    plan.add_argument("--write", action="store_true", help="añadir los enlaces a tasks.md")
    command("sync", "proyectar el avance de SQLite en tasks.md", handler=_sync, named=True).add_argument(
        "--write", action="store_true", help="marcar casillas sincronizables",
    )
    command("archive", "archivar un cambio validado con todas sus casillas hechas", handler=_archive, named=True)

    diagnostic = subparsers.add_parser("openspec", help="ejecutar el OpenSpec fijado para diagnóstico",
                                      usage="forja openspec -- ARGS")
    diagnostic.add_argument("argv", nargs=argparse.REMAINDER, metavar="ARGS")
    diagnostic.set_defaults(func=_passthrough)
