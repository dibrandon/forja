"""Medición del trabajo: inicio de tareas manuales y desglose por clase (v0.6.0, D6)."""

from datetime import datetime, timedelta, timezone
import io
from contextlib import redirect_stdout

from unittest.mock import patch

from forja.mission import MissionError, db
from forja.cli import main as forja_main
from forja.mission.eta import estimate, lines, work_class
from forja.mission.state import Outcome
from tests.test_mission_claude import EtaTest
from tests.test_mission_state import MISSION


def _past(seconds):
    """Reloj de eventos desplazado: los eventos son append-only y no se reescriben."""
    class Past(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.now(tz) - timedelta(seconds=seconds)
    return patch.object(db, "datetime", Past)


class WorkClassTest(EtaTest):
    def start_ago(self, task_id, seconds):
        with _past(seconds):
            return self.store.start_manual(task_id)

    def test_classification(self):
        self.assertEqual(work_class("shell", "shell"), "motor")
        self.assertEqual(work_class("codex", "codex"), "ejecutores")
        self.assertEqual(work_class("claude", "claude"), "ejecutores")
        self.assertEqual(work_class("manual", "claude"), "coordinador")
        self.assertEqual(work_class("manual", "codex"), "coordinador")
        self.assertEqual(work_class("manual", "manual"), "humano")

    def test_start_measures_direct_work_and_is_idempotent(self):
        self.add(self.task("D", agent="claude"))
        first = self.start_ago("D", 900)
        self.assertEqual(self.store.start_manual("D"), first)
        self.store.complete_manual("D")
        with self.store.read() as conn:
            eta = estimate(conn)
            started, finished = conn.execute(
                "SELECT started_at, finished_at FROM attempt WHERE task_id = 'D'").fetchone()
        self.assertLess(started, finished)
        self.assertAlmostEqual(eta["work_by_class"]["coordinador"], 900, delta=5)
        self.assertEqual(eta["work_by_class"]["humano"], 0)
        self.assertEqual(eta["unmeasured_direct_work"], [])
        self.assertAlmostEqual(eta["effective_work_seconds"], 900, delta=5)

    def test_started_manual_work_counts_while_open(self):
        self.add(self.task("D", agent="claude"))
        self.start_ago("D", 300)
        with self.store.read() as conn:
            eta = estimate(conn)
        self.assertAlmostEqual(eta["work_by_class"]["coordinador"], 300, delta=5)
        self.assertAlmostEqual(eta["effective_work_seconds"], 300, delta=5)
        self.assertTrue(any("Trabajo directo del coordinador pendiente" in r for r in eta["reasons"]))

    def test_close_without_start_is_unmeasured_not_inferred(self):
        self.add(self.task("D", agent="claude"))
        self.store.complete_manual("D")
        with self.store.read() as conn:
            eta = estimate(conn)
        self.assertEqual(eta["work_by_class"]["coordinador"], 0)
        self.assertEqual(eta["unmeasured_direct_work"], ["D"])
        self.assertTrue(any("Sin duración medida" in line for line in lines(eta)))

    def test_human_and_engine_classes(self):
        self.add(self.task("A"), self.task("P", agent="manual", executor="manual"))
        self.finish_shell("A", 300)
        self.start_ago("P", 120)
        self.store.complete_manual("P")
        with self.store.read() as conn:
            eta = estimate(conn)
        self.assertAlmostEqual(eta["work_by_class"]["motor"], 300, delta=5)
        self.assertAlmostEqual(eta["work_by_class"]["humano"], 120, delta=5)
        self.assertEqual(eta["work_by_class"]["coordinador"], 0)
        summary = next(line for line in lines(eta) if line.startswith("Trabajo por clase"))
        self.assertIn("motor 5 min", summary)
        self.assertIn("intervención humana 2 min", summary)

    def test_start_rejects_automatic_and_unready_tasks(self):
        self.add(self.task("A"), self.task("D", agent="claude", depends_on=["A"]))
        with self.assertRaisesRegex(MissionError, "ejecutor manual"):
            self.store.start_manual("A")
        with self.assertRaisesRegex(MissionError, "no está lista"):
            self.store.start_manual("D")
        with self.store.read() as conn:
            kinds = [row[0] for row in conn.execute("SELECT kind FROM event WHERE task_id = 'D'")]
        self.assertNotIn("manual_started", kinds)

    def test_quota_wait_is_measured(self):
        self.add(self.task("C", agent="codex"))
        decision = {"code": 1, "reason": "insuficiente", "observation": {"provider": "codex"}}
        with _past(600):
            self.run_cycle(lambda *a: None, allow_codex=["C"], observe_quota=lambda *a, **k: decision)
        with self.store.read() as conn:
            eta = estimate(conn)
        self.assertAlmostEqual(eta["work_by_class"]["espera_cuota"], 600, delta=5)

    def test_cli_start(self):
        self.add(self.task("D", agent="claude"))
        out = io.StringIO()
        with redirect_stdout(out):
            code = forja_main(["mission", "--db", str(self.db), "start", MISSION, "D"])
        self.assertEqual(code, 0)
        self.assertIn("Tarea D iniciada", out.getvalue())
