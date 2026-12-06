"""End-to-end CLI tests through the real launcher, with isolated homes and a fake App Server."""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "bin" / "forja.py"
FAKE = ROOT / "tests" / "fixtures" / "fake_appserver.py"
FAKE_CLAUDE = ROOT / "tests" / "fixtures" / "fake_claude.py"


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.forja_home = base / "forja"
        self.codex_home = base / "codex"
        self.claude_dir = base / "claude"
        self.claude_dir.mkdir()
        wrapper = self._wrapper(base / "fake_codex", FAKE)
        claude = self._wrapper(base / "fake_claude", FAKE_CLAUDE)
        # never the real Claude Code: FORJA_CLAUDE_BIN always points to the simulated one
        self.env = {**os.environ, "FORJA_HOME": str(self.forja_home), "CODEX_HOME": str(self.codex_home),
                    "CLAUDE_CONFIG_DIR": str(self.claude_dir), "FORJA_CODEX_BIN": str(wrapper),
                    "FORJA_CLAUDE_BIN": str(claude), "FAKE_MODE": "ok", "FAKE_CLAUDE_MODE": "ok"}

    @staticmethod
    def _wrapper(stem: Path, script: Path) -> Path:
        wrapper = stem.with_suffix(".cmd") if os.name == "nt" else stem
        if os.name == "nt":
            wrapper.write_text(f'@echo off\r\n"{sys.executable}" "{script}" %*\r\n', encoding="utf-8")
        else:
            wrapper.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8")
            wrapper.chmod(0o755)
        return wrapper

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args, stdin=None, mode=None, claude_mode=None):
        env = dict(self.env)
        if mode:
            env["FAKE_MODE"] = mode
        if claude_mode:
            env["FAKE_CLAUDE_MODE"] = claude_mode
        # cwd outside the repository: commands must work from any directory
        # stdin is never inherited: a child waiting on an open stdin could outlive its parent
        kwargs = {"input": stdin} if stdin is not None else {"stdin": subprocess.DEVNULL}
        return subprocess.run([sys.executable, "-X", "utf8", str(LAUNCHER), *args], **kwargs,
                              capture_output=True, text=True, encoding="utf-8", env=env,
                              cwd=self.tmp.name, timeout=60)

    def test_status_json_contract(self):
        out = self.run_cli("quota", "status", "--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        report = json.loads(out.stdout)
        self.assertEqual(report["schema"], "forja.quota/1")
        by = {p["provider"]: p for p in report["providers"]}
        self.assertEqual(by["codex"]["source"], "codex-app-server")
        self.assertEqual(by["codex"]["availability"], "available")
        self.assertEqual(len(by["codex"]["windows"]), 2)
        for key in ("provider", "source", "observed_at", "age_seconds", "freshness", "availability", "windows"):
            self.assertIn(key, by["claude"])
        self.assertEqual(by["claude"]["source"], "claude-usage")
        self.assertEqual(by["claude"]["freshness"], "fresh")
        self.assertEqual([w["id"] for w in by["claude"]["windows"]],
                         ["session", "weekly_all", "weekly_scoped:model=Opus"])

    def test_claude_without_any_source_is_unknown(self):
        out = self.run_cli("quota", "status", "--json", claude_mode="no_report")
        claude = {p["provider"]: p for p in json.loads(out.stdout)["providers"]}["claude"]
        self.assertEqual(claude["availability"], "unknown")
        self.assertEqual(claude["freshness"], "unknown")
        self.assertTrue(claude["errors"])

    def test_status_text_marks_model_specific_limits(self):
        out = self.run_cli("quota", "status")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("fuente claude-usage", out.stdout)
        self.assertIn("7d model=Opus 61 % usado", out.stdout)

    def test_offline_does_not_start_claude(self):
        out = self.run_cli("quota", "check", "claude", "--offline", "--json")
        self.assertEqual(out.returncode, 2)
        self.assertFalse((self.forja_home / "claude-usage.json").exists())

    def test_check_exit_codes(self):
        self.assertEqual(self.run_cli("quota", "check", "codex").returncode, 0)
        self.assertEqual(self.run_cli("quota", "check", "claude").returncode, 0)
        self.assertEqual(self.run_cli("quota", "check", "claude", "--offline").returncode, 0)  # cache

    def test_appserver_failure_falls_back_to_jsonl_with_error(self):
        day = self.codex_home / "sessions" / "2026" / "12" / "06"
        day.mkdir(parents=True)
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 7200))
        event = {"timestamp": ts, "type": "event_msg", "payload": {"type": "token_count", "rate_limits": {
            "limit_id": "codex", "primary": {"used_percent": 12.0, "window_minutes": 300,
                                             "resets_at": int(time.time()) + 3600}}}}
        (day / "r.jsonl").write_text(json.dumps(event) + "\n", encoding="utf-8")
        out = self.run_cli("quota", "check", "codex", "--json", mode="error")
        data = json.loads(out.stdout)
        self.assertEqual(data["report"]["source"], "codex-jsonl")
        self.assertEqual(data["report"]["freshness"], "stale")
        self.assertTrue(data["report"]["errors"])
        self.assertEqual(out.returncode, 2)

    def test_statusline_feeds_claude_check(self):
        now = int(time.time())
        p = {"session_id": "abc", "cost": {"total_api_duration_ms": 10},
             "model": {"id": "claude-x", "display_name": "X"},
             "rate_limits": {"five_hour": {"used_percentage": 30, "resets_at": now + 3600}}}
        out = self.run_cli("statusline", stdin=json.dumps(p))
        self.assertEqual(out.returncode, 0)
        self.assertIn("5h 30%", out.stdout)
        check = self.run_cli("quota", "check", "claude", "--json", "--offline")
        self.assertEqual(check.returncode, 0, check.stdout)
        self.assertEqual(json.loads(check.stdout)["report"]["windows"][0]["remaining_percent"], 70.0)

    def test_qa_reserve_flag(self):
        (self.forja_home).mkdir(parents=True, exist_ok=True)
        (self.forja_home / "config.json").write_text(json.dumps({"reserve_percent": {"codex": 85}}),
                                                     encoding="utf-8")
        self.assertEqual(self.run_cli("quota", "check", "codex").returncode, 1)
        self.assertEqual(self.run_cli("quota", "check", "codex", "--qa").returncode, 0)

    def test_invalid_config(self):
        self.forja_home.mkdir(parents=True, exist_ok=True)
        (self.forja_home / "config.json").write_text('{"unknown_key": 1}', encoding="utf-8")
        out = self.run_cli("quota", "status")
        self.assertEqual(out.returncode, 2)
        self.assertIn("clave desconocida", out.stderr)

    def test_doctor_reports_missing_statusline(self):
        out = self.run_cli("quota", "doctor", "--json")
        self.assertEqual(out.returncode, 1)
        checks = {c["check"]: c for c in json.loads(out.stdout)}
        self.assertEqual(checks["codex_app_server"]["status"], "ok")
        self.assertEqual(checks["codex_cli"]["detail"], "codex-cli 0.0.0-fake")
        self.assertEqual(checks["claude_cli"]["status"], "ok")
        self.assertIn("9.9.9", checks["claude_cli"]["detail"])
        self.assertEqual(checks["claude_usage"]["status"], "ok")
        self.assertEqual(checks["claude_statusline_config"]["status"], "warn")
        self.assertIn("forja statusline install", checks["claude_statusline_config"]["action"])

    def test_statusline_install_cycle(self):
        settings = self.claude_dir / "settings.json"
        settings.write_text('{"model": "opus"}', encoding="utf-8")
        self.assertEqual(self.run_cli("statusline", "install").returncode, 0)
        self.assertIn("forja", self.run_cli("statusline", "status").stdout)
        self.assertEqual(self.run_cli("statusline", "uninstall").returncode, 0)
        self.assertEqual(json.loads(settings.read_text(encoding="utf-8")), {"model": "opus"})


if __name__ == "__main__":
    unittest.main()
