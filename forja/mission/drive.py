"""Ciclos finitos encadenados con espera por cuota.

Sustituye al driver privado de las misiones anteriores. Repite `run` mientras haya progreso,
espera a la renovación registrada cuando lo único que detiene la misión es la cuota, revalida
esos bloqueos y continúa. Se detiene ante cualquier otro bloqueo, una espera manual sin trabajo
automático, la falta de progreso o el plazo máximo. No es un servicio residente.
"""

from __future__ import annotations

from datetime import datetime, timezone
import time

from . import MissionError
from .eta import _object, _quota_reset

MIN_WAIT = 60


def _fixed_grants(store, executor, requested):
    """Concreta `all` al abrir drive: las tareas añadidas después no reciben concesión."""
    if requested != "all":
        return requested
    with store.read() as conn:
        return [row[0] for row in conn.execute("SELECT id FROM task WHERE executor = ?", (executor,))]


def _state(store):
    with store.read() as conn:
        tasks = conn.execute("SELECT id, state, block_reason FROM task").fetchall()
        attempts = conn.execute("SELECT COUNT(*) FROM attempt").fetchone()[0]
        blocks = {row["task_id"]: _object(row["data_json"]) for row in conn.execute(
            "SELECT task_id, data_json FROM event WHERE kind = 'task_blocked' ORDER BY seq")}
    return tasks, attempts, blocks


def drive_mission(store, *, run, resolve_quota, allow_codex=(), allow_claude=(), max_hours=12.0,
                  poll_seconds=600, log=print, sleep=time.sleep, clock=time.monotonic,
                  now=lambda: datetime.now(timezone.utc)):
    """Devuelve el último código de `run` o 5 si se agotó el plazo."""
    if not 0 < max_hours <= 24 * 7:
        raise MissionError("max_hours debe estar entre 0 y 168")
    if not MIN_WAIT <= poll_seconds <= 3600:
        raise MissionError(f"poll_seconds debe estar entre {MIN_WAIT} y 3600")
    deadline = clock() + max_hours * 3600
    with store._write():
        pass  # aplica migraciones pendientes antes de la primera lectura
    allow_codex = _fixed_grants(store, "codex", allow_codex)
    allow_claude = _fixed_grants(store, "claude", allow_claude)
    coordinator = store.coordinator()
    _, previous_attempts, _ = _state(store)
    while True:
        if store.coordinator() != coordinator:
            log("parada · cambió el coordinador vigente; el nuevo decide las concesiones")
            return 3
        code = run(store, allow_codex=allow_codex, allow_claude=allow_claude)
        tasks, attempts, blocks = _state(store)
        progressed, previous_attempts = attempts > previous_attempts, attempts
        log(f"ciclo · código {code} · intentos {attempts}")
        if code in (0, 4):
            return code
        blocked = [t for t in tasks if t["state"] == "blocked"]
        if any(t["block_reason"] != "quota" for t in blocked):
            log("parada · bloqueo que requiere al operador")
            return 2
        if blocked:
            resets = [_quota_reset(blocks.get(t["id"], {}), now()) for t in blocked]
            known = [r for r in resets if r is not None]
            if known and len(known) == len(resets):
                wait = (min(known) - now()).total_seconds() + MIN_WAIT
            else:
                wait = poll_seconds  # alguna espera sin renovación conocida: sondeo periódico
            wait = max(MIN_WAIT, wait)
            if clock() + wait > deadline:
                log("parada · plazo máximo alcanzado durante una espera de cuota")
                return 5
            log(f"espera de cuota · {round(wait)} s · {' '.join(t['id'] for t in blocked)}")
            sleep(wait)
            for task in blocked:
                try:
                    resolve_quota(task["id"])
                    log(f"cuota recuperada · {task['id']}")
                except MissionError as exc:
                    log(f"cuota todavía insuficiente · {task['id']} · {exc}")
            continue
        if not progressed:
            log("parada · sin trabajo automático admisible en este ciclo")
            return code
        if clock() > deadline:
            log("parada · plazo máximo alcanzado")
            return 5
