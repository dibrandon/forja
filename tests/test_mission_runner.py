from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import sys
from threading import Barrier, Event
from time import monotonic
import unittest
from unittest.mock import Mock, patch

from forja.mission import codex, process, report, runner, shell
from forja.mission.cli import _verify_block
from forja.mission.db import private_directory
from forja.mission.runner import run_mission
from forja.mission.state import Outcome
from forja.mission.store import MissionRun
from tests.test_mission_state import StoreFixture


_OK = process.ProcessResult("exited", True, "éxito", 0)
_FAIL = process.ProcessResult("exited", True, "fallo", 1)
_QUOTA_OK = {"code": 0, "reason": "disponible", "observation": {"provider": "codex"}}
_QUALIFIED = process.Qualification(process.METHOD, "prueba", True, "sintético")


class RunnerFixture(StoreFixture):
    def setUp(self):
        super().setUp()
        self.private = private_directory(self.db)
        supervisor = patch.object(process, "qualify", return_value=_QUALIFIED)
        self.qualify = supervisor.start()
        self.addCleanup(supervisor.stop)
        profile = patch.object(codex, "qualify", side_effect=self.synthetic_profile)
        self.profile = profile.start()
        self.addCleanup(profile.stop)

    @staticmethod
    def synthetic_profile(config, scope):
        executable = Path(config["executable"])
        info = executable.stat()
        identity = info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns
        return codex.CodexQualification(executable, "codex-cli 0.166.0", identity)

    def run_cycle(self, execute, **kwargs):
        return run_mission(self.store, execute=execute, **kwargs)

    def states(self):
        return self.rows("SELECT id, state, block_reason FROM task ORDER BY seq")

    def await_event(self, event):
        self.assertTrue(event.wait(timeout=10), "No llegó la señal del ejecutor")


class MissionAdmissionTest(RunnerFixture):
    def test_denied_quota_blocks_without_attempt_or_provider_launch(self):
        self.add(self.task("A", agent="codex"), self.task("B", agent="codex"))
        execute = Mock(return_value=_OK)
        for task_id, code in (("A", 1), ("B", 2)):
            decision = {
                "code": code, "reason": "insuficiente" if code == 1 else "desconocida",
                "observation": {"provider": "codex", "source": "fixture"},
            }
            observe = Mock(return_value=decision)
            self.assertEqual(self.run_cycle(execute, allow_codex=[task_id], observe_quota=observe), 2)
            observe.assert_called_once_with("codex", {"codex": {"weekly": 30}}, priority=0)
            self.store.resolve(task_id, "caso siguiente", verify=lambda blocked: True)
        self.assertEqual(self.rows("SELECT id FROM attempt"), [])
        self.assertEqual(
            [json.loads(data)["details"]["code"] for data, in self.rows(
                "SELECT data_json FROM event WHERE kind = 'task_blocked' ORDER BY seq"
            )],
            [1, 2],
        )
        self.qualify.assert_not_called()
        self.profile.assert_not_called()
        execute.assert_not_called()

    def test_positive_quota_is_renewed_after_profile_before_claim(self):
        self.add(self.task("A", agent="codex"))
        expired = _QUOTA_OK | {"code": 2, "reason": "la ventana expiró"}
        observe = Mock(side_effect=[_QUOTA_OK, expired])
        execute = Mock(return_value=_OK)
        self.assertEqual(self.run_cycle(execute, allow_codex="all", observe_quota=observe), 2)
        self.assertEqual(self.states(), [("A", "blocked", "quota")])
        self.assertEqual(observe.call_count, 2)
        self.profile.assert_called_once()
        execute.assert_not_called()
        self.assertEqual(self.rows("SELECT id FROM attempt"), [])

    def test_codex_grant_allows_one_attempt_and_preserves_capture_and_usage(self):
        self.add(self.task("A", agent="codex", idempotent=True, max_attempts=2))
        jsonl = b'{"type":"turn.completed","usage":{"input_tokens":8,"cached_input_tokens":3,"output_tokens":2}}\n'
        stderr = b"x" * (process.CAPTURE_LIMIT + 1)
        execute = Mock(side_effect=[process.ProcessResult("exited", True, "fallo", 1, jsonl, stderr), _OK])
        observe = Mock(return_value=_QUOTA_OK)
        self.assertEqual(self.run_cycle(execute, observe_quota=observe), 3)
        execute.assert_not_called()
        observe.assert_not_called()
        self.assertEqual(self.run_cycle(execute, allow_codex=["A"], observe_quota=observe), 3)
        self.assertEqual(self.run_cycle(execute, observe_quota=observe), 3)
        self.assertEqual(self.run_cycle(execute, allow_codex="all", observe_quota=observe), 0)
        self.assertEqual(execute.call_count, 2)
        self.assertEqual(observe.call_count, 4)
        rows = self.rows("SELECT id, number, state, process_receipt, usage_json, quota_json FROM attempt ORDER BY number")
        self.assertEqual([(row[1], row[2]) for row in rows], [(1, "failed"), (2, "completed")])
        attempt_id, _, _, receipt, raw_usage, raw_quota = rows[0]
        self.assertTrue(Path(receipt).is_file())
        self.assertEqual(json.loads(raw_quota), _QUOTA_OK)
        usage = json.loads(raw_usage)
        self.assertEqual((usage["input_tokens"], usage["cached_input_tokens"], usage["output_tokens"]), (8, 3, 2))
        self.assertIsNone(usage["reasoning_output_tokens"])
        stdout = usage["captures"]["stdout"]
        self.assertEqual(stdout["path"], f"capture-{attempt_id}/stdout.jsonl")
        self.assertEqual((self.private / stdout["path"]).read_bytes(), jsonl)
        self.assertEqual(stdout["sha256"], hashlib.sha256(jsonl).hexdigest())
        self.assertFalse(stdout["truncated"])
        saved_stderr = usage["captures"]["stderr"]
        self.assertTrue(saved_stderr["truncated"])
        self.assertEqual((self.private / saved_stderr["path"]).stat().st_size, process.CAPTURE_LIMIT)
        command = execute.call_args_list[0].args[0]
        self.assertIn("features.multi_agent=false", command.argv)
        self.assertIn(b"<forja_handoff>", command.stdin)
        grants = self.rows("SELECT data_json FROM event WHERE kind = 'task_running'")
        self.assertTrue(all(json.loads(data)["codex_grant_consumed"] for data, in grants))

    def test_codex_all_grants_each_task_once(self):
        self.add(*(self.task(task_id, agent="codex", idempotent=True, max_attempts=2)
                   for task_id in ("A", "B")))
        execute = Mock(return_value=_FAIL)
        self.assertEqual(self.run_cycle(execute, allow_codex="all", observe_quota=Mock(return_value=_QUOTA_OK)), 3)
        self.assertEqual(self.rows("SELECT task_id, number FROM attempt ORDER BY started_at"), [("A", 1), ("B", 1)])

    def producer(self, *, max_attempts=1, idempotent=False):
        reference = self.reference("informe", "a/origen.txt")
        self.add(self.task("M", agent="claude", outputs=[(reference.kind, reference.path)]),
                 self.task("A", depends_on=["M"], root="b", max_attempts=max_attempts,
                           idempotent=idempotent, outputs=[("validación", "b/resultado.txt")]))
        self.store.complete_manual("M", evidence=[reference])
        return self.project / reference.path

    def test_stale_reference_blocks_admission_and_preserves_original_digest(self):
        artifact = self.producer()
        original_digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        artifact.write_bytes(b"modificada")
        execute = Mock(return_value=_OK)
        self.assertEqual(self.run_cycle(execute), 2)
        self.assertEqual(self.states(), [("M", "completed", None), ("A", "blocked", "evidence")])
        self.assertEqual(self.rows("SELECT sha256 FROM evidence"), [(original_digest,)])
        self.assertEqual(self.rows("SELECT task_id FROM attempt"), [("M",)])
        execute.assert_not_called()

    def test_inputs_and_outputs_are_bound_and_checked_before_success(self):
        artifact = self.producer()

        def execute(command, receipt, qualification):
            self.assertEqual(
                self.rows("SELECT t.id, a.process_receipt FROM task t JOIN attempt a ON a.task_id = t.id "
                          "JOIN attempt_input i ON i.attempt_id = a.id WHERE a.state = 'running'"),
                [("A", receipt)],
            )
            (command.cwd / "resultado.txt").write_bytes(b"resultado")
            artifact.write_text("cambió durante la ejecución", encoding="utf-8")
            return _OK

        self.assertEqual(self.run_cycle(execute), 2)
        self.assertEqual(self.states()[-1], ("A", "blocked", "evidence"))
        self.assertEqual(self.rows("SELECT path, sha256 FROM evidence WHERE path = 'b/resultado.txt'"),
                         [("b/resultado.txt", hashlib.sha256(b"resultado").hexdigest())])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM attempt_input"), [(1,)])

    def test_reference_changed_during_preparation_blocks_before_claim(self):
        artifact = self.producer()

        def qualify(directory):
            artifact.write_bytes(b"modificada tras el primer handoff")
            return _QUALIFIED

        self.qualify.side_effect = qualify
        execute = Mock(return_value=_OK)
        self.assertEqual(self.run_cycle(execute), 2)
        self.assertEqual(self.states()[-1], ("A", "blocked", "evidence"))
        self.assertEqual(self.rows("SELECT task_id FROM attempt"), [("M",)])
        execute.assert_not_called()

    def test_slow_report_does_not_prevent_attempt_commit_or_cause_reexecution(self):
        self.producer(max_attempts=2, idempotent=True)
        reading = Event()
        resume_report = Event()
        executing = Event()
        evidence_issue = report.evidence_issue

        def slow_read(*args, **kwargs):
            reading.set()
            self.await_event(resume_report)
            return evidence_issue(*args, **kwargs)

        def produce(command, receipt, qualification):
            executing.set()
            self.await_event(reading)
            (command.cwd / "resultado.txt").write_bytes(b"resultado")
            return _OK

        execute = Mock(side_effect=produce)
        with patch.object(report, "evidence_issue", side_effect=slow_read), ThreadPoolExecutor(2) as pool:
            cycle = pool.submit(self.run_cycle, execute)
            self.await_event(executing)
            snapshot = pool.submit(report.mission_report, self.store)
            try:
                self.assertEqual(cycle.result(timeout=10), 0)
            finally:
                resume_report.set()
            self.assertIn("A · running", snapshot.result(timeout=10))
        self.assertEqual(self.run_cycle(execute), 0)
        execute.assert_called_once()
        self.assertEqual(self.rows("SELECT state FROM attempt WHERE task_id = 'A'"), [("completed",)])

    def test_reference_changed_during_receipt_preparation_blocks_before_claim(self):
        artifact = self.producer()
        prepare = process.prepare_receipt

        def prepare_receipt(directory):
            receipt = prepare(directory)
            artifact.write_bytes(b"modificada al preparar el recibo")
            return receipt

        execute = Mock(return_value=_OK)
        with patch.object(process, "prepare_receipt", side_effect=prepare_receipt):
            self.assertEqual(self.run_cycle(execute), 2)
        execute.assert_not_called()
        self.assertEqual(self.states()[-1], ("A", "blocked", "evidence"))
        self.assertEqual(self.rows("SELECT task_id FROM attempt"), [("M",)])
        self.assertEqual(list(self.private.glob("*.forja-job")), [])

    def test_reference_changed_after_claim_blocks_in_worker_before_launch(self):
        artifact = self.producer(max_attempts=2)
        original = artifact.read_bytes()
        claim = MissionRun.claim

        def change_after_claim(cycle, *args, **kwargs):
            permit = claim(cycle, *args, **kwargs)
            artifact.write_bytes(b"modificada tras reclamar")
            return permit

        execute = Mock(return_value=_OK)
        with patch.object(MissionRun, "claim", change_after_claim):
            self.assertEqual(self.run_cycle(execute), 2)
        execute.assert_not_called()
        self.assertEqual(self.states()[-1], ("A", "blocked", "evidence"))
        state, reason = self.rows("SELECT state, reason FROM attempt WHERE task_id = 'A'")[0]
        self.assertEqual(state, "failed")
        self.assertIn("a/origen.txt (digest_distinto)", reason)
        artifact.write_bytes(original)
        self.store.resolve("A", "insumo restaurado", verify=lambda blocked: _verify_block(self.store, blocked))
        self.assertEqual(self.states()[-1], ("A", "pending", None))

    def test_reference_changed_while_collecting_output_blocks_completion(self):
        artifact = self.producer()
        collect = runner.collect_outputs

        def collect_outputs(*args, **kwargs):
            outputs = collect(*args, **kwargs)
            artifact.write_bytes(b"modificada durante la recogida")
            return outputs

        (self.project / "b/resultado.txt").write_bytes(b"salida")
        with patch.object(runner, "collect_outputs", side_effect=collect_outputs):
            self.assertEqual(self.run_cycle(Mock(return_value=_OK)), 2)
        self.assertEqual(self.states()[-1], ("A", "blocked", "evidence"))
        reason, = self.rows("SELECT reason FROM attempt WHERE task_id = 'A'")[0]
        self.assertIn("a/origen.txt (digest_distinto)", reason)

    def test_ended_non_idempotent_timeout_blocks_for_reconciliation(self):
        self.add(self.task("A", max_attempts=2))
        execute = Mock(return_value=process.ProcessResult("timed_out", True, "Timeout y árbol cerrado"))
        self.assertEqual(self.run_cycle(execute), 2)
        self.assertEqual(self.run_cycle(execute), 2)
        execute.assert_called_once()
        self.assertEqual(self.states(), [("A", "blocked", "effect_uncertain")])
        self.assertEqual(self.rows("SELECT state FROM attempt WHERE task_id = 'A'"), [("failed",)])

    def test_missing_output_blocks_success(self):
        self.add(self.task("A", outputs=[("informe", "a/ausente.txt")]))
        self.assertEqual(self.run_cycle(Mock(return_value=_OK)), 2)
        self.assertEqual(self.states(), [("A", "blocked", "evidence")])
        usage, = self.rows("SELECT usage_json FROM attempt")[0]
        self.assertIn("a/ausente.txt", json.loads(usage)["evidence_issue"])

    def test_late_result_does_not_replace_closed_attempt(self):
        self.add(self.task("A"))

        def execute(command, receipt, qualification):
            attempt_id, run_id = self.rows("SELECT id, run_id FROM attempt")[0]
            self.assertEqual(self.store.finish(attempt_id, run_id, Outcome(False, True, "cierre previo")), "failed")
            return _OK

        self.assertEqual(self.run_cycle(execute), 1)
        self.assertEqual(self.rows("SELECT state, reason, usage_json FROM attempt"), [("failed", "cierre previo", None)])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM event WHERE kind LIKE 'task_completed'"), [(0,)])

    def test_supervisor_failure_blocks_without_claim(self):
        self.add(self.task("A"))
        self.qualify.return_value = process.Qualification(process.METHOD, "prueba", False, "sin contención")
        execute = Mock(return_value=_OK)
        self.assertEqual(self.run_cycle(execute), 2)
        execute.assert_not_called()
        self.assertEqual(self.states(), [("A", "blocked", "supervisor")])
        self.assertEqual(self.rows("SELECT * FROM attempt"), [])


class MissionDrainTest(RunnerFixture):
    parallel = 2

    def test_disjoint_roots_overlap_and_nested_root_waits(self):
        self.add(self.task("A", priority=3), self.task("B", root="b", priority=1),
                 self.task("C", root="a/sub", priority=2))
        first_pair = Barrier(2, timeout=10)
        starts, ends = {}, {}

        def execute(command, receipt, qualification):
            root = command.write_root.name
            starts[root] = monotonic()
            if root in {"a", "b"}:
                first_pair.wait()
                self.assertEqual(run_mission(self.store), 4)
            ends[root] = monotonic()
            return _OK

        self.assertEqual(self.run_cycle(execute), 0)
        self.assertLess(max(starts["a"], starts["b"]), min(ends["a"], ends["b"]))
        self.assertGreaterEqual(starts["sub"], ends["a"])
        self.assertEqual(self.rows("SELECT task_id FROM event WHERE kind = 'task_running' ORDER BY seq"),
                         [("A",), ("B",), ("C",)])

    def test_pause_drains_two_tasks_and_defers_new_registrations(self):
        self.add(self.task("A", priority=3), self.task("B", root="b", priority=2),
                 self.task("C", root="c", priority=1))
        both_started = Barrier(2, timeout=10)
        paused = Event()

        def execute(command, receipt, qualification):
            both_started.wait()
            if command.cwd.name == "a":
                self.store.set_paused(True, "pausa de prueba")
                self.add(self.task("D", priority=100))
                paused.set()
            self.await_event(paused)
            return _OK

        self.assertEqual(self.run_cycle(execute), 3)
        self.assertEqual(self.states(), [("A", "completed", None), ("B", "completed", None),
                                         ("C", "pending", None), ("D", "pending", None)])
        no_launch = Mock(return_value=_OK)
        self.assertEqual(self.run_cycle(no_launch), 3)
        no_launch.assert_not_called()
        self.store.set_paused(False, "reanudación de prueba")
        self.assertEqual(self.run_cycle(Mock(return_value=_OK)), 0)

    def test_terminal_failure_drains_admitted_work_and_stops_admissions(self):
        self.add(self.task("A", priority=2), self.task("B", root="b", priority=1),
                 self.task("C", root="a/sub"))
        both_started = Barrier(2, timeout=10)
        failure_recorded = Event()
        real_finish = self.store.finish

        def finish(*args, **kwargs):
            state = real_finish(*args, **kwargs)
            if state == "failed":
                failure_recorded.set()
            return state

        def execute(command, receipt, qualification):
            both_started.wait()
            if command.cwd.name == "a":
                return _FAIL
            self.assertEqual(command.cwd.name, "b")
            self.await_event(failure_recorded)
            return _OK

        with patch.object(self.store, "finish", side_effect=finish):
            self.assertEqual(self.run_cycle(execute), 1)
        self.assertEqual(self.states(), [("A", "failed", None), ("B", "completed", None), ("C", "pending", None)])

    def test_quota_block_drains_admitted_work_and_keeps_admitting_others(self):
        self.add(self.task("A", priority=3), self.task("B", agent="codex", root="b", priority=2),
                 self.task("C", root="c", priority=1))
        started = Event()
        blocked = Event()
        real_block = MissionRun.block_candidate

        def observe(provider, policy, **_):
            self.await_event(started)
            return _QUOTA_OK | {"code": 1, "reason": "reserva protegida"}

        def execute(command, receipt, qualification):
            if command.cwd.name == "c":
                return _OK
            self.assertEqual(command.cwd.name, "a")
            started.set()
            self.await_event(blocked)
            self.assertEqual(run_mission(self.store), 4)
            return _OK

        def block(cycle, *args, **kwargs):
            result = real_block(cycle, *args, **kwargs)
            self.assertTrue(result)
            blocked.set()
            return result

        with patch.object(MissionRun, "block_candidate", new=block):
            self.assertEqual(self.run_cycle(execute, allow_codex="all", observe_quota=observe), 2)
        # La cuota de B es una espera de recursos de B: C sigue siendo admisible en el mismo ciclo.
        self.assertEqual(self.states(), [("A", "completed", None), ("B", "blocked", "quota"), ("C", "completed", None)])

    def test_interrupted_admission_drains_worker_before_releasing_lock(self):
        self.add(self.task("A", priority=2), self.task("B", root="b"))
        started = Event()
        interrupted = Event()
        prepare = shell.prepare

        def prepare_or_interrupt(config, scope):
            if Path(config["cwd"]).name == "b":
                self.await_event(started)
                interrupted.set()
                raise KeyboardInterrupt
            return prepare(config, scope)

        def execute(command, receipt, qualification):
            started.set()
            self.await_event(interrupted)
            self.assertEqual(run_mission(self.store), 4)
            return _OK

        with patch.object(shell, "prepare", side_effect=prepare_or_interrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.run_cycle(execute)
        self.assertEqual(self.states(), [("A", "completed", None), ("B", "pending", None)])
        self.assertEqual(self.run_cycle(Mock(return_value=_OK)), 0)


class MissionRecoveryTest(RunnerFixture):
    def test_one_slot_manual_dependencies_and_new_tasks_wait_for_another_cycle(self):
        self.add(self.task("A"), self.task("M", agent="claude", depends_on=["A"]),
                 self.task("B", root="b", depends_on=["M"]), self.task("C", root="c"))
        launches = []

        def execute(command, receipt, qualification):
            root = command.write_root.name
            launches.append(root)
            self.assertEqual(self.rows("SELECT COUNT(*) FROM attempt WHERE state = 'running'"), [(1,)])
            if root == "a":
                self.add(self.task("D", root="b", priority=100))
            return _OK

        self.assertEqual(self.run_cycle(execute), 3)
        self.assertEqual(launches, ["a", "c"])
        self.assertEqual(self.states(), [("A", "completed", None), ("M", "pending", None),
                                         ("B", "pending", None), ("C", "completed", None), ("D", "pending", None)])
        self.store.complete_manual("M")
        self.assertEqual(self.run_cycle(execute), 0)
        self.assertEqual(self.rows("SELECT task_id FROM event WHERE kind = 'task_running' ORDER BY seq"),
                         [("A",), ("C",), ("D",), ("B",)])

    def test_recovery_confirms_receipt_and_retries_with_a_new_attempt(self):
        self.add(self.task("A", idempotent=True, max_attempts=2))
        with self.store.runner() as cycle:
            receipt = process.prepare_receipt(self.private)
            orphan = cycle.claim("A", process_receipt=receipt).attempt
        self.assertEqual(self.run_cycle(Mock(return_value=_OK)), 0)
        self.assertEqual(self.rows("SELECT number, state FROM attempt ORDER BY number"),
                         [(1, "interrupted"), (2, "completed")])
        self.assertIsNone(self.store.finish(orphan.id, orphan.run_id, Outcome(True, True, "tardío")))

    def test_uncertain_orphan_blocks_and_never_starts_replacement(self):
        self.add(self.task("A", idempotent=True, max_attempts=2), self.task("B", root="b"))
        with self.store.runner() as cycle:
            cycle.claim("A", process_receipt="recibo no acreditado")
        execute = Mock(return_value=_OK)
        self.assertEqual(self.run_cycle(execute), 2)
        self.assertEqual(self.states(), [("A", "blocked", "process_uncertain"), ("B", "pending", None)])
        self.assertEqual(self.rows("SELECT task_id, state FROM attempt"), [("A", "interrupted")])
        execute.assert_not_called()

    def test_ordinary_failure_retries_but_uncertain_tree_never_retries(self):
        self.add(self.task("A", idempotent=True, max_attempts=3), self.task("B", root="b"))
        execute = Mock(side_effect=[_FAIL, process.ProcessResult("timed_out", None, "árbol incierto")])
        self.assertEqual(self.run_cycle(execute), 2)
        self.assertEqual(execute.call_count, 2)
        self.assertEqual(self.states(), [("A", "blocked", "process_uncertain"), ("B", "pending", None)])
        self.assertEqual(self.rows("SELECT number, state FROM attempt ORDER BY number"), [(1, "failed"), (2, "failed")])


@unittest.skipUnless(os.name == "nt", "El supervisor de la misión solo está cualificado para Windows")
class MissionProcessIntegrationTest(StoreFixture):
    def test_real_shell_records_output_and_timeout_through_runner(self):
        task = self.task("A", outputs=[("informe", "a/resultado.txt")])
        task["config"]["argv"] = [
            sys.executable, "-I", "-c",
            "from pathlib import Path; Path('resultado.txt').write_bytes(b'FORJA'); print('salida')",
        ]
        task["config"]["timeout"] = 10
        self.add(task)
        self.assertEqual(run_mission(self.store), 0)
        self.assertEqual(self.rows("SELECT sha256 FROM evidence"), [(hashlib.sha256(b"FORJA").hexdigest(),)])

        slow = self.task("B", root="b", depends_on=["A"])
        slow["config"]["argv"] = [sys.executable, "-I", "-c", "import time; time.sleep(20)"]
        self.add(slow)
        self.assertEqual(run_mission(self.store), 2)
        self.assertEqual(self.rows("SELECT state, block_reason FROM task WHERE id = 'B'"),
                         [("blocked", "effect_uncertain")])
        attempt, = self.rows("SELECT reason, process_receipt FROM attempt WHERE task_id = 'B'")
        self.assertIn("Timeout y árbol cerrado", attempt[0])
        self.assertTrue(Path(attempt[1]).read_bytes().endswith(b"armed\nended\n"))
