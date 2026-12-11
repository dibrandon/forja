"""Handoff JSON de referencias a las predecesoras directas.

Precedente: DW Forge (central-agentes-lab),
088d77b89808a763be3d874a330ff079ef1e2c00, collaboration_store.py:209–295:
vínculo de artefactos a su productor e insumos al intento que los consume.
"""

from . import MissionError
from .db import read_mission
from .evidence import declared_outputs, evidence_issue
from .state import task_row
from .store import input_evidence


HANDOFF_SCHEMA = "forja.mission-handoff/1"


def build_handoff(conn, task_id):
    """Construye el documento a partir de una instantánea SQLite del llamador."""
    mission = read_mission(conn)
    task = task_row(conn, task_id)
    producers = {
        row["id"]: row for row in conn.execute(
            """SELECT p.* FROM dependency d JOIN task p ON p.id = d.prerequisite_id
               WHERE d.task_id = ? AND p.state = 'completed' ORDER BY p.seq""", (task_id,),
        )
    }
    found = {producer: set() for producer in producers}
    references = []
    for row in input_evidence(conn, task_id):
        producer = row["task_id"]
        found[producer].add(row["path"])
        issue = evidence_issue(mission, producers[producer], row)
        reference = {key: row[key] for key in (
            "id", "task_id", "block_id", "attempt_id", "kind", "path", "sha256", "base_sha", "authority",
        )}
        references.append({**reference, "status": "obsolete" if issue else "current", "issue": issue})

    # Una salida declarada ausente no equivale a una predecesora sin salidas.
    missing = [
        {"task_id": producer, "path": path, "kind": kind}
        for producer, row in producers.items()
        for path, kind in declared_outputs(row).items()
        if path not in found[producer]
    ]
    return {
        "schema": HANDOFF_SCHEMA,
        "mission_id": mission["id"],
        "scope_root": mission["scope_root"],
        "task_id": task["id"],
        "block_id": task["block_id"],
        "base_sha": task["base_sha"],
        "event_seq": conn.execute("SELECT COALESCE(MAX(seq), 0) FROM event").fetchone()[0],
        "references": references,
        "missing_outputs": missing,
    }


def verified_input_ids(handoff):
    """Prepara los IDs para el claim o cierre manual de C2."""
    for ref in handoff["references"]:
        if ref["status"] != "current":
            raise MissionError(f"Evidencia obsoleta: {ref['path']} ({ref['issue']})")
    for missing in handoff["missing_outputs"]:
        raise MissionError(f"Falta evidencia registrada para {missing['task_id']}: {missing['path']}")
    return tuple(ref["id"] for ref in handoff["references"])


def bound_inputs_current(conn, attempt_id):
    """Revalida los insumos vinculados al intento antes de finalizarlo."""
    attempt = conn.execute("SELECT task_id FROM attempt WHERE id = ?", (attempt_id,)).fetchone()
    if attempt is None:
        raise MissionError("Intento desconocido")
    bound = {row[0] for row in conn.execute(
        "SELECT evidence_id FROM attempt_input WHERE attempt_id = ?", (attempt_id,),
    )}
    handoff = build_handoff(conn, attempt["task_id"])
    return (not handoff["missing_outputs"]
            and all(ref["status"] == "current" for ref in handoff["references"])
            and bound == {ref["id"] for ref in handoff["references"]})
