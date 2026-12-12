"""Ciclo finito de ejecución bajo el lock de una misión."""

from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import hashlib
import json
from pathlib import Path

from . import MissionError, claude, codex, process, quota, shell
from .db import private_directory, read_mission
from .evidence import EvidenceError, collect_outputs
from .handoff import bound_input_issue, build_handoff, verified_input_ids
from .lock import RunnerBusy
from .state import Outcome


_PRECONDITION_ERRORS = (MissionError, OSError, RuntimeError)
PROFILES = {"codex": codex, "claude": claude}
FORJA_ATTEMPT_VARIABLE = "FORJA_MISSION_ATTEMPT"


def nested_attempt():
    """Identificador del intento si este proceso desciende de un intento de FORJA."""
    import os

    return os.environ.get(FORJA_ATTEMPT_VARIABLE) or None


def _quota_for(run, task, policy, observe):
    task_id = task["id"]
    decision = observe(task["executor"], policy, priority=task["priority"])
    if type(decision.get("code")) is int and decision["code"] == 0:
        return decision
    run.block_candidate(task_id, "quota", decision["reason"], details=decision)
    return None


def _admit(run, task, mission, supervisor, observe):
    task_id = task["id"]
    scope = Path(mission["scope_root"])
    config = json.loads(task["config_json"])
    profile = decision = receipt = None
    cause = "evidence"
    try:
        handoff = build_handoff(run.store, task_id)
        input_ids = verified_input_ids(handoff)
        module = PROFILES.get(task["executor"])
        if module is not None:
            policy = json.loads(mission["quota_policy_json"])
            cause = "quota"
            decision = _quota_for(run, task, policy, observe)
            if decision is None:
                return None
            cause = "profile"
            profile = module.qualify(config, scope)
        else:
            cause = "scope"
            command = shell.prepare(config, scope)

        cause = "supervisor"
        qualification = supervisor()
        if qualification.qualified is not True:
            raise MissionError(qualification.reason)

        if profile is not None:
            cause = "profile"
            command = module.prepare(
                config, scope, handoff, qualification=profile, quota=decision,
            )
            # Las sondas locales pueden durar varios segundos. Renovar la decisión al terminar.
            cause = "quota"
            decision = _quota_for(run, task, policy, observe)
            if decision is None:
                return None
        cause = "process_receipt"
        receipt = process.prepare_receipt(private_directory(run.store.path))
        if input_ids:
            cause = "evidence"
            current_ids = verified_input_ids(build_handoff(run.store, task_id))
            if current_ids != input_ids:
                raise MissionError("Los insumos cambiaron durante la preparación del comando")
    except _PRECONDITION_ERRORS as exc:
        if receipt is not None:
            Path(receipt).unlink(missing_ok=True)
        run.block_candidate(task_id, cause, str(exc) or "No se acreditó la precondición")
        return None

    permit = run.claim(task_id, input_ids=input_ids, quota=decision, process_receipt=receipt)
    if permit is None:
        Path(receipt).unlink(missing_ok=True)
        return None
    return permit.consume(), command, qualification, profile


def _write_captures(store, attempt, result, profile):
    """Guarda diagnósticos fuera del ámbito y devuelve sus metadatos para SQLite."""
    private = private_directory(store.path)
    directory = private / f"capture-{attempt.id}"
    directory.mkdir(mode=0o700)
    captures = {}
    stdout_name = {"codex": "stdout.jsonl", "claude": "stdout.json"}.get(
        _profile_kind(profile), "stdout.log")
    for stream, name in (("stdout", stdout_name), ("stderr", "stderr.log")):
        observed = getattr(result, stream)
        data = observed[:process.CAPTURE_LIMIT]
        path = directory / name
        with path.open("xb") as file:
            file.write(data)
        captures[stream] = {
            "kind": "diagnostic",
            "path": path.relative_to(private).as_posix(),
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "truncated": len(observed) != len(data) or getattr(result, f"{stream}_truncated"),
        }
    return captures


def _execute_attempt(store, mission, task, attempt, command, qualification, profile, execute):
    input_issue = bound_input_issue(store, attempt.id)
    if input_issue is not None:
        store.finish(attempt.id, attempt.run_id, Outcome(
            False, True, input_issue, input_issue=input_issue, usage={"process_status": "not_started"},
        ))
        return
    try:
        result = execute(command, attempt.process_receipt, qualification)
    except (OSError, MissionError) as exc:
        result = process.ProcessResult("error", None, f"El supervisor no entregó resultado: {exc}")

    kind = _profile_kind(profile)
    if kind == "claude":
        argv = list(command.argv)
        session = argv[argv.index("--session-id") + 1] if "--session-id" in argv else None
        usage = claude.parse_usage(result, profile, expected_session=session)
    else:
        usage = PROFILES[kind].parse_usage(result, profile) if kind else {}
    usage["process_status"] = result.status
    evidence = ()
    inputs_current = None
    reason = result.reason
    succeeded = result.succeeded
    if succeeded and kind == "claude":
        issue = claude.outcome_issue(usage)
        if issue:
            reason, succeeded = issue, False
    retryable = result.status != "blocked"
    try:
        usage["captures"] = _write_captures(store, attempt, result, profile)
    except (OSError, MissionError):
        usage["capture_error"] = "No se pudieron guardar las capturas del intento"
        reason = f"{reason}. {usage['capture_error']}"
        succeeded = retryable = False

    if succeeded:
        try:
            evidence = collect_outputs(mission, task, authority=f"forja:runner:{task['executor']}")
        except EvidenceError as exc:
            usage["evidence_issue"] = str(exc)
        input_issue = bound_input_issue(store, attempt.id)
        inputs_current = input_issue is None
    store.finish(
        attempt.id, attempt.run_id,
        Outcome(succeeded, result.process_ended, reason, exit_code=result.exit_code,
                retryable=retryable, effect_uncertain=result.status == "timed_out" and not task["idempotent"],
                inputs_current=inputs_current, evidence=evidence, usage=usage, input_issue=input_issue),
    )


def _exit_code(store):
    with store.read() as conn:
        states = {row[0] for row in conn.execute("SELECT DISTINCT state FROM task")}
    if "blocked" in states:
        return 2
    if states & {"failed", "cancelled"}:
        return 1
    return 3 if states - {"completed"} else 0


def _profile_kind(profile):
    if isinstance(profile, codex.CodexQualification):
        return "codex"
    if isinstance(profile, claude.ClaudeQualification):
        return "claude"
    return None


def run_mission(store, *, allow_codex=(), allow_claude=(), execute=None, observe_quota=None,
                prove_end=None):
    """Recupera, admite y drena un ciclo. Devuelve el código operativo de `run`."""
    attempt = nested_attempt()
    if attempt:
        # Un intento no abre ciclos: evita la recursión y la delegación circular.
        raise MissionError(f"Un intento de FORJA ({attempt[:12]}) no puede abrir ciclos de misión")
    execute = process.execute if execute is None else execute
    observe = quota.admit if observe_quota is None else observe_quota
    prove_end = process.prove_end if prove_end is None else prove_end
    try:
        with store.runner(allow_codex=allow_codex, allow_claude=allow_claude) as run:
            run.recover(prove_end)
            with store.read() as conn:
                mission = read_mission(conn)
            private = private_directory(store.path)
            qualification = None

            def supervisor():
                nonlocal qualification
                if qualification is None:
                    qualification = process.qualify(private)
                return qualification

            # Salir del pool espera a los ejecutores incluso si aborta la admisión.
            slots = mission["max_parallel"]
            with ThreadPoolExecutor(max_workers=slots) as pool:
                active = set()
                while True:
                    finished = {future for future in active if future.done()}
                    active.difference_update(finished)
                    for future in finished:
                        future.result()
                    task = run.candidate() if len(active) < slots else None
                    if task is not None:
                        admission = _admit(run, task, mission, supervisor, observe)
                        if admission is not None:
                            attempt, command, containment, profile = admission
                            active.add(pool.submit(
                                _execute_attempt, store, mission, task, attempt, command,
                                containment, profile, execute,
                            ))
                    elif active:
                        wait(active, return_when=FIRST_COMPLETED)
                    else:
                        break
            return _exit_code(store)
    except RunnerBusy:
        return 4
