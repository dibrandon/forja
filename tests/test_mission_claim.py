import json
import sqlite3
import subprocess
import sys

from forja.mission import MissionError
from forja.mission.db import open_mission, private_directory
from forja.mission.lock import RunnerBusy
from forja.mission.state import Outcome
from tests.test_mission_state import MISSION, StoreFixture


_COMPETING_RUNNER = """
import sys
from forja.mission.lock import RunnerBusy
from forja.mission.store import MissionStore
store = MissionStore(sys.argv[1], sys.argv[2])
try:
    with store.runner() as run:
        run.recover(lambda attempt: True)
        candidate = run.candidate()
        if candidate is not None:
            run.claim(candidate["id"])
        print("adquirida")
except RunnerBusy:
    print("ocupada")
"""

_CRASHED_RUNNER = """
import os
import sys
from forja.mission.store import MissionStore
with MissionStore(sys.argv[1], sys.argv[2]).runner() as run:
    run.claim("A", process_receipt="huérfano")
    os._exit(0)
"""


class MissionClaimTest(StoreFixture):
    def child(self, script, path):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "-c", script, str(path), MISSION],
            capture_output=True, encoding="utf-8", timeout=15, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_second_process_and_alias_cannot_recover_or_claim(self):
        self.add(self.task("A", idempotent=True, max_attempts=2), self.task("B", root="b"))
        sub = self.db.parent / "sub"
        sub.mkdir()
        alias = sub / ".." / self.db.name
        with self.store.runner() as cycle:
            claim = cycle.claim("A")
            with self.assertRaises(RunnerBusy):
                with self.store.runner():
                    self.fail("Se adquirió el mismo lock dos veces")
            self.assertEqual(self.child(_COMPETING_RUNNER, alias), "ocupada")
            self.assertEqual(self.rows("SELECT task_id, state FROM attempt"), [("A", "running")])
            self.finish(claim)
        lock_path = private_directory(self.db) / "runner.lock"
        lock_before = lock_path.stat()
        self.assertEqual(self.child(_COMPETING_RUNNER, alias), "adquirida")
        self.assertEqual(self.rows("SELECT task_id, state FROM attempt ORDER BY started_at"),
                         [("A", "completed"), ("B", "running")])
        self.assertEqual(lock_path.stat().st_ino, lock_before.st_ino)

    def test_lock_released_when_owner_exits_without_cleanup(self):
        self.add(self.task("A", idempotent=True, max_attempts=2))
        self.child(_CRASHED_RUNNER, self.db)
        with self.store.runner() as cycle:
            self.assertEqual(cycle.recover(lambda attempt: attempt.process_receipt == "huérfano"), {"A": "pending"})
            self.assertEqual(cycle.claim("A").attempt.number, 2)

    def test_orders_by_priority_then_sequence_and_rechecks_precedences(self):
        self.add(self.task("A", priority=3), self.task("B", root="b", priority=3),
                 self.task("C", root="c", priority=100, depends_on=["B"]), self.task("D", priority=-10))
        with self.store.runner() as cycle:
            self.assertIsNone(cycle.claim("B"))
            self.assertIsNone(cycle.claim("C"))
            for task_id in ("A", "B", "C", "D"):
                self.assertEqual(cycle.candidate()["id"], task_id)
                attempt = cycle.claim(task_id)
                self.assertIsNone(cycle.candidate())  # El límite predeterminado es uno.
                self.finish(attempt)
        self.assertEqual(self.rows("SELECT task_id FROM event WHERE kind = 'task_running' ORDER BY seq"),
                         [("A",), ("B",), ("C",), ("D",)])

    def test_tasks_added_during_a_cycle_wait_for_the_next_cycle(self):
        self.add(self.task("A"))
        with self.store.runner() as cycle:
            self.add(self.task("B", priority=100))
            self.finish(cycle.claim("A"))
            self.assertIsNone(cycle.candidate())
        with self.store.runner() as cycle:
            self.assertEqual(cycle.candidate()["id"], "B")

    def test_cancelled_predecessor_cannot_be_claimed(self):
        self.add(self.task("A"), self.task("B", depends_on=["A"]), self.task("C", priority=-10))
        self.store.cancel("A", "no se necesita")
        with self.store.runner() as cycle:
            self.assertIsNone(cycle.claim("B"))
            self.assertEqual(cycle.candidate()["id"], "C")

    def test_invalid_scope_closes_admission_without_an_attempt(self):
        self.add(self.task("A"), self.task("B", root="b", priority=-1))
        (self.project / "a" / "sub").rmdir()
        (self.project / "a").rmdir()
        with self.store.runner() as cycle:
            self.assertIsNone(cycle.claim("A"))
            self.assertIsNone(cycle.claim("B"))
        self.assertEqual(self.rows("SELECT id, state, block_reason FROM task ORDER BY seq"),
                         [("A", "blocked", "scope"), ("B", "pending", None)])
        self.assertEqual(self.rows("SELECT id FROM attempt"), [])

    def test_failed_claim_event_rolls_back_task_and_attempt(self):
        output = self.reference("informe", "a/informe.txt")
        self.add(self.task("M", agent="claude", outputs=[(output.kind, output.path)]),
                 self.task("A", depends_on=["M"]))
        manual = self.store.complete_manual("M", evidence=[output])
        evidence_id, = self.rows("SELECT id FROM evidence WHERE attempt_id = ?", (manual.id,))[0]
        with open_mission(self.db, MISSION, write=True) as conn:
            conn.execute("""CREATE TRIGGER reject_claim BEFORE INSERT ON event
                          WHEN NEW.kind = 'task_running'
                          BEGIN SELECT RAISE(ABORT, 'claim rechazado'); END""")
        before = self.rows("SELECT * FROM event")
        with self.store.runner() as cycle:
            with self.assertRaisesRegex(sqlite3.IntegrityError, "claim rechazado"):
                cycle.claim("A", input_ids=[evidence_id])
        self.assertEqual(self.rows("SELECT state FROM task WHERE id = 'A'"), [("pending",)])
        self.assertEqual(self.rows("SELECT id FROM attempt"), [(manual.id,)])
        self.assertEqual(self.rows("SELECT * FROM attempt_input"), [])
        self.assertEqual(self.rows("SELECT * FROM event"), before)

    def test_launch_permit_requires_persisted_receipt_and_is_single_use(self):
        self.add(self.task("A"), self.task("B"))
        with self.store.runner() as cycle:
            permit = cycle.claim("A")
            with self.assertRaisesRegex(MissionError, "recibo persistido"):
                permit.consume()
            cycle.record_process_receipt(permit.attempt.id, "job-A")
            self.assertEqual(permit.consume().process_receipt, "job-A")
            with self.assertRaisesRegex(MissionError, "ya se consumió"):
                permit.consume()
            with self.assertRaisesRegex(MissionError, "sin recibo"):
                cycle.record_process_receipt(permit.attempt.id, "otro")
            self.finish(permit)
            abandoned = cycle.claim("B", process_receipt="job-B")
        with self.assertRaisesRegex(MissionError, "ya no posee"):
            abandoned.consume()

    def test_codex_grants_are_transactional_and_scoped_to_the_cycle(self):
        self.add(self.task("A", agent="codex", idempotent=True, max_attempts=3),
                 self.task("B", agent="codex"))
        with self.store.runner() as cycle:
            self.assertIsNone(cycle.candidate())
        with self.store.runner(allow_codex="all") as cycle:
            attempt = cycle.claim("A", quota={"code": 0})
            self.finish(attempt, Outcome(False, True, "fallo reintentable"))
            self.assertIsNone(cycle.claim("A", quota={"code": 0}))
            self.finish(cycle.claim("B", quota={"code": 0}))
        with self.store.runner(allow_codex=["A"]) as cycle:
            self.assertIsNone(cycle.claim("A", quota={"code": 2}))
        self.assertEqual(self.rows("SELECT task_id, number FROM attempt ORDER BY started_at"), [("A", 1), ("B", 1)])
        self.assertEqual(self.rows("SELECT block_reason FROM task WHERE id = 'A'"), [("quota",)])
        self.assertTrue(all(json.loads(data)["codex_grant_consumed"] for data, in
                            self.rows("SELECT data_json FROM event WHERE kind = 'task_running'")))


class ParallelClaimTest(StoreFixture):
    parallel = 2

    def test_only_disjoint_roots_share_two_slots(self):
        self.add(self.task("A"), self.task("B", root="a/sub"), self.task("C", root="b"), self.task("D", root="c"))
        with self.store.runner() as cycle:
            first = cycle.claim("A")
            self.assertIsNone(cycle.claim("B"))
            second = cycle.claim("C")
            self.assertIsNone(cycle.claim("D"))
            self.finish(first)
            third = cycle.claim("B")
            self.assertIsNone(cycle.claim("D"))
            self.assertEqual(self.rows("SELECT task_id FROM attempt WHERE state = 'running' ORDER BY task_id"),
                             [("B",), ("C",)])
            self.finish(second)
            self.finish(third)
            self.assertIsNotNone(cycle.claim("D"))
