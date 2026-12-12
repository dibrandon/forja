"""Alta de lotes y validación de su DAG.

Precedente: DW Forge (central-agentes-lab),
088d77b89808a763be3d874a330ff079ef1e2c00, job_store.py:106–121,214–274:
precedencias persistidas en SQLite y espera por predecesores.
"""

from __future__ import annotations

from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
import sqlite3
from sys import float_info

from . import MissionError, claude
from .db import (
    append_event,
    json_object,
    local_path,
    mission_transaction,
    read_mission,
    validate_id,
    validate_sha,
)


_AGENT_EXECUTORS = {
    "claude": ("manual", "claude"), "manual": ("manual",), "codex": ("codex",), "shell": ("shell",),
}
AGENT_EXECUTORS = ("codex", "claude")  # ejecutores con agente, concesión y admisión por cuota


@dataclass(frozen=True)
class _Task:
    id: str
    block_id: str
    base_sha: str
    agent: str
    executor: str
    priority: int
    idempotent: bool
    max_attempts: int
    config_json: str
    depends_on: tuple[str, ...]


def _text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise MissionError(f"{field} debe ser texto no vacío")
    return value


def _executable(value: object) -> str:
    executable = _text(value, "ejecutable")
    if not Path(executable).is_absolute():
        raise MissionError("El ejecutable debe tener una ruta absoluta")
    return str(local_path(executable))


def _relative(value: str, scope: Path) -> str:
    path = Path(value)
    return (path if path.is_absolute() else scope / path).relative_to(scope).as_posix()


def _outputs(value: object, scope: Path, write_root: Path) -> list[dict]:
    if not isinstance(value, list):
        raise MissionError("outputs debe ser una lista de rutas y tipos")
    outputs = []
    seen = set()
    for output in value:
        if not isinstance(output, dict) or output.keys() != {"path", "kind"}:
            raise MissionError("Cada salida requiere path y kind")
        path = _text(output["path"], "path")
        resolved = local_path(path, root=scope)
        if not resolved.is_relative_to(write_root) or resolved == write_root:
            raise MissionError("La salida queda fuera de la raíz de escritura")
        if resolved in seen:
            raise MissionError("Hay una ruta de salida repetida")
        seen.add(resolved)
        outputs.append({"path": _relative(path, scope), "kind": _text(output["kind"], "kind")})
    return outputs


def _task_config(value: object, executor: str, scope: Path) -> str:
    common = {"cwd", "write_root", "timeout"}
    required = {
        "manual": set(),
        "shell": common | {"argv"},
        "codex": common | {"executable", "brief", "model", "effort"},
        "claude": common | {"executable", "brief", "model"},
    }[executor]
    optional = {"outputs"}
    if executor == "claude":
        optional |= {"effort", "permission_mode", "tools", "allowed_tools", "max_budget_usd"}
    if not isinstance(value, dict) or not required <= value.keys() <= required | optional:
        raise MissionError(f"Campos de configuración inválidos para {executor}")

    config = value.copy()
    write_root = scope
    if executor != "manual":
        write_root = local_path(config["write_root"], root=scope)
        cwd = local_path(config["cwd"], root=scope)
        if not write_root.is_dir() or not cwd.is_dir() or not cwd.is_relative_to(write_root):
            raise MissionError("cwd y write_root deben ser directorios y cwd debe quedar dentro de write_root")
        config.update(write_root=str(write_root), cwd=str(cwd))
        timeout = config["timeout"]
        if type(timeout) not in (int, float) or not 0 < timeout <= float_info.max:
            raise MissionError("timeout debe ser un número de segundos positivo y finito")
    if executor == "shell":
        argv = config["argv"]
        if not isinstance(argv, list) or not argv or any(
            not isinstance(arg, str) or "\0" in arg for arg in argv
        ):
            raise MissionError("argv debe ser una lista no vacía de argumentos de texto")
        config["argv"] = [_executable(argv[0]), *argv[1:]]
    if executor == "codex":
        brief = _text(config["brief"], "brief")
        if not local_path(brief, root=scope).is_file():
            raise MissionError("brief debe referenciar un archivo de la misión")
        config.update(
            executable=_executable(config["executable"]), brief=_relative(brief, scope),
            model=_text(config["model"], "model"), effort=_text(config["effort"], "effort"),
        )
    if executor == "claude":
        brief = _text(config["brief"], "brief")
        if not local_path(brief, root=scope).is_file():
            raise MissionError("brief debe referenciar un archivo de la misión")
        config = claude.validate_config(config)
        if config["executable"] != "auto":
            config["executable"] = _executable(config["executable"])
        config["brief"] = _relative(brief, scope)
    config["outputs"] = _outputs(config.get("outputs", []), scope, write_root)
    return json_object(config, "config")


def _parse_task(raw: object, scope: Path) -> _Task:
    required = {"id", "block_id", "base_sha", "agent", "executor"}
    optional = {"priority", "idempotent", "max_attempts", "depends_on", "config"}
    if not isinstance(raw, dict) or not required <= raw.keys() <= required | optional:
        raise MissionError("Campos de tarea inválidos")
    task_id = validate_id(raw["id"], "id de tarea")
    agent, executor = raw["agent"], raw["executor"]
    if not isinstance(agent, str) or executor not in _AGENT_EXECUTORS.get(agent, ()):
        raise MissionError(f"{task_id}: asignación de agente y ejecutor inválida")
    if executor in AGENT_EXECUTORS and task_id == "all":
        raise MissionError(f"El ID all está reservado para la concesión global de {executor}")
    priority = raw.get("priority", 0)
    attempts = raw.get("max_attempts", 1)
    idempotent = raw.get("idempotent", False)
    if type(priority) is not int or not -(2**63) <= priority < 2**63:
        raise MissionError(f"{task_id}: priority debe ser un entero SQLite")
    if type(attempts) is not int or not 1 <= attempts < 2**63:
        raise MissionError(f"{task_id}: max_attempts debe ser un entero positivo")
    if type(idempotent) is not bool:
        raise MissionError(f"{task_id}: idempotent debe ser booleano")
    depends_on = raw.get("depends_on", [])
    if not isinstance(depends_on, list):
        raise MissionError(f"{task_id}: depends_on debe ser una lista de IDs")
    dependencies = tuple(validate_id(dep, "id de predecesora") for dep in depends_on)
    if len(set(dependencies)) != len(dependencies):
        raise MissionError(f"{task_id}: predecesora repetida")
    try:
        config = _task_config(raw.get("config", {}), executor, scope)
    except MissionError as exc:
        raise MissionError(f"{task_id}: {exc}") from exc
    return _Task(
        task_id, validate_id(raw["block_id"], "id de bloque"), validate_sha(raw["base_sha"]),
        agent, executor, priority, idempotent, attempts, config, dependencies,
    )


def _validate_graph(conn: sqlite3.Connection, tasks: list[_Task]) -> None:
    graph = {row["id"]: [] for row in conn.execute("SELECT id FROM task")}
    for row in conn.execute("SELECT task_id, prerequisite_id FROM dependency"):
        graph[row["task_id"]].append(row["prerequisite_id"])
    for task in tasks:
        if task.id in graph:
            raise MissionError(f"ID de tarea repetido: {task.id}")
        graph[task.id] = task.depends_on
    for task_id, dependencies in graph.items():
        for dependency in dependencies:
            if dependency not in graph:
                raise MissionError(f"{task_id}: predecesora inexistente: {dependency}")
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        raise MissionError("Ciclo de precedencias: " + " → ".join(exc.args[1])) from exc


def add_tasks(path: str | Path, mission_id: str, batch: list[dict]) -> None:
    """Registra una lista de tareas en orden de alta y confirma el lote completo."""
    if not isinstance(batch, list) or not batch:
        raise MissionError("El lote debe ser una lista no vacía de tareas")
    with mission_transaction(path, mission_id) as conn:
        scope = Path(read_mission(conn)["scope_root"])
        tasks = [_parse_task(raw, scope) for raw in batch]
        _validate_graph(conn, tasks)
        conn.executemany(
            """INSERT INTO task
               (id, block_id, base_sha, agent, executor, state, priority, idempotent, max_attempts, config_json)
               VALUES (?, ?, ?, ?, ?, 'pending', ?, ?, ?, ?)""",
            (
                (task.id, task.block_id, task.base_sha, task.agent, task.executor, task.priority,
                 task.idempotent, task.max_attempts, task.config_json)
                for task in tasks
            ),
        )
        conn.executemany(
            "INSERT INTO dependency (task_id, prerequisite_id) VALUES (?, ?)",
            ((task.id, dependency) for task in tasks for dependency in task.depends_on),
        )
        for task in tasks:
            append_event(conn, "task_added", {"depends_on": list(task.depends_on)}, task_id=task.id)
