import json
import os
import tempfile
import unittest
from pathlib import Path

from forja.quota import claude_statusline as sl
from forja.quota.model import evaluate

NOW = 1_800_000_000


def payload(api_ms=1000, five=20, seven=5, session="s1", transcript=None, rate_limits=True):
    data = {
        "session_id": session,
        "transcript_path": transcript,
        "cwd": "D:/secret/project",
        "model": {"id": "claude-test-1", "display_name": "Test"},
        "effort": {"level": "high"},
        "context_window": {"used_percentage": 42.4, "context_window_size": 200000},
        "cost": {"total_api_duration_ms": api_ms, "total_cost_usd": 1.23},
        "version": "9.9.9",
    }
    if rate_limits:
        data["rate_limits"] = {
            "five_hour": {"used_percentage": five, "resets_at": NOW + 3600},
            "seven_day": {"used_percentage": seven, "resets_at": NOW + 86400},
        }
    return data


class IngestTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_first_run_uses_transcript_mtime_as_estimate(self):
        transcript = self.home / "t.jsonl"
        transcript.write_text("x", encoding="utf-8")
        os.utime(transcript, (NOW - 120, NOW - 120))
        state = sl.ingest(payload(transcript=str(transcript)), self.home, now=NOW)
        self.assertEqual(state["windows"]["five_hour"]["observed_at"], NOW - 120)
        self.assertTrue(state["windows"]["five_hour"]["estimated"])

    def test_rerun_without_new_api_response_keeps_observation_time(self):
        sl.ingest(payload(api_ms=1000), self.home, now=NOW)
        sl.ingest(payload(api_ms=2000), self.home, now=NOW + 10)
        state = sl.ingest(payload(api_ms=2000, five=99), self.home, now=NOW + 500)
        self.assertEqual(state["windows"]["five_hour"]["observed_at"], NOW + 10)
        self.assertEqual(state["windows"]["five_hour"]["used_percent"], 20)
        self.assertFalse(state["windows"]["five_hour"]["estimated"])
        self.assertEqual(state["last_run_at"], NOW + 500)

    def test_new_api_response_updates_window(self):
        sl.ingest(payload(api_ms=1000), self.home, now=NOW)
        state = sl.ingest(payload(api_ms=1500, five=35), self.home, now=NOW + 60)
        self.assertEqual(state["windows"]["five_hour"]["used_percent"], 35)
        self.assertEqual(state["windows"]["five_hour"]["observed_at"], NOW + 60)

    def test_window_dropped_after_reset_is_reported_unknown(self):
        sl.ingest(payload(api_ms=1000, five=90), self.home, now=NOW)
        p = payload(api_ms=2000)
        del p["rate_limits"]["five_hour"]  # Claude Code drops a window once resets_at passes
        sl.ingest(p, self.home, now=NOW + 3700)
        report = evaluate(sl.observation(self.home), NOW + 3700, 30, 0)
        five = next(w for w in report["windows"] if w["id"] == "five_hour")
        self.assertTrue(five["reset_passed"])
        self.assertIsNone(five["remaining_percent"])
        self.assertEqual(report["availability"], "unknown")

    def test_session_without_api_response_records_nothing(self):
        state = sl.ingest(payload(api_ms=0, rate_limits=False), self.home, now=NOW)
        self.assertEqual(state["windows"], {})
        report = evaluate(sl.observation(self.home), NOW, 30, 0)
        self.assertEqual(report["availability"], "unknown")

    def test_only_needed_fields_are_persisted(self):
        sl.ingest(payload(), self.home, now=NOW)
        raw = (self.home / sl.STATE_FILE).read_text(encoding="utf-8")
        for secret in ("D:/secret/project", "s1", "1.23", "transcript"):
            self.assertNotIn(secret, raw)
        state = json.loads(raw)
        self.assertEqual(state["local"]["model_id"], "claude-test-1")
        self.assertEqual(state["local"]["effort"], "high")

    def test_older_estimate_never_overwrites_newer_observation(self):
        sl.ingest(payload(api_ms=1000, session="a"), self.home, now=NOW)
        sl.ingest(payload(api_ms=1100, session="a", five=50), self.home, now=NOW + 100)
        transcript = self.home / "old.jsonl"
        transcript.write_text("x", encoding="utf-8")
        os.utime(transcript, (NOW - 999, NOW - 999))
        state = sl.ingest(payload(api_ms=7, session="b", five=10, transcript=str(transcript)),
                          self.home, now=NOW + 101)
        self.assertEqual(state["windows"]["five_hour"]["used_percent"], 50)

    def test_render_line_and_run_never_raises(self):
        state = sl.ingest(payload(), self.home, now=NOW)
        line = sl.render_line(state, now=NOW)
        self.assertIn("Test", line)
        self.assertIn("high", line)
        self.assertIn("ctx 42%", line)
        self.assertIn("5h 20%", line)
        self.assertTrue(sl.run("not json", self.home).startswith("FORJA statusline"))
        self.assertTrue(sl.run("", self.home))


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "settings.json"

    def tearDown(self):
        self.tmp.cleanup()

    def backups(self):
        return sorted(p.name for p in self.path.parent.glob("settings.json.forja-backup-*"))

    def test_install_and_uninstall_preserve_other_keys(self):
        original = {"model": "opus", "enabledPlugins": {"x@y": True}}
        self.path.write_text(json.dumps(original), encoding="utf-8")
        ok, _ = sl.install(self.path)
        self.assertTrue(ok)
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(data["model"], "opus")
        self.assertIn("forja.py", data["statusLine"]["command"])
        self.assertEqual(sl.installed_state(self.path), "forja")
        self.assertEqual(len(self.backups()), 1)
        ok, _ = sl.install(self.path)  # idempotent, no extra backup
        self.assertEqual(len(self.backups()), 1)
        ok, _ = sl.uninstall(self.path)
        self.assertTrue(ok)
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), original)

    def test_foreign_statusline_is_never_overwritten(self):
        foreign = {"statusLine": {"type": "command", "command": "~/.claude/mine.sh"}}
        self.path.write_text(json.dumps(foreign), encoding="utf-8")
        before = self.path.read_bytes()
        self.assertFalse(sl.install(self.path)[0])
        self.assertFalse(sl.uninstall(self.path)[0])
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.backups(), [])

    def test_install_without_settings_file(self):
        self.assertTrue(sl.install(self.path)[0])
        self.assertEqual(sl.installed_state(self.path), "forja")


if __name__ == "__main__":
    unittest.main()
