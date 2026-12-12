"""Contrato de transiciones de tareas e identidad de intentos.

Precedente: DW Forge (central-agentes-lab),
088d77b89808a763be3d874a330ff079ef1e2c00, job_store.py:354–389,404–557:
claim y final condicionado al dueño, historial y recuperación segura.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import re
import sqlite3
from uuid import uuid4

from . import MissionError
from .db import append_event, json_object


_TRANSITIONS = {
    "pending": {"ready", "cancelled"},
    "ready": {"running", "completed", "blocked", "cancelled"},
    "running": {"completed", "pending", "failed", "blocked"},
    "blocked": {"pending", "cancelled"},
}


@dataclass(frozen=True)
class Attempt:
    id: str
    task_id: str
    number: int
    run_id: str
    process_receipt: str | None = None


@dataclass(frozen=True)
class Evidence:
    """Metadatos de un archivo ya verificado por el adaptador de evidencias."""

    kind: str
    path: str
    sha256: str
    base_sha: str
    authority: str


@dataclass(frozen=True)
class Outcome:
    """Observaciones del ejecutor. Solo True constituye prueba afirmativa."""

    succeeded: bool
    process_ended: bool | None
    reason: str
    exit_code: int | None = None
    retryable: bool = True
    effect_uncertain: bool = False
    inputs_current: bool | None = None
    evidence: tuple[Evidence, ...] = ()
    usage: dict | None = None
    input_issue: str | None = None


def _now():
    return datetime.now(timezone.utc).isoformat()


def required_text(value, field):
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise MissionError(f"{field} debe ser texto no vacío")
    return value


def task_row(conn, task_id):
    task = conn.execute("SELECT * FROM task WHERE id = ?", (task_id,)).fetchone()
    if task is None:
        raise MissionError(f"Tarea desconocida: {task_id}")
    return task


def transition(conn, task, target, *, attempt=None, block=None, **data):
    """Aplica un arco legal y su evento dentro de la transacción del llamador."""
    previous = task["state"]
    if not conn.in_transaction:
        raise MissionError("La transición requiere una transacción")
    if target not in _TRANSITIONS.get(previous, ()) or (target == "blocked") != (block is not None):
        raise MissionError(f"Transición no permitida: {task['id']} de {previous} a {target}")
    changed = conn.execute(
        "UPDATE task SET state = ?, block_reason = ? WHERE id = ? AND state = ?",
        (target, block, task["id"], previous),
    )
    if changed.rowcount != 1:
        raise MissionError("El estado de la tarea cambió antes de la transición")
    if block is not None:
        data["block_reason"] = block
    append_event(
        conn, f"task_{target}", {"from": previous, "to": target, **data},
        task_id=task["id"], attempt_id=attempt.id if attempt else None,
    )


def latest_attempt(conn, task_id):
    return conn.execute(
        "SELECT * FROM attempt WHERE task_id = ? ORDER BY number DESC LIMIT 1", (task_id,)
    ).fetchone()


def attempt_ref(row):
    return Attempt(row["id"], row["task_id"], row["number"], row["run_id"], row["process_receipt"])


def insert_attempt(conn, task, run_id, *, completed=False, receipt=None, quota=None, started_at=None):
    """Inserta un intento. `started_at` solo se admite en un cierre manual que registró su inicio."""
    previous = latest_attempt(conn, task["id"])
    number = 1 if previous is None else previous["number"] + 1
    if number > task["max_attempts"]:
        raise MissionError("Límite de intentos agotado")
    if started_at is not None and not completed:
        raise MissionError("Solo un intento cerrado manualmente puede fijar su inicio")
    attempt = Attempt(str(uuid4()), task["id"], number, run_id, receipt)
    now = _now()
    conn.execute(
        """INSERT INTO attempt
           (id, task_id, number, run_id, state, started_at, finished_at, process_receipt, quota_json)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (attempt.id, attempt.task_id, number, run_id, "completed" if completed else "running",
         started_at or now, now if completed else None, receipt,
         json_object(quota, "cuota") if quota is not None else None),
    )
    return attempt


def close_attempt(conn, attempt, state, reason, *, exit_code=None, usage=None):
    changed = conn.execute(
        """UPDATE attempt SET state = ?, finished_at = ?, reason = ?, exit_code = ?, usage_json = ?
           WHERE id = ? AND run_id = ? AND state = 'running'""",
        (state, _now(), reason, exit_code, json_object(usage, "uso") if usage is not None else None,
         attempt.id, attempt.run_id),
    )
    if changed.rowcount != 1:
        raise MissionError("El intento cambió antes del cierre")


def retry_state(task, attempt, *, process_ended, interrupted=False, retryable=True, effect_uncertain=False):
    """Decide el destino de un fallo con las observaciones que se acreditaron."""
    if process_ended is not True:
        return "blocked", "process_uncertain"
    if effect_uncertain or (interrupted and not task["idempotent"]):
        return "blocked", "effect_uncertain"
    if retryable and task["idempotent"] and attempt.number < task["max_attempts"]:
        return "pending", None
    return "failed", None


def validate_evidence(task, evidence):
    refs = set()
    for ref in evidence:
        if not isinstance(ref, Evidence) or ref.base_sha != task["base_sha"]:
            raise MissionError("La evidencia no corresponde al SHA base de la tarea")
        if not isinstance(ref.sha256, str) or re.fullmatch(r"[a-f0-9]{64}", ref.sha256) is None:
            raise MissionError("Digest SHA-256 de evidencia inválido")
        key = (required_text(ref.kind, "tipo"), required_text(ref.path, "ruta"))
        required_text(ref.authority, "autoridad")
        if key in refs:
            raise MissionError("Evidencia repetida")
        refs.add(key)
    return refs


def insert_evidence(conn: sqlite3.Connection, attempt: Attempt, evidence):
    conn.executemany(
        """INSERT INTO evidence (attempt_id, kind, path, sha256, base_sha, authority)
           VALUES (?, ?, ?, ?, ?, ?)""",
        ((attempt.id, ref.kind, ref.path, ref.sha256, ref.base_sha, ref.authority) for ref in evidence),
    )
