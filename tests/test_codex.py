import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from forja.quota import codex_appserver, codex_jsonl

FAKE = str(Path(__file__).parent / "fixtures" / "fake_appserver.py")
CMD = [sys.executable, FAKE]


class AppServerClientTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = os.path.join(self.tmp.name, "methods.log")
        self.env = mock.patch.dict(os.environ, {"FAKE_LOG": self.log})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def methods(self):
        with open(self.log, encoding="utf-8") as fh:
            return [line.strip() for line in fh if line.strip()]

    def test_reads_rate_limits_and_only_sends_allowed_methods(self):
        os.environ["FAKE_MODE"] = "ok"
        result = codex_appserver.read_rate_limits(CMD, timeout=15)
        self.assertIn("rateLimitsByLimitId", result)
        self.assertEqual(self.methods(), ["initialize", "initialized", "account/rateLimits/read"])
        self.assertTrue(set(self.methods()) <= codex_appserver.ALLOWED_METHODS)

    def test_server_error_is_reported(self):
        os.environ["FAKE_MODE"] = "error"
        with self.assertRaisesRegex(codex_appserver.AppServerError, "not logged in"):
            codex_appserver.read_rate_limits(CMD, timeout=15)

    def test_silent_server_times_out_and_is_terminated(self):
        os.environ["FAKE_MODE"] = "silent"
        started = time.monotonic()
        with self.assertRaisesRegex(codex_appserver.AppServerError, "tiempo límite"):
            codex_appserver.read_rate_limits(CMD, timeout=2)
        self.assertLess(time.monotonic() - started, 12)

    def test_server_exit_is_reported(self):
        os.environ["FAKE_MODE"] = "exit"
        with self.assertRaisesRegex(codex_appserver.AppServerError, "terminó sin responder|comunicación"):
            codex_appserver.read_rate_limits(CMD, timeout=10)

    def test_forbidden_method_is_refused_before_sending(self):
        session = codex_appserver._Session(CMD)
        try:
            with self.assertRaisesRegex(codex_appserver.AppServerError, "no permitido"):
                session.send({"id": 9, "method": "thread/start", "params": {}})
        finally:
            session.close()

    def test_version_timeout_kills_grandchild_through_shim(self):
        # npm installs codex as a .CMD shim: the real process is a grandchild that must not survive
        shim = Path(self.tmp.name) / ("codex_shim.cmd" if os.name == "nt" else "codex_shim")
        if os.name == "nt":
            shim.write_text(f'@echo off\r\n"{sys.executable}" "{FAKE}" %*\r\n', encoding="utf-8")
        else:
            shim.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE}" "$@"\n', encoding="utf-8")
            shim.chmod(0o755)
        with mock.patch.dict(os.environ, {"FORJA_CODEX_BIN": str(shim), "FAKE_MODE": "hang"}):
            started = time.monotonic()
            with self.assertRaisesRegex(codex_appserver.AppServerError, "no respondió"):
                codex_appserver.codex_version(timeout=2)
            self.assertLess(time.monotonic() - started, 15)
        with mock.patch.dict(os.environ, {"FORJA_CODEX_BIN": str(shim), "FAKE_MODE": "ok"}):
            self.assertEqual(codex_appserver.codex_version(timeout=15), "codex-cli 0.0.0-fake")

    def test_missing_binary(self):
        with mock.patch.dict(os.environ, {"FORJA_CODEX_BIN": ""}), \
                mock.patch("shutil.which", return_value=None):
            with self.assertRaises(codex_appserver.AppServerError):
                codex_appserver.default_command()


class AppServerNormalizationTest(unittest.TestCase):
    def test_multi_bucket_and_variable_windows(self):
        result = {"ordinaryUsageAllowed": True, "rateLimits": {}, "rateLimitsByLimitId": {
            "codex": {"planType": "plus", "primary": {"usedPercent": 10, "windowDurationMins": 300, "resetsAt": 5},
                      "secondary": None},
            "premium": {"primary": {"usedPercent": 70, "windowDurationMins": 1440, "resetsAt": 6},
                        "tertiary": {"usedPercent": 1, "windowDurationMins": 60, "resetsAt": 7},
                        "individualLimit": {"remainingPercent": 50}},
        }}
        obs = codex_appserver.observation_from_result(result, 100)
        self.assertEqual([w.id for w in obs.windows], ["codex:primary", "premium:primary", "premium:tertiary"])
        self.assertEqual(obs.plan, "plus")
        self.assertIs(obs.blocked, False)
        self.assertTrue(all(w.observed_at == 100 for w in obs.windows))

    def test_single_bucket_fallback(self):
        result = {"rateLimits": {"limitId": "codex", "primary": {"usedPercent": 3}}}
        obs = codex_appserver.observation_from_result(result, 1)
        self.assertEqual([w.id for w in obs.windows], ["codex:primary"])
        self.assertIsNone(obs.blocked)
        self.assertIn("ordinaryUsageAllowed no disponible", obs.notes)

    def test_usage_not_allowed_blocks(self):
        result = {"ordinaryUsageAllowed": False, "rateLimits": {"limitId": "codex"}}
        self.assertTrue(codex_appserver.observation_from_result(result, 1).blocked)

    def test_rate_limit_reached_blocks(self):
        result = {"ordinaryUsageAllowed": True, "rateLimits": {
            "limitId": "codex", "rateLimitReachedType": "rate_limit_reached",
            "primary": {"usedPercent": 100}}}
        self.assertTrue(codex_appserver.observation_from_result(result, 1).blocked)


def _event(ts, limit_id="codex", primary=10.0, extra=None):
    limits = {"limit_id": limit_id, "primary": {"used_percent": primary, "window_minutes": 300, "resets_at": 99},
              "secondary": {"used_percent": 50.0, "window_minutes": 10080, "resets_at": 999},
              "plan_type": "plus", "rate_limit_reached_type": None}
    if extra:
        limits.update(extra)
    return json.dumps({"timestamp": ts, "type": "event_msg",
                       "payload": {"type": "token_count", "info": None, "rate_limits": limits}})


class JsonlTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        day = self.root / "sessions" / "2026" / "12" / "06"
        day.mkdir(parents=True)
        older = day / "rollout-a.jsonl"
        older.write_text("\n".join([
            _event("2026-12-06T10:00:00Z", primary=5.0),
            _event("2026-12-06T10:05:00Z", limit_id="premium", primary=70.0),
        ]) + "\n", encoding="utf-8")
        newer = day / "rollout-b.jsonl"
        newer.write_text("\n".join([
            '{"timestamp": "2026-12-06T11:00:00Z", "type": "turn_context", "payload": {"model": "m-1", "effort": "high"}}',
            "{broken json with \"rate_limits\"",
            _event("2026-12-06T11:00:00Z", primary=30.0),
            '{"timestamp": "2026-12-06T11:01:00Z", "type": "event_msg", "payload": {"type": "token_count", "rate_limits": null}}',
        ]) + "\n", encoding="utf-8")
        os.utime(older, (1, 1))

    def tearDown(self):
        self.tmp.cleanup()

    def test_newest_record_per_limit_id(self):
        files = codex_jsonl.session_files(self.root, 10)
        self.assertEqual([f.name for f in files], ["rollout-b.jsonl", "rollout-a.jsonl"])
        obs = codex_jsonl.observation_from_files(files)
        by_id = {w.id: w.used_percent for w in obs.windows}
        self.assertEqual(by_id["codex:primary"], 30.0)
        self.assertEqual(by_id["premium:primary"], 70.0)
        self.assertEqual(len(obs.windows), 4)
        self.assertEqual(obs.source, "codex-jsonl")
        self.assertEqual(obs.observed_at, 1796554800)  # 2026-12-06T11:00:00Z, original timestamp

    def test_turn_context(self):
        files = codex_jsonl.session_files(self.root, 10)
        self.assertEqual(codex_jsonl.last_turn_context(files)["model"], "m-1")

    def test_no_sessions(self):
        obs = codex_jsonl.observation_from_files(codex_jsonl.session_files(self.root / "nope", 10))
        self.assertIsNone(obs.observed_at)
        self.assertEqual(obs.windows, [])

    def test_reached_type_blocks(self):
        f = self.root / "sessions" / "x.jsonl"
        f.write_text(_event("2026-12-06T12:00:00Z", extra={"rate_limit_reached_type": "rate_limit_reached"}) + "\n",
                     encoding="utf-8")
        self.assertTrue(codex_jsonl.observation_from_files([f]).blocked)


if __name__ == "__main__":
    unittest.main()
