import json
import os
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from forja.quota import claude_usage, service
from forja.quota.config import load_config
from forja.quota.model import evaluate

FAKE = str(Path(__file__).parent / "fixtures" / "fake_claude.py")
CMD = [sys.executable, FAKE, *claude_usage.ARGS]


class ClaudeUsageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.log = self.home / "argv.log"
        self.env = mock.patch.dict(os.environ, {"FAKE_CLAUDE_LOG": str(self.log), "FAKE_CLAUDE_MODE": "ok"})
        self.env.start()
        self.cfg = load_config(self.home)

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def calls(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def collect(self, now=None, offline=False):
        return service.collect_claude(self.home, self.cfg, offline=offline, now=now, command=CMD)

    def test_fixed_arguments_only_send_usage(self):
        self.assertEqual(claude_usage.ARGS[:2], ("-p", "/usage"))
        self.assertNotIn("--resume", claude_usage.ARGS)
        self.assertNotIn("--continue", claude_usage.ARGS)
        for flag in ("--no-session-persistence", "--safe-mode", "--strict-mcp-config", "--tools"):
            self.assertIn(flag, claude_usage.ARGS)
        self.assertEqual(claude_usage.ARGS[claude_usage.ARGS.index("--tools") + 1], "")

    def test_reads_structured_report_in_an_empty_directory(self):
        report, evidence = claude_usage.read_usage(self.home / "cwd", 15, CMD)
        self.assertEqual(evidence["num_turns"], 0)
        call = self.calls()[0]
        self.assertEqual(call["argv"], list(claude_usage.ARGS))
        self.assertEqual(Path(call["cwd"]).name, "cwd")
        self.assertEqual(os.listdir(self.home / "cwd"), [])
        obs = claude_usage.observation_from_report(report, 1000)
        ids = [w.id for w in obs.windows]
        self.assertEqual(ids, ["session", "weekly_all", "weekly_scoped:model=Opus"])
        session, weekly, scoped = obs.windows
        self.assertEqual((session.used_percent, session.duration_minutes), (20, 300))
        self.assertEqual(weekly.duration_minutes, 10080)
        self.assertEqual(session.resets_at, int(datetime(2099, 12, 6, 22, 30, tzinfo=timezone.utc).timestamp()))
        self.assertIsNone(scoped.resets_at)
        self.assertEqual(obs.details["usage_limits"][2]["scope"], {"model": {"display_name": "Opus"}})

    def test_missing_report_is_an_error_not_text_parsing(self):
        os.environ["FAKE_CLAUDE_MODE"] = "no_report"
        with self.assertRaisesRegex(claude_usage.UsageError, "usage_report"):
            claude_usage.read_usage(self.home / "cwd", 15, CMD)
        os.environ["FAKE_CLAUDE_MODE"] = "null_limits"
        with self.assertRaisesRegex(claude_usage.UsageError, "rate_limits nulo"):
            claude_usage.read_usage(self.home / "cwd", 15, CMD)

    def test_inference_is_detected(self):
        os.environ["FAKE_CLAUDE_MODE"] = "inference"
        with self.assertRaises(claude_usage.InferenceDetected):
            claude_usage.read_usage(self.home / "cwd", 15, CMD)

    def test_silent_process_times_out(self):
        os.environ["FAKE_CLAUDE_MODE"] = "hang"
        started = time.monotonic()
        with self.assertRaisesRegex(claude_usage.UsageError, "tiempo límite"):
            claude_usage.read_usage(self.home / "cwd", 2, CMD)
        self.assertLess(time.monotonic() - started, 15)

    def test_unknown_window_group_has_unknown_duration(self):
        obs = claude_usage.observation_from_report({"rate_limits": {"limits": [
            {"kind": "monthly_x", "group": "monthly", "percent": 5, "resets_at": "bad"}]}}, 1)
        self.assertIsNone(obs.windows[0].duration_minutes)
        self.assertIsNone(obs.windows[0].resets_at)

    def test_service_uses_usage_and_respects_min_interval(self):
        now = int(time.time())
        obs = self.collect(now)
        self.assertEqual(obs.source, "claude-usage")
        entry = evaluate(obs, now + 5, 30, 0)
        self.assertEqual(entry["freshness"], "fresh")
        self.assertEqual(entry["windows"][0]["remaining_percent"], 80.0)
        again = self.collect(now + 60)
        self.assertEqual(again.source, "claude-usage-cache")
        self.assertEqual(len(self.calls()), 1)
        self.collect(now + 400)
        self.assertEqual(len(self.calls()), 2)

    def test_failure_keeps_last_valid_observation_with_error(self):
        now = int(time.time())
        first = self.collect(now)
        os.environ["FAKE_CLAUDE_MODE"] = "no_report"
        obs = self.collect(now + 400)
        self.assertEqual(obs.source, "claude-usage-cache")
        self.assertEqual(obs.observed_at, first.observed_at)
        self.assertTrue(any("usage_report" in e for e in obs.errors))
        # the failed attempt also counts for the interval and is reported again
        obs = self.collect(now + 450)
        self.assertEqual(len(self.calls()), 2)
        self.assertTrue(any("último intento" in e for e in obs.errors))

    def test_inference_disables_the_source(self):
        os.environ["FAKE_CLAUDE_MODE"] = "inference"
        obs = self.collect(1000)
        self.assertTrue(any("desactivada" in e for e in obs.errors))
        os.environ["FAKE_CLAUDE_MODE"] = "ok"
        obs = self.collect(100000)
        self.assertEqual(len(self.calls()), 1)
        self.assertEqual(obs.windows, [])
        self.assertTrue(any("desactivada" in e for e in obs.errors))

    def test_damaged_cache_is_ignored(self):
        (self.home / service.USAGE_CACHE).write_text(json.dumps(
            {"schema": service.USAGE_SCHEMA, "observation": {"bogus": 1}}), encoding="utf-8")
        obs = self.collect(offline=True)
        self.assertEqual(obs.source, "claude-statusline")

    def test_doctor_inference_disables_the_source(self):
        from forja.quota import doctor
        os.environ["FAKE_CLAUDE_MODE"] = "inference"
        with mock.patch.object(claude_usage, "command", return_value=CMD),                 mock.patch.object(claude_usage, "claude_version", return_value="9.9.9"),                 mock.patch.object(doctor.codex_appserver, "codex_version", return_value="x"),                 mock.patch.object(doctor.codex_appserver, "read_rate_limits",
                                  side_effect=doctor.codex_appserver.AppServerError("simulado")),                 mock.patch.dict(os.environ, {"CODEX_HOME": str(self.home / "codex"),
                                             "CLAUDE_CONFIG_DIR": str(self.home / "claude")}):
            checks = {c["check"]: c for c in doctor.run_checks(offline=False, home=self.home)
                      if c["check"].startswith("claude_usage")}
        self.assertEqual(checks["claude_usage"]["status"], "fail")
        os.environ["FAKE_CLAUDE_MODE"] = "ok"
        obs = self.collect(int(time.time()))
        self.assertTrue(any("desactivada" in e for e in obs.errors))
        self.assertEqual(len([c for c in self.calls() if "--version" not in c["argv"]]), 1)

    def test_offline_never_starts_claude(self):
        obs = self.collect(offline=True)
        self.assertEqual(self.calls(), [])
        self.assertEqual(obs.source, "claude-statusline")
        self.assertTrue(any("sin conexión" in n for n in obs.notes))

    def test_read_only_cache_never_starts_claude(self):
        from forja.quota import service
        with mock.patch.object(service, "_writable", return_value=False):
            obs = self.collect()
        self.assertEqual(self.calls(), [])
        self.assertTrue(any("solo lectura" in n for n in obs.notes))

    def test_newer_statusline_wins(self):
        from forja.quota import claude_statusline
        now = int(time.time())
        self.collect(now - 3600)
        payload = {"session_id": "s", "cost": {"total_api_duration_ms": 5},
                   "rate_limits": {"five_hour": {"used_percentage": 50, "resets_at": now + 3600}}}
        claude_statusline.ingest(payload, self.home, now=now + 10)
        obs = self.collect(now + 10, offline=True)
        self.assertEqual(obs.source, "claude-statusline")

    def test_find_executable_prefers_env_then_highest_extension(self):
        with mock.patch.dict(os.environ, {"FORJA_CLAUDE_BIN": "X:/claude.exe"}):
            self.assertEqual(claude_usage.find_executable(), "X:/claude.exe")
        exe = "claude.exe" if os.name == "nt" else "claude"
        for version in ("2.1.9", "2.1.337", "2.0.500"):
            d = self.home / ".vscode" / "extensions" / f"anthropic.claude-code-{version}-x" / "resources" / "native-binary"
            d.mkdir(parents=True)
            (d / exe).write_text("", encoding="utf-8")
        with mock.patch.dict(os.environ, {"FORJA_CLAUDE_BIN": ""}), \
                mock.patch("shutil.which", return_value=None), \
                mock.patch("pathlib.Path.home", return_value=self.home):
            self.assertIn("2.1.337", claude_usage.find_executable())


if __name__ == "__main__":
    unittest.main()
