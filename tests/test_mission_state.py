import hashlib
import json
import sqlite3
import sys

from forja.mission import MissionError
from forja.mission.db import open_mission, read_mission
from forja.mission.plan import add_tasks
from forja.mission.state import Evidence, Outcome
from forja.mission.store import MissionStore, input_evidence, unmet_dependencies
from tests.test_mission_db import BASE_SHA, MissionFixture


MISSION = "mision-1"
SUCCESS = Outcome(True, True, "salida correcta", exit_code=0)


class StoreFixture(MissionFixture):
    parallel = 1

    def setUp(self):
        super().setUp()
        self.manifest["max_parallel"] = self.parallel
        self.init()
        self.store = MissionStore(self.db, MISSION)
        for directory in ("a", "a/sub", "b", "c"):
            (self.project / directory).mkdir()

    def task(self, task_id, *, agent="shell", root="a", outputs=(), **options):
        executor = "manual" if agent == "claude" else agent
        config = {"outputs": [{"kind": kind, "path": path} for kind, path in outputs]}
        if executor != "manual":
            config.update(write_root=root, cwd=root, timeout=1)
        if executor == "shell":
            config["argv"] = [sys.executable, "-c", ""]
        if executor == "codex":
            config.update(executable=sys.executable, brief="handoff.md", model="sintetico", effort="high")
        return {
            "id": task_id, "block_id": "C2", "base_sha": BASE_SHA, "agent": agent,
            "executor": executor, "config": config, **options,
        }

    def add(self, *tasks):
        add_tasks(self.db, MISSION, list(tasks))

    def rows(self, sql, args=()):
        with self.store.read() as conn:
            return [tuple(row) for row in conn.execute(sql, args)]

    def finish(self, permit, outcome=SUCCESS):
        return self.store.finish(permit.attempt.id, permit.attempt.run_id, outcome)

    def reference(self, kind, path):
        artifact = self.project / path
        artifact.write_bytes(b"evidencia sintetica")
        return Evidence(kind, path, hashlib.sha256(artifact.read_bytes()).hexdigest(), BASE_SHA, "Operador")


class MissionStateTest(StoreFixture):
    def test_pause_survives_reopen_and_requires_a_new_cycle(self):
        self.add(self.task("A"), self.task("B"))
        with self.store.runner() as cycle:
            attempt = cycle.claim("A")
            self.store.set_paused(True, "relevo")
            self.assertEqual(self.finish(attempt), "completed")
            reopened = MissionStore(self.db, MISSION)
            with reopened.read() as conn:
                self.assertEqual(read_mission(conn)["paused"], 1)
            self.assertIsNone(cycle.claim("B"))
            reopened.set_paused(False, "relevo completado")
            self.assertIsNone(cycle.claim("B"))
        with reopened.runner() as cycle:
            self.assertIsNotNone(cycle.claim("B"))
        self.assertEqual(
            self.rows("SELECT kind, data_json FROM event WHERE kind LIKE 'mission_%' ORDER BY seq"),
            [("mission_paused", '{"reason": "relevo"}'), ("mission_resumed", '{"reason": "relevo completado"}')],
        )

    def test_block_resolution_preserves_reason_and_requires_new_cycle(self):
        self.add(self.task("A"), self.task("B"))
        with self.store.runner() as cycle:
            self.assertTrue(cycle.block_candidate("A", "quota", "observación insuficiente", details={"code": 1}))
            # La cuota de A no cierra la admisión de B.
            self.assertEqual(cycle.candidate()["id"], "B")
            self.assertEqual(self.rows("SELECT id FROM attempt"), [])
            with self.assertRaisesRegex(MissionError, "no fue concluyente"):
                self.store.resolve("A", "revisión", verify=lambda blocked: False)
            self.assertEqual(self.rows("SELECT state, block_reason FROM task WHERE id = 'A'"), [("blocked", "quota")])
            self.store.resolve("A", "cuota vigente",
                               verify=lambda blocked: blocked.task["block_reason"] == "quota")
            self.assertEqual(cycle.candidate()["id"], "B")
        with self.store.runner() as cycle:
            self.assertEqual(cycle.candidate()["id"], "A")
        data, = self.rows("SELECT data_json FROM event WHERE kind = 'task_pending'")[-1]
        self.assertEqual(json.loads(data)["previous_block"], "quota")

    def test_cancel_denies_running_and_exposes_unsatisfied_dependency(self):
        self.add(self.task("A"), self.task("B", depends_on=["A"]))
        with self.store.runner() as cycle:
            attempt = cycle.claim("A")
            with self.assertRaisesRegex(MissionError, "Transición no permitida"):
                self.store.cancel("A", "en curso")
            self.assertEqual(self.finish(attempt, Outcome(False, True, "fallo terminal")), "failed")
            self.assertIsNone(cycle.candidate())
        with self.store.read() as conn:
            self.assertEqual([tuple(row) for row in unmet_dependencies(conn, "B")], [("B", "A", "failed", None)])
        self.store.cancel("B", "predecesora fallida")
        self.assertEqual(self.rows("SELECT state FROM task WHERE id = 'B'"), [("cancelled",)])

    def test_failure_retries_only_with_proof_and_budget(self):
        self.add(self.task("A", idempotent=True, max_attempts=2), self.task("B"))
        failure = Outcome(False, True, "salida no cero", exit_code=7)
        with self.store.runner() as cycle:
            first = cycle.claim("A")
            self.assertEqual(self.finish(first, failure), "pending")
            second = cycle.claim("A")
            self.assertEqual(second.attempt.number, 2)
            self.assertEqual(self.finish(second, failure), "failed")
            self.assertIsNone(cycle.claim("B"))
        self.assertEqual(
            self.rows("SELECT number, state, exit_code, reason FROM attempt ORDER BY number"),
            [(1, "failed", 7, "salida no cero"), (2, "failed", 7, "salida no cero")],
        )
        with self.store.runner() as cycle:
            self.assertEqual(cycle.candidate()["id"], "B")

    def test_result_without_proof_blocks_even_if_executor_reports_success(self):
        self.add(self.task("A", idempotent=True, max_attempts=2))
        with self.store.runner() as cycle:
            claim = cycle.claim("A", process_receipt="recibo-1")
            self.assertEqual(self.finish(claim, Outcome(True, None, "árbol desconocido")), "blocked")
        self.assertEqual(self.rows("SELECT state, block_reason FROM task"), [("blocked", "process_uncertain")])
        ref = self.reference("reconciliacion", "conciliacion.txt")
        for action in (self.store.resolve, self.store.cancel):
            with self.subTest(action=action.__name__), self.assertRaisesRegex(MissionError, "Falta acreditar"):
                action("A", "reconciliada", verify=lambda block: True, evidence=[ref])
        with self.assertRaisesRegex(MissionError, "Falta evidencia"):
            self.store.resolve("A", "reconciliada", verify=lambda block: True, prove_end=lambda attempt: True)
        self.store.resolve(
            "A", "reconciliada", verify=lambda block: bool(block.attempt),
            evidence=[ref], prove_end=lambda attempt: attempt.process_receipt == "recibo-1",
        )
        data, = self.rows("SELECT data_json FROM event WHERE kind = 'task_pending'")[-1]
        self.assertEqual(json.loads(data)["reconciliation"][0]["sha256"], ref.sha256)
        with self.store.runner() as cycle:
            self.assertEqual(cycle.claim("A").attempt.number, 2)

    def test_recover_idempotent_with_proof_and_reject_late_result(self):
        self.add(self.task("A", idempotent=True, max_attempts=2))
        with self.store.runner() as first:
            stale = first.claim("A", process_receipt="recibo-antiguo")
        with self.store.runner() as second:
            self.assertIsNone(second.candidate())
            self.assertEqual(
                second.recover(lambda attempt: attempt.process_receipt == "recibo-antiguo"), {"A": "pending"},
            )
            newest = second.claim("A")
            before = self.rows("SELECT * FROM event")
            self.assertIsNone(self.finish(stale))
            self.assertIsNone(self.store.finish(newest.attempt.id, stale.attempt.run_id, SUCCESS))
            self.assertEqual(self.rows("SELECT * FROM event"), before)
            self.assertEqual(self.finish(newest), "completed")
            self.assertIsNone(self.finish(newest))
            self.assertEqual(second.recover(), {})
        self.assertEqual(self.rows("SELECT number, state FROM attempt ORDER BY number"),
                         [(1, "interrupted"), (2, "completed")])

    def test_recovery_handles_exhaustion_and_nonrepeatable_effect(self):
        self.add(self.task("A", idempotent=True), self.task("B", max_attempts=2))
        with self.store.runner() as first:
            first.claim("A")
        with self.store.runner() as second:
            self.assertEqual(second.recover(lambda attempt: True), {"A": "failed"})
            self.assertIsNone(second.candidate())
        with self.store.runner() as third:
            third.claim("B")
        with self.store.runner() as fourth:
            self.assertEqual(fourth.recover(lambda attempt: True), {"B": "blocked"})
        self.assertEqual(self.rows("SELECT state, block_reason FROM task ORDER BY seq"),
                         [("failed", None), ("blocked", "effect_uncertain")])
        self.assertEqual(self.rows("SELECT state FROM attempt"), [("interrupted",), ("interrupted",)])

    def test_inaccessible_proof_marks_interrupted_and_stops_admission(self):
        self.add(self.task("A", idempotent=True, max_attempts=2), self.task("B"))
        with self.store.runner() as first:
            first.claim("A", process_receipt="recibo")

        def denied(attempt):
            raise PermissionError("sin permiso de consulta")

        with self.store.runner() as second:
            self.assertEqual(second.recover(denied), {"A": "blocked"})
            self.assertIsNone(second.candidate())
            self.assertEqual(second.recover(lambda attempt: True), {})
        self.assertEqual(self.rows("SELECT state, block_reason FROM task ORDER BY seq"),
                         [("blocked", "process_uncertain"), ("pending", None)])

    def test_recovery_without_proof_does_not_readmit_even_when_idempotent(self):
        self.add(self.task("A", idempotent=True, max_attempts=2))
        with self.store.runner() as first:
            first.claim("A")
        with self.store.runner() as second:
            self.assertEqual(second.recover(), {"A": "blocked"})
            self.assertIsNone(second.claim("A"))
        self.assertEqual(self.rows("SELECT number, state FROM attempt"), [(1, "interrupted")])

    def test_manual_completion_during_pause_is_unique_and_binds_inputs(self):
        self.add(self.task("A", agent="claude", outputs=[("informe", "a/informe.txt")]),
                 self.task("B", depends_on=["A"]), self.task("C", depends_on=["A"]))
        self.store.set_paused(True, "revisión manual")
        before = self.rows("SELECT * FROM event")
        with self.assertRaisesRegex(MissionError, "Faltan salidas"):
            self.store.complete_manual("A")
        self.assertEqual(self.rows("SELECT * FROM event"), before)
        with self.assertRaisesRegex(MissionError, "ejecutor manual"):
            self.store.complete_manual("B")
        output = self.reference("informe", "a/informe.txt")
        diagnostic = self.reference("diagnostico", "a/diagnostico.txt")
        manual = self.store.complete_manual("A", evidence=[output, diagnostic])
        with self.assertRaisesRegex(MissionError, "no está lista"):
            self.store.complete_manual("A", evidence=[output])
        with self.store.read() as conn:
            rows = input_evidence(conn, "B")
            self.assertEqual([(r["attempt_id"], r["path"]) for r in rows], [(manual.id, output.path)])
        self.store.set_paused(False, "continuar")
        with self.store.runner() as cycle:
            with self.assertRaisesRegex(MissionError, "insumos verificados"):
                cycle.claim("B")
            automatic = cycle.claim("B", input_ids=[rows[0]["id"]])
            self.assertEqual(self.finish(automatic, Outcome(True, True, "vigente", inputs_current=True)), "completed")
            stale = cycle.claim("C", input_ids=[rows[0]["id"]])
            self.assertEqual(self.finish(stale), "blocked")
        self.assertEqual(self.rows("SELECT attempt_id, evidence_id FROM attempt_input ORDER BY rowid"),
                         [(automatic.attempt.id, rows[0]["id"]), (stale.attempt.id, rows[0]["id"])])
        self.assertEqual(self.rows("SELECT task_id, state FROM attempt ORDER BY started_at"),
                         [("A", "completed"), ("B", "completed"), ("C", "failed")])

    def test_final_event_failure_rolls_back_state_and_evidence(self):
        self.add(self.task("A", outputs=[("informe", "a/informe.txt")]))
        output = self.reference("informe", "a/informe.txt")
        with self.store.runner() as cycle:
            attempt = cycle.claim("A")
            with open_mission(self.db, MISSION, write=True) as conn:
                conn.execute("""CREATE TRIGGER reject_finish BEFORE INSERT ON event
                              WHEN NEW.kind = 'task_completed'
                              BEGIN SELECT RAISE(ABORT, 'cierre rechazado'); END""")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "cierre rechazado"):
                self.finish(attempt, Outcome(True, True, "correcto", evidence=(output,)))
            self.assertEqual(self.rows("SELECT state, finished_at FROM attempt"), [("running", None)])
            self.assertEqual(self.rows("SELECT state FROM task"), [("running",)])
            self.assertEqual(self.rows("SELECT id FROM evidence"), [])

    def test_event_log_is_append_only(self):
        self.add(self.task("A"))
        with open_mission(self.db, MISSION, write=True) as conn:
            for statement in (
                "UPDATE event SET kind = 'alterado'",
                "DELETE FROM event",
                "INSERT OR REPLACE INTO event VALUES (1, 'fecha', 'alterado', NULL, NULL, '{}')",
            ):
                with self.subTest(statement=statement), self.assertRaisesRegex(sqlite3.IntegrityError, "append-only"):
                    conn.execute(statement)
        self.assertEqual(self.rows("SELECT seq, kind FROM event"), [(1, "task_added")])
