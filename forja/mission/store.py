"""Cola SQLite de una misión y operaciones atómicas sobre sus intentos.

Precedente: DW Forge (central-agentes-lab),
088d77b89808a763be3d874a330ff079ef1e2c00, job_store.py:354–389,404–557:
precedencias, orden de claim, vínculo de insumos y recuperación de huérfanos.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import sqlite3
from threading import Lock
from uuid import uuid4

from . import MissionError
from .db import append_event, local_path, mission_path, mission_transaction, open_mission, read_mission
from .lock import runner_lock
from .state import (
    Attempt, Outcome, attempt_ref, close_attempt, insert_attempt, insert_evidence, latest_attempt,
    required_text, retry_state, task_row, transition, validate_evidence,
)


_UNMET = """FROM dependency d JOIN task p ON p.id = d.prerequisite_id
            WHERE p.state <> 'completed'"""
_CYCLE_STOP = ("mission_paused", "task_blocked", "task_failed")
_UNCERTAIN = {"process_uncertain", "effect_uncertain"}
AGENT_EXECUTORS = ("codex", "claude")
COORDINATORS = ("claude", "codex", "direccion")
# Un bloqueo por cuota es una espera de recursos de una tarea: no cierra la admisión de las
# demás. Cualquier otro bloqueo sí la cierra hasta que el operador lo resuelva.
_ADMISSION_BLOCK = "state = 'blocked' AND block_reason <> 'quota'"


def unmet_dependencies(conn, task_id=None):
    """Devuelve las causas de espera con el estado de cada predecesora."""
    sql = "SELECT d.task_id, p.id AS prerequisite_id, p.state, p.block_reason " + _UNMET
    params = ()
    if task_id is not None:
        sql += " AND d.task_id = ?"
        params = (task_id,)
    return conn.execute(sql + " ORDER BY d.task_id, p.seq", params).fetchall()


def _declared(task):
    return {(r["kind"], r["path"]) for r in json.loads(task["config_json"])["outputs"]}


def input_evidence(conn, task_id):
    """Lee las salidas declaradas de los intentos completados de predecesoras directas."""
    rows = conn.execute(
        """SELECT e.*, p.config_json, p.id AS task_id, p.block_id
           FROM dependency d JOIN task p ON p.id = d.prerequisite_id
           JOIN attempt a ON a.task_id = p.id JOIN evidence e ON e.attempt_id = a.id
           WHERE d.task_id = ? AND p.state = 'completed' AND a.state = 'completed'
           ORDER BY p.seq, e.id""", (task_id,),
    )
    return [row for row in rows if (row["kind"], row["path"]) in _declared(row)]


def _check_inputs(conn, task_id, input_ids):
    expected = {row["id"] for row in input_evidence(conn, task_id)}
    supplied = tuple(input_ids)
    if (len(supplied) != len(expected) or any(type(value) is not int for value in supplied)
            or set(supplied) != expected):
        raise MissionError("Los insumos verificados no coinciden con las referencias vigentes de la tarea")
    return supplied


def _bind_inputs(conn, attempt, input_ids):
    conn.executemany(
        "INSERT INTO attempt_input (attempt_id, evidence_id) VALUES (?, ?)",
        ((attempt.id, evidence_id) for evidence_id in input_ids),
    )


def _manual_start(conn, task_id):
    row = conn.execute(
        "SELECT at FROM event WHERE kind = 'manual_started' AND task_id = ? ORDER BY seq DESC LIMIT 1",
        (task_id,),
    ).fetchone()
    return row[0] if row else None


def _ready(conn, task):
    if task["state"] not in ("pending", "ready") or unmet_dependencies(conn, task["id"]):
        raise MissionError(f"La tarea {task['id']} no está lista")
    if task["state"] == "pending":
        transition(conn, task, "ready")
        return task_row(conn, task["id"])
    return task


def _write_root(task, scope):
    config = json.loads(task["config_json"])
    root = local_path(config["write_root"], root=scope)
    if str(root) != config["write_root"] or not root.is_dir():
        raise MissionError("La raíz de escritura cambió o no existe")
    return root


def _check_scope(task, scope):
    root = _write_root(task, scope)
    config = json.loads(task["config_json"])
    cwd = local_path(config["cwd"], root=root)
    if str(cwd) != config["cwd"] or not cwd.is_dir():
        raise MissionError("El cwd cambió o no existe")


def _overlap(first, second):
    return first.is_relative_to(second) or second.is_relative_to(first)


def _active(conn, attempt_id, run_id):
    row = conn.execute(
        """SELECT a.* FROM attempt a JOIN task t ON t.id = a.task_id
           WHERE a.id = ? AND a.run_id = ? AND a.state = 'running' AND t.state = 'running'""",
        (attempt_id, run_id),
    ).fetchone()
    return None if row is None else attempt_ref(row)


def _proof(prove_end, attempt):
    if prove_end is None or attempt is None:
        return False
    try:
        return prove_end(attempt) is True
    except OSError:
        return False


def _has_block(conn):
    return conn.execute(f"SELECT 1 FROM task WHERE {_ADMISSION_BLOCK} LIMIT 1").fetchone() is not None


@dataclass(frozen=True)
class Block:
    task: sqlite3.Row
    attempt: Attempt | None
    event_seq: int


def _block(conn, task_id):
    task = task_row(conn, task_id)
    if task["state"] != "blocked":
        raise MissionError(f"La tarea {task_id} no está bloqueada")
    last = latest_attempt(conn, task_id)
    seq = conn.execute(
        "SELECT MAX(seq) FROM event WHERE task_id = ? AND kind = 'task_blocked'", (task_id,)
    ).fetchone()[0]
    return Block(task, None if last is None else attempt_ref(last), seq)


class MissionStore:
    def __init__(self, path, mission_id):
        self.path = mission_path(mission_id, path)
        self.mission_id = mission_id

    def read(self):
        """Abre una instantánea de solo lectura para el runner, handoff o informe."""
        return open_mission(self.path, self.mission_id)

    def _write(self):
        return mission_transaction(self.path, self.mission_id)

    @contextmanager
    def runner(self, *, allow_codex=(), allow_claude=()):
        """Adquiere el lock, fija las altas visibles y limita las concesiones a este run."""
        with runner_lock(self.path, self.mission_id):
            # La apertura de escritura aplica las migraciones antes de recuperar o consultar.
            with self._write() as conn:
                run = MissionRun(self, conn, {"codex": allow_codex, "claude": allow_claude})
            try:
                yield run
            finally:
                run._open = False

    def set_paused(self, paused: bool, reason: str) -> None:
        required_text(reason, "motivo")
        if type(paused) is not bool:
            raise MissionError("La pausa debe ser booleana")
        with self._write() as conn:
            conn.execute("UPDATE mission SET paused = ?", (int(paused),))
            kind = "mission_paused" if paused else "mission_resumed"
            append_event(conn, kind, {"reason": reason})

    def coordinator(self, conn=None, *, revision=False):
        """Coordinador vigente según el último evento de coordinación, o None.

        Con revision=True devuelve (agente, secuencia del evento) para un relevo sin ABA.
        """
        if conn is None:
            with self.read() as conn:
                return self.coordinator(conn, revision=revision)
        row = conn.execute(
            "SELECT seq, data_json FROM event WHERE kind = 'coordinator_set' ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        agent = None if row is None else json.loads(row[1]).get("agent")
        return (agent, 0 if row is None else row[0]) if revision else agent

    def set_coordinator(self, agent, reason, *, expected=None, expected_revision=None):
        """Asume o transfiere la coordinación. Compare-and-swap: nunca dos coordinadores."""
        required_text(reason, "motivo")
        if agent not in COORDINATORS:
            raise MissionError("El coordinador debe ser " + ", ".join(COORDINATORS))
        with self._write() as conn:
            current, revision = self.coordinator(conn, revision=True)
            if expected_revision is not None and expected_revision != revision:
                raise MissionError(f"La coordinación cambió desde la revisión {expected_revision} (vigente {revision})")
            if current != expected:
                holder = current or "nadie"
                raise MissionError(
                    f"La coordinación la tiene {holder}: indica --from {current or 'none'} para transferirla"
                )
            if current == agent:
                raise MissionError(f"{agent} ya es el coordinador vigente")
            append_event(conn, "coordinator_set", {"agent": agent, "previous": current, "reason": reason})

    def cancel(self, task_id, reason, *, verify=None, evidence=(), prove_end=None):
        self._operator_transition(task_id, "cancelled", reason, verify, evidence, prove_end)

    def resolve(self, task_id, reason, *, verify, evidence=(), prove_end=None):
        """Reevalúa la causa sin lanzar trabajo. verify recibe el Block observado."""
        self._operator_transition(task_id, "pending", reason, verify, evidence, prove_end)

    def _operator_transition(self, task_id, target, reason, verify, evidence, prove_end):
        required_text(reason, "motivo")
        refs = tuple(evidence)
        with self.read() as conn:
            task = task_row(conn, task_id)
            blocked = _block(conn, task_id) if target == "pending" or task["state"] == "blocked" else None
        is_uncertain = blocked is not None and task["block_reason"] in _UNCERTAIN
        if target == "pending" or is_uncertain:
            if task["block_reason"] == "process_uncertain" and not _proof(prove_end, blocked.attempt):
                raise MissionError("Falta acreditar el fin del árbol de procesos")
            if is_uncertain and not refs:
                raise MissionError("Falta evidencia de reconciliación del efecto")
            if verify is None or verify(blocked) is not True:
                raise MissionError("La comprobación de la causa del bloqueo no fue concluyente")
        validate_evidence(task, refs)
        with self._write() as conn:
            current = task_row(conn, task_id)
            if current["state"] != task["state"] or (
                blocked is not None and _block(conn, task_id).event_seq != blocked.event_seq
            ):
                raise MissionError("El estado cambió durante la comprobación")
            attempt = None if blocked is None else blocked.attempt
            if target == "pending" and attempt is not None and attempt.number >= task["max_attempts"]:
                raise MissionError("Límite de intentos agotado")
            transition(
                conn, current, target, attempt=attempt, reason=reason,
                previous_block=task["block_reason"], reconciliation=[asdict(ref) for ref in refs],
            )

    def start_manual(self, task_id):
        """Registra el inicio de una tarea manual lista; repetirlo devuelve el inicio registrado."""
        with self._write() as conn:
            task = task_row(conn, task_id)
            if task["executor"] != "manual":
                raise MissionError("Solo se inician manualmente tareas del ejecutor manual")
            task = _ready(conn, task)
            started = _manual_start(conn, task_id)
            if started is None:
                append_event(conn, "manual_started", {"agent": task["agent"]}, task_id=task_id)
                started = _manual_start(conn, task_id)
            return started

    def complete_manual(self, task_id, *, evidence=(), input_ids=()):
        """Registra un único intento manual con las salidas e insumos ya verificados.

        Si `start_manual` registró el inicio, el intento lo conserva y su duración queda medida.
        """
        refs = tuple(evidence)
        with self._write() as conn:
            task = task_row(conn, task_id)
            if task["executor"] != "manual":
                raise MissionError("Solo se pueden cerrar manualmente tareas del ejecutor manual")
            task = _ready(conn, task)
            if not _declared(task) <= validate_evidence(task, refs):
                raise MissionError("Faltan salidas declaradas de evidencia")
            verified = _check_inputs(conn, task_id, input_ids)
            attempt = insert_attempt(conn, task, str(uuid4()), completed=True,
                                     started_at=_manual_start(conn, task_id))
            insert_evidence(conn, attempt, refs)
            _bind_inputs(conn, attempt, verified)
            transition(conn, task, "completed", attempt=attempt, manual=True)
            return attempt

    def finish(self, attempt_id, run_id, outcome: Outcome):
        """Devuelve el nuevo estado de tarea, o None para un resultado tardío."""
        with self._write() as conn:
            attempt = _active(conn, attempt_id, run_id)
            if attempt is None:
                return None
            task = task_row(conn, attempt.task_id)
            reason = required_text(outcome.reason, "motivo")
            refs = tuple(outcome.evidence)
            keys = validate_evidence(task, refs)
            bound = conn.execute(
                "SELECT 1 FROM attempt_input WHERE attempt_id = ? LIMIT 1", (attempt.id,)
            ).fetchone()
            block = None
            if outcome.process_ended is True and outcome.input_issue is not None:
                target, block = "blocked", "evidence"
                reason = outcome.input_issue
            elif outcome.succeeded is True and outcome.process_ended is True and not outcome.effect_uncertain:
                if not _declared(task) <= keys or (bound and outcome.inputs_current is not True):
                    target, block = "blocked", "evidence"
                    reason = "Faltan salidas declaradas o la vigencia de los insumos no está acreditada"
                else:
                    target = "completed"
            else:
                target, block = retry_state(
                    task, attempt, process_ended=outcome.process_ended, retryable=outcome.retryable,
                    effect_uncertain=outcome.effect_uncertain,
                )
            result = "completed" if target == "completed" else "failed"
            close_attempt(conn, attempt, result, reason, exit_code=outcome.exit_code, usage=outcome.usage)
            insert_evidence(conn, attempt, refs)
            transition(
                conn, task, target, attempt=attempt, block=block, reason=reason, attempt_state=result,
                process_ended=outcome.process_ended is True,
            )
            return target


class LaunchPermit:
    """Permiso local de un uso. Se consume justo antes de iniciar el proceso."""

    def __init__(self, run, attempt):
        self.attempt = attempt
        self._run = run
        self._guard = Lock()
        self._used = False

    def consume(self) -> Attempt:
        with self._guard:
            self._run._require_open()
            if self._used:
                raise MissionError("El permiso de lanzamiento ya se consumió")
            with self._run.store.read() as conn:
                current = _active(conn, self.attempt.id, self.attempt.run_id)
            if current is None or current.process_receipt is None:
                raise MissionError("El lanzamiento requiere un intento vigente y un recibo persistido")
            self._used = True
            return current


class MissionRun:
    """Ciclo bajo lock. Solo el dueño reclama y recupera intentos."""

    def __init__(self, store, conn, allow):
        self.store = store
        self.id = str(uuid4())
        self._open = True
        self._last_task = conn.execute("SELECT COALESCE(MAX(seq), 0) FROM task").fetchone()[0]
        self._last_event = conn.execute("SELECT COALESCE(MAX(seq), 0) FROM event").fetchone()[0]
        self._started_closed = bool(read_mission(conn)["paused"]) or _has_block(conn)
        self._grants = set()
        for executor in AGENT_EXECUTORS:
            ids = {row[0] for row in conn.execute("SELECT id FROM task WHERE executor = ?", (executor,))}
            requested = allow.get(executor, ())
            granted = ids if requested == "all" else set(requested)
            if not granted <= ids:
                raise MissionError(f"La concesión se refiere a una tarea desconocida o ajena a {executor}")
            self._grants |= granted

    def _require_open(self):
        if not self._open:
            raise MissionError("El ciclo ya no posee el bloqueo de la base")

    def _candidate(self, conn):
        mission = read_mission(conn)
        if self._started_closed or mission["paused"] or _has_block(conn):
            return None
        if conn.execute(
            """SELECT 1 FROM event WHERE seq > ? AND kind IN (?, ?, ?)
               AND NOT (kind = 'task_blocked'
                        AND json_extract(data_json, '$.block_reason') = 'quota') LIMIT 1""",
            (self._last_event, *_CYCLE_STOP),
        ).fetchone():
            return None
        active = conn.execute(
            """SELECT t.*, a.run_id FROM task t JOIN attempt a ON a.task_id = t.id
               WHERE a.state = 'running'"""
        ).fetchall()
        if len(active) >= mission["max_parallel"] or any(t["run_id"] != self.id for t in active):
            return None
        scope = Path(mission["scope_root"])
        try:
            roots = [_write_root(task, scope) for task in active]
        except (MissionError, OSError):
            return None  # El ámbito de un intento en curso ya no se puede acreditar.
        used_grants = {row[0] for row in conn.execute("SELECT task_id FROM attempt WHERE run_id = ?", (self.id,))}
        # Una tarea bloqueada durante este ciclo solo vuelve a admitirse en un ciclo nuevo.
        blocked_here = {row[0] for row in conn.execute(
            "SELECT task_id FROM event WHERE seq > ? AND kind = 'task_blocked'", (self._last_event,))}
        candidates = conn.execute(
            """SELECT t.* FROM task t WHERE t.seq <= ? AND t.executor <> 'manual'
               AND t.state IN ('pending', 'ready')
               AND NOT EXISTS (SELECT 1 """ + _UNMET + """ AND d.task_id = t.id)
               AND NOT EXISTS (SELECT 1 FROM attempt a WHERE a.task_id = t.id AND a.number >= t.max_attempts)
               ORDER BY t.priority DESC, t.seq""", (self._last_task,),
        )
        for task in candidates:
            if task["id"] in blocked_here:
                continue
            if task["executor"] in AGENT_EXECUTORS and (
                    task["id"] not in self._grants or task["id"] in used_grants):
                continue
            try:
                root = _write_root(task, scope)
            except (MissionError, OSError):
                return task  # claim registra el bloqueo sin consumir un intento.
            if not any(_overlap(root, other) for other in roots):
                return task
        return None

    def candidate(self):
        """Prevé la siguiente admisión para validar referencias, ejecutor y cuota fuera de SQLite."""
        self._require_open()
        with self.store.read() as conn:
            return self._candidate(conn)

    def claim(self, task_id, *, input_ids=(), quota=None, process_receipt=None):
        """Revalida la selección bajo BEGIN IMMEDIATE. None indica admisión cerrada."""
        self._require_open()
        with self.store._write() as conn:
            task = self._candidate(conn)
            if task is None or task["id"] != task_id:
                return None
            task = _ready(conn, task)
            try:
                _check_scope(task, Path(read_mission(conn)["scope_root"]))
            except (MissionError, OSError):
                transition(conn, task, "blocked", block="scope", reason="El ámbito de ejecución dejó de ser válido")
                return None
            codex = task["executor"] == "codex"
            agent = task["executor"] in AGENT_EXECUTORS
            if agent and (not isinstance(quota, dict) or type(quota.get("code")) is not int or quota["code"] != 0):
                transition(conn, task, "blocked", block="quota", reason="Cuota sin veredicto favorable", quota=quota)
                return None
            verified = _check_inputs(conn, task_id, input_ids)
            if process_receipt is not None:
                required_text(process_receipt, "recibo de proceso")
            attempt = insert_attempt(conn, task, self.id, receipt=process_receipt, quota=quota)
            _bind_inputs(conn, attempt, verified)
            transition(
                conn, task, "running", attempt=attempt, run_id=self.id, number=attempt.number,
                codex_grant_consumed=codex, grant_consumed=agent,
            )
        return LaunchPermit(self, attempt)

    def block_candidate(self, task_id, code, reason, *, details=None):
        """Persiste una precondición fallida de la próxima tarea sin consumir un intento."""
        self._require_open()
        required_text(code, "código")
        required_text(reason, "motivo")
        if code in _UNCERTAIN:
            raise MissionError("Un bloqueo de admisión no puede atribuirse a un proceso")
        with self.store._write() as conn:
            task = self._candidate(conn)
            if task is None or task["id"] != task_id:
                return False
            task = _ready(conn, task)
            transition(conn, task, "blocked", block=code, reason=reason, details=details)
            return True

    def record_process_receipt(self, attempt_id, receipt):
        """Persiste el identificador de contención antes de consumir el permiso."""
        self._require_open()
        required_text(receipt, "recibo de proceso")
        with self.store._write() as conn:
            attempt = _active(conn, attempt_id, self.id)
            if attempt is None or attempt.process_receipt is not None:
                raise MissionError("El intento debe estar vigente y sin recibo")
            conn.execute("UPDATE attempt SET process_receipt = ? WHERE id = ?", (receipt, attempt.id))
            append_event(conn, "process_receipt", {}, task_id=attempt.task_id, attempt_id=attempt.id)

    def recover(self, prove_end=None):
        """Reconcilia huérfanos. El comprobador recibe Attempt, incluido su recibo."""
        self._require_open()
        with self.store.read() as conn:
            orphans = [attempt_ref(row) for row in conn.execute(
                """SELECT a.* FROM attempt a JOIN task t ON t.id = a.task_id
                   WHERE a.state = 'running' AND a.run_id <> ? ORDER BY t.seq""", (self.id,),
            )]
        closed = [(attempt, _proof(prove_end, attempt)) for attempt in orphans]
        recovered = {}
        with self.store._write() as conn:
            for attempt, ended in closed:
                if _active(conn, attempt.id, attempt.run_id) is None:
                    continue
                task = task_row(conn, attempt.task_id)
                target, block = retry_state(task, attempt, process_ended=ended, interrupted=True)
                reason = "Intento interrumpido al recuperar el ciclo anterior"
                close_attempt(conn, attempt, "interrupted", reason)
                transition(
                    conn, task, target, attempt=attempt, block=block, reason=reason,
                    attempt_state="interrupted", process_ended=ended, recovered_by=self.id,
                )
                recovered[attempt.task_id] = target
        return recovered
