"""Ejecutor Claude, guardas de recursión, coordinación, política de cuota, ETA y drive."""

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock, Mock, patch

from forja.mission import MissionError, claude, process, quota
from forja.mission.drive import drive_mission
from forja.mission.eta import estimate, lines
from forja.mission.plan import add_tasks
from forja.mission.process_windows import attempt_environment
from forja.mission.runner import run_mission
from forja.mission.state import Outcome
from tests.test_mission_runner import _OK, RunnerFixture
from tests.test_mission_state import BASE_SHA, MISSION


_CLAUDE_OK = {"code": 0, "reason": "disponible", "observation": {"provider": "claude"}}
_RESULT = {
    "type": "result", "subtype": "success", "is_error": False, "num_turns": 3, "duration_ms": 900,
    "session_id": "6f1c1d6e-0000-4000-8000-000000000001", "terminal_reason": "completed",
    "total_cost_usd": 0.0123, "permission_denials": [], "credential_expires_at": "2026-12-16T21:44:18Z",
    "fast_mode_disabled_reason": "extra_usage_disabled",
    "usage": {"input_tokens": 10, "cache_creation_input_tokens": 200, "cache_read_input_tokens": 300,
              "output_tokens": 40},
    "modelUsage": {"claude-sonnet-5-5": {"provider": "firstParty"}},
}


def _result(**changes):
    payload = json.dumps(_RESULT | changes).encode()
    return process.ProcessResult("exited", True, "éxito", 0, stdout=payload)


def _launched(**changes):
    """Ejecutor sintético que responde con la sesión que FORJA pidió en argv."""
    def execute(command, receipt, qualification):
        argv = list(command.argv)
        return _result(session_id=argv[argv.index("--session-id") + 1], **changes)
    return execute


class ClaudeFixture(RunnerFixture):
    def setUp(self):
        super().setUp()
        profile = patch.object(claude, "qualify", side_effect=self.claude_profile)
        self.claude_qualify = profile.start()
        self.addCleanup(profile.stop)
        env = patch.dict(os.environ, {}, clear=False)
        env.start()
        self.addCleanup(env.stop)
        for name in (*claude.BILLING_VARIABLES, "FORJA_MISSION_ATTEMPT"):
            os.environ.pop(name, None)

    @staticmethod
    def claude_profile(config, scope):
        executable = Path(config["executable"])
        info = executable.stat()
        identity = info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns
        return claude.ClaudeQualification(executable, "2.1.346 (Claude Code)", identity)

    def claude_task(self, task_id, **config):
        task = self.task(task_id, agent="shell")
        task.update(agent="claude", executor="claude")
        task["config"].pop("argv")
        task["config"].update(executable=sys.executable, brief="handoff.md", model="sonnet", **config)
        return task


class ClaudeProfileTest(ClaudeFixture):
    def test_plan_validates_claude_configuration(self):
        self.add(self.claude_task("A", permission_mode="dontAsk", tools=["Read", "Bash(git status)"],
                                  allowed_tools=["Bash(git status)"], effort="high", max_budget_usd=2))
        for bad in ({"permission_mode": "bypassPermissions"}, {"permission_mode": "auto"},
                    {"tools": ["Bash;rm"]}, {"effort": "ultra"}, {"max_budget_usd": -1},
                    {"dangerously_skip_permissions": True}):
            with self.subTest(bad=bad), self.assertRaises(MissionError):
                add_tasks(self.db, MISSION, [self.claude_task("B", **bad)])
        manual = self.task("M", agent="claude")
        add_tasks(self.db, MISSION, [manual])
        self.assertEqual(self.rows("SELECT agent, executor FROM task ORDER BY seq"),
                         [("claude", "claude"), ("claude", "manual")])

    def test_command_profile_is_headless_restricted_and_never_bypasses_permissions(self):
        config = claude.validate_config({
            "executable": sys.executable, "model": "sonnet", "cwd": str(self.project / "a"),
            "write_root": str(self.project / "a"), "timeout": 5, "allowed_tools": ["Bash(git diff *)"],
        })
        argv = claude._command(config, self.project, "6f1c1d6e-0000-4000-8000-000000000002").argv
        for flag in ("-p", "--restricted", "--strict-mcp-config", "--session-id"):
            self.assertIn(flag, argv)
        self.assertEqual(argv[argv.index("--output-format") + 1], "json")
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "acceptEdits")
        self.assertEqual(argv[argv.index("--permission-prompts") + 1], "none")
        self.assertEqual(argv[argv.index("--tools") + 1], "Read,Glob,Grep,Edit,Write")
        joined = " ".join(argv)
        for forbidden in ("dangerously", "bypassPermissions", "--bare"):
            self.assertNotIn(forbidden, joined)

    def test_billing_variables_block_and_prepare_requires_claude_quota(self):
        self.assertIsNone(claude.billing_issue({}))
        self.assertIn("ANTHROPIC_API_KEY", claude.billing_issue({"ANTHROPIC_API_KEY": "x"}))
        config = self.claude_task("A")["config"] | {
            "cwd": str(self.project / "a"), "write_root": str(self.project / "a")}
        profile = self.claude_profile(config, self.project)
        with self.assertRaisesRegex(MissionError, "cuota"):
            claude.prepare(config, self.project, {}, qualification=profile,
                           quota={"code": 0, "observation": {"provider": "codex"}})
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "x"}), self.assertRaisesRegex(MissionError, "API"):
            claude.prepare(config, self.project, {}, qualification=profile, quota=_CLAUDE_OK)
        command = claude.prepare(config, self.project, {"references": []}, qualification=profile,
                                 quota=_CLAUDE_OK)
        self.assertIn(b"<forja_handoff>", command.stdin)
        self.assertIn("forja mission run".encode(), command.stdin)

    def test_usage_and_outcome_from_the_result_document(self):
        profile = claude.ClaudeQualification(Path(sys.executable), "2.1.346 (Claude Code)", ())
        usage = claude.parse_usage(_result(), profile)
        self.assertEqual((usage["input_tokens"], usage["cache_read_input_tokens"], usage["output_tokens"]),
                         (10, 300, 40))
        self.assertTrue(usage["oauth_credential"])
        self.assertEqual(usage["providers"], ["firstParty"])
        self.assertEqual(usage["fast_mode_disabled_reason"], "extra_usage_disabled")
        self.assertIsNone(claude.outcome_issue(usage))
        self.assertIn("error", claude.outcome_issue(claude.parse_usage(_result(is_error=True), profile)))
        truncated = process.ProcessResult("exited", True, "ok", 0, stdout=b"{", stdout_truncated=True)
        self.assertIn("resultado final", claude.outcome_issue(claude.parse_usage(truncated, profile)))
        other = _result(modelUsage={"m": {"provider": "bedrock"}})
        self.assertIn("proveedor", claude.outcome_issue(claude.parse_usage(other, profile)))
        # Subtipo distinto de success sin is_error, coste no finito y sesión ajena.
        silent = _result(subtype="error_during_execution", is_error=None)
        self.assertIn("error_during_execution", claude.outcome_issue(claude.parse_usage(silent, profile)))
        infinite = process.ProcessResult("exited", True, "ok", 0,
                                         stdout=json.dumps(_RESULT).replace("0.0123", "1e309").encode())
        self.assertIsNone(claude.parse_usage(infinite, profile)["estimated_cost_usd"])
        foreign = claude.parse_usage(_result(), profile, expected_session="otra")
        self.assertIn("sesión", claude.outcome_issue(foreign))

    def test_command_tools_require_a_bounded_pattern(self):
        for rule in ("Bash", "Bash()", "Bash(*)", "PowerShell(:*)"):
            with self.subTest(rule=rule), self.assertRaisesRegex(MissionError, "acotado"):
                claude.validate_config({"executable": "auto", "model": "sonnet", "allowed_tools": [rule]})
        claude.validate_config({"executable": "auto", "model": "sonnet", "allowed_tools": ["Bash(git diff *)"]})

    def test_subscription_is_checked_before_launch(self):
        status = {"loggedIn": True, "authMethod": "claude.ai", "apiProvider": "firstParty",
                  "subscriptionType": "pro", "email": "privado"}
        with patch.object(claude, "_probe", return_value=json.dumps(status).encode()):
            self.assertEqual(claude.subscription_issue("claude.exe", "."), (None, "pro"))
        for change in ({"authMethod": "console"}, {"loggedIn": False}, {"subscriptionType": None},
                       {"apiProvider": "bedrock"}):
            with patch.object(claude, "_probe", return_value=json.dumps(status | change).encode()):
                self.assertIsNotNone(claude.subscription_issue("claude.exe", ".")[0])


class ClaudeRunnerTest(ClaudeFixture):
    def test_claude_needs_a_grant_and_quota_and_records_usage(self):
        self.add(self.claude_task("A"))
        execute = Mock(side_effect=_launched())
        observe = Mock(return_value=_CLAUDE_OK)
        self.assertEqual(self.run_cycle(execute, observe_quota=observe), 3)
        observe.assert_not_called()
        self.assertEqual(self.run_cycle(execute, allow_claude="all", observe_quota=observe), 0)
        self.assertEqual(observe.call_args_list[0].args[0], "claude")
        usage, quota_json = self.rows("SELECT usage_json, quota_json FROM attempt")[0]
        self.assertEqual(json.loads(usage)["source"], "claude-print-json")
        self.assertEqual(json.loads(quota_json)["observation"]["provider"], "claude")

    def test_declared_error_fails_the_attempt_even_with_exit_zero(self):
        self.add(self.claude_task("A"))
        observe = Mock(return_value=_CLAUDE_OK)
        execute = Mock(side_effect=_launched(is_error=True, subtype="error_max_turns"))
        self.assertEqual(self.run_cycle(execute, allow_claude=["A"], observe_quota=observe), 1)
        self.assertIn("error_max_turns", self.rows("SELECT reason FROM attempt")[0][0])

    def test_claude_quota_block_does_not_stop_shell_work(self):
        self.add(self.claude_task("A") | {"priority": 5}, self.task("B", root="b"))
        observe = Mock(return_value=_CLAUDE_OK | {"code": 1, "reason": "reserva"})
        self.assertEqual(self.run_cycle(Mock(return_value=_OK), allow_claude="all", observe_quota=observe), 2)
        self.assertEqual(self.states(), [("A", "blocked", "quota"), ("B", "completed", None)])

    def test_an_attempt_cannot_open_cycles(self):
        self.add(self.task("A"))
        with patch.dict(os.environ, {"FORJA_MISSION_ATTEMPT": "abc"}):
            with self.assertRaisesRegex(MissionError, "no puede abrir ciclos"):
                run_mission(self.store, execute=Mock(return_value=_OK))
        self.assertEqual(self.rows("SELECT COUNT(*) FROM attempt"), [(0,)])

    def test_attempt_environment_marks_and_isolates_the_parent_session(self):
        env = attempt_environment("C:/x/abc123.forja-job", {
            "PATH": "p", "CLAUDECODE": "1", "CLAUDE_CODE_MESSAGING_TOKEN": "t",
            "CLAUDE_CONFIG_DIR": "c", "CLAUDE_CODE_SESSION_ID": "s",
        })
        self.assertEqual(env, {"PATH": "p", "CLAUDE_CONFIG_DIR": "c", "FORJA_MISSION_ATTEMPT": "abc123"})


class CoordinationTest(ClaudeFixture):
    def test_single_coordinator_with_verifiable_transfer(self):
        self.assertIsNone(self.store.coordinator())
        self.store.set_coordinator("claude", "inicio de misión")
        with self.assertRaisesRegex(MissionError, "--from claude"):
            self.store.set_coordinator("codex", "relevo sin conocer al vigente")
        with self.assertRaisesRegex(MissionError, "ya es"):
            self.store.set_coordinator("claude", "repetido", expected="claude")
        self.store.set_coordinator("codex", "cuota de Claude agotada", expected="claude")
        self.assertEqual(self.store.coordinator(), "codex")
        events = [json.loads(data) for data, in self.rows(
            "SELECT data_json FROM event WHERE kind = 'coordinator_set' ORDER BY seq")]
        self.assertEqual([(e["agent"], e["previous"]) for e in events], [("claude", None), ("codex", "claude")])
        with self.assertRaises(MissionError):
            self.store.set_coordinator("otro", "agente desconocido", expected="codex")
        # ABA: una transferencia preparada con una revisión antigua se rechaza.
        _, stale = self.store.coordinator(revision=True)
        self.store.set_coordinator("claude", "vuelve Claude", expected="codex")
        self.store.set_coordinator("codex", "otra vez Codex", expected="claude")
        with self.assertRaisesRegex(MissionError, "revisión"):
            self.store.set_coordinator("claude", "decisión antigua", expected="codex", expected_revision=stale)


class QuotaPolicyTest(unittest.TestCase):
    NOW = datetime(2026, 12, 12, 12, tzinfo=timezone.utc)

    def report(self, remaining):
        stamp = self.NOW.isoformat()
        windows = [{"id": "7d", "duration_minutes": 10080, "remaining_percent": remaining,
                    "observed_at": stamp, "resets_at": (self.NOW + timedelta(days=2)).isoformat(),
                    "reset_passed": False, "state": "reserve" if remaining <= 10 else "available"}]
        entry = {"provider": "codex", "source": "fixture", "observed_at": stamp, "freshness": "fresh",
                 "availability": "reserve" if remaining <= 10 else "available", "reserve_percent": 10,
                 "windows": windows}
        return {"schema": quota.model.SCHEMA, "stale_after_minutes": 30, "providers": [entry]}

    def admit(self, remaining, policy, priority=0):
        with patch.object(quota.service, "build_report", return_value=self.report(remaining)):
            return quota.admit("codex", policy, now=self.NOW.timestamp(), priority=priority)["code"]

    def test_mission_reserve_and_priority_override_the_general_reserve(self):
        self.assertEqual(self.admit(8, {}), 1)
        self.assertEqual(self.admit(8, {"codex": {"reserve_percent": 5}}), 0)
        self.assertEqual(self.admit(20, {"codex": {"reserve_percent": 25}}), 1)
        self.assertEqual(self.admit(8, {"codex": {"reserve_priority": 10}}, priority=10), 0)
        self.assertEqual(self.admit(8, {"codex": {"reserve_priority": 10}}, priority=9), 1)
        self.assertEqual(self.admit(8, {"codex": {"reserve_priority": 10, "weekly": 30}}, priority=10), 1)
        for bad in ({"reserve_percent": 120}, {"reserve_priority": "alta"}):
            with self.assertRaises(ValueError):
                quota.validate_policy({"codex": bad})


class EtaTest(ClaudeFixture):
    def finish_shell(self, task_id, seconds):
        with self.store.runner() as cycle:
            permit = cycle.claim(task_id)
        with self.store._write() as conn:
            start = datetime.now(timezone.utc) - timedelta(seconds=seconds)
            conn.execute("UPDATE attempt SET started_at = ? WHERE id = ?",
                         (start.isoformat(), permit.attempt.id))
        self.finish(permit, Outcome(True, True, "ok", exit_code=0))

    def test_eta_interval_from_history_critical_path_and_humans(self):
        self.add(self.task("A"), self.task("B"), self.task("C", depends_on=["B"]),
                 self.task("D", depends_on=["C"]), self.task("H", agent="claude"))
        with self.store.read() as conn:
            self.assertFalse(estimate(conn)["available"])
        self.finish_shell("A", 600)
        self.finish_shell("B", 1200)
        with self.store.read() as conn:
            eta = estimate(conn)
        self.assertTrue(eta["available"])
        self.assertEqual((eta["completed"], eta["total"], eta["progress_percent"]), (2, 5, 40.0))
        low, high = eta["remaining_work_seconds"]
        self.assertEqual((round(low), round(high)), (1200, 2400))
        self.assertEqual(eta["confidence"], "baja")
        self.assertTrue(any("Trabajo directo del coordinador" in reason and "H" in reason
                            for reason in eta["reasons"]))
        self.assertFalse(any("Intervención humana" in reason for reason in eta["reasons"]))
        self.assertTrue(any(line.startswith("Trabajo restante") for line in lines(eta)))
        self.store.cancel("C", "replanificada")
        with self.store.read() as conn:
            eta = estimate(conn)
        self.assertFalse(eta["available"])
        self.assertTrue(any("Sin camino de finalización" in reason and "D" in reason for reason in eta["reasons"]))


class DriveTest(unittest.TestCase):
    def test_waits_for_quota_then_resumes_and_stops_on_operator_blocks(self):
        states = iter([
            ([{"id": "A", "state": "blocked", "block_reason": "quota"}], 1),
            ([{"id": "A", "state": "completed", "block_reason": None}], 2),
        ])
        store = MagicMock()
        store.coordinator.return_value = "claude"
        calls = []

        def fake_state(_):
            tasks, attempts = next(states)
            return tasks, attempts, {}

        with patch("forja.mission.drive._state", side_effect=[([], 0, {}), *[fake_state(None) for _ in range(2)]]):
            code = drive_mission(
                store, run=Mock(side_effect=[2, 0]), resolve_quota=calls.append, log=lambda _: None,
                sleep=Mock(), poll_seconds=60, max_hours=1,
            )
        self.assertEqual((code, calls), (0, ["A"]))

        with patch("forja.mission.drive._state", side_effect=[
                ([], 0, {}), ([{"id": "A", "state": "blocked", "block_reason": "evidence"}], 0, {})]):
            self.assertEqual(drive_mission(store, run=Mock(return_value=2), resolve_quota=calls.append,
                                           log=lambda _: None, sleep=Mock()), 2)

        store.coordinator.side_effect = ["claude", "codex"]
        with patch("forja.mission.drive._state", return_value=([], 0, {})):
            run = Mock()
            self.assertEqual(drive_mission(store, run=run, resolve_quota=calls.append,
                                           log=lambda _: None, sleep=Mock()), 3)
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
