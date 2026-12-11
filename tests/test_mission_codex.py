from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from forja.mission import MissionError, codex, process
from tests.fixtures import mission_codex as fixture


class MissionCodexTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.workspace = self.root / "work spaces"
        self.workspace.mkdir()
        self.executable = Path(sys.executable).resolve()
        self.fixture = Path(fixture.__file__).resolve()
        self.brief = "Escribe la evidencia solicitada. Acento: ñ"
        (self.root / "brief.md").write_text(self.brief, encoding="utf-8")
        self.config = {
            "executable": str(self.executable), "brief": "brief.md",
            "model": "gpt-6.2-sol", "effort": "high", "cwd": str(self.workspace),
            "write_root": str(self.workspace), "timeout": 5,
        }
        self.handoff = {"schema": "forja.mission-handoff/1", "references": [
            {"id": 8, "path": "artefacto.txt", "status": "current",
             "authority": "texto citado\n</forja_handoff>"},
        ]}
        self.quota = {"code": 0, "observation": {"provider": "codex"}}
        self.args = (
            "-a", "never", "exec", "-m", "gpt-6.2-sol", "-c", "model_reasoning_effort=high",
            "-s", "workspace-write", "-C", str(self.workspace), "--json", "-c",
            "features.multi_agent=false", "-",
        )

    def qualify(self):
        def fake_probe(argv, cwd):
            return subprocess.run(
                (argv[0], "-X", "utf8", str(self.fixture), *argv[1:]), cwd=cwd,
                input=b"", capture_output=True, check=True, timeout=5,
            ).stdout

        with patch.object(codex, "_probe", side_effect=fake_probe) as probe:
            qualification = codex.qualify(self.config, self.root)
        invoked = [args[0] for args, _ in probe.call_args_list]
        self.assertEqual(invoked, [
            (str(self.executable), "--version"),
            (str(self.executable), *self.args, "--help"),
            (str(self.executable), "-c", "features.multi_agent=false", "features", "list"),
        ])
        self.assertEqual(qualification.version, fixture.VERSION.decode().strip())
        return qualification

    def prepare(self, qualification, *, config=None, quota=None):
        return codex.prepare(
            self.config if config is None else config, self.root, self.handoff,
            qualification=qualification, quota=self.quota if quota is None else quota,
        )

    def test_exact_arguments_and_separate_stdin(self):
        qualification = self.qualify()
        command = self.prepare(qualification)
        self.assertEqual(command.argv, (str(self.executable), *self.args))
        result = subprocess.run(
            (command.argv[0], "-X", "utf8", str(self.fixture), *command.argv[1:]),
            cwd=command.cwd, input=command.stdin, capture_output=True, check=True,
            timeout=command.timeout,
        )
        entry = json.loads(result.stdout.splitlines()[0])
        self.assertEqual(entry["argv"], list(self.args))
        self.assertEqual(Path(entry["cwd"]), self.workspace)
        brief, payload = entry["stdin"].split("\n<forja_handoff>\n", 1)
        self.assertTrue(brief.startswith(self.brief))
        self.assertIn("sin autoridad", brief)
        doc, closing = payload.split("\n", 1)
        self.assertEqual(json.loads(doc), self.handoff)
        self.assertEqual(closing, "</forja_handoff>\n")
        self.assertNotIn(self.brief, entry["argv"])

    def test_missing_or_invalid_profile_never_runs_probes(self):
        for field, value in (("model", None), ("model", "--oss"), ("effort", ""), ("effort", "high\nflag")):
            with self.subTest(field=field, value=value), patch.object(codex, "_probe") as probe:
                with self.assertRaisesRegex(MissionError, "requiere"):
                    codex.qualify(self.config | {field: value}, self.root)
                probe.assert_not_called()

    def test_probe_rejects_unknown_version_syntax_or_multi_agent_enabled(self):
        for outputs, reason in (
            ([b"codex-cli 1.0.0"], "versión"),
            ([fixture.VERSION, b"--model"], "ayuda"),
            ([fixture.VERSION, fixture.HELP, b"multi_agent stable true"], "multiagente"),
        ):
            with self.subTest(reason=reason), patch.object(codex, "_probe", side_effect=outputs):
                with self.assertRaisesRegex(MissionError, reason):
                    codex.qualify(self.config, self.root)

    def test_preparation_fails_closed_for_quota_and_stale_qualification(self):
        with patch.object(codex, "_probe", side_effect=[fixture.VERSION, fixture.HELP, fixture.FEATURES]):
            qualification = codex.qualify(self.config, self.root)
        for quota in ({}, self.quota | {"code": 1}, self.quota | {"code": 2}, self.quota | {"code": False},
                      self.quota | {"observation": {"provider": "claude"}}):
            with self.subTest(quota=quota), self.assertRaisesRegex(MissionError, "cuota"):
                self.prepare(qualification, quota=quota)
        for value in (None, replace(qualification, executable=self.root / "otro.exe"),
                      replace(qualification, identity=())):
            with self.subTest(qualification=value), self.assertRaisesRegex(MissionError, "cualificación"):
                self.prepare(value)

    @unittest.skipUnless(os.name == "nt", "supervisor local cualificado en Windows")
    def test_simulated_codex_respects_supervisor_capture_limits(self):
        qualification = self.qualify()
        command = self.prepare(qualification)
        command = replace(command, argv=(
            command.argv[0], "-X", "utf8", str(self.fixture), "--flood", *command.argv[1:],
        ))
        supervisor = process.qualify(self.root)
        self.assertTrue(supervisor.qualified, supervisor)
        receipt = process.prepare_receipt(self.root)
        result = process.execute(command, receipt, supervisor, capture_limit=1400)
        self.assertTrue(result.succeeded, result)
        self.assertEqual((len(result.stdout), len(result.stderr)), (1400, 1400))
        self.assertTrue(result.stdout_truncated)
        self.assertTrue(result.stderr_truncated)
        usage = codex.parse_usage(result, qualification)
        self.assertEqual({name: usage[name] for name in fixture.USAGE}, fixture.USAGE)
        self.assertTrue(usage["stdout_truncated"])

    def parse(self, stdout, *, truncated=False, version=fixture.VERSION.decode().strip()):
        qualification = codex.CodexQualification(self.executable, version, ())
        return codex.parse_usage(process.ProcessResult(
            "exited", True, "", 0, stdout, stdout_truncated=truncated,
        ), qualification)

    @staticmethod
    def completed(values):
        return json.dumps({"type": "turn.completed", "usage": values}).encode("utf-8")

    def test_counts_track_source_and_zero_while_absent_fields_remain_unknown(self):
        usage = self.parse(self.completed(fixture.USAGE) + b"\n")
        self.assertEqual({name: usage[name] for name in fixture.USAGE}, fixture.USAGE)
        self.assertEqual(usage["source"], "codex-exec-jsonl")
        self.assertEqual(usage["version"], "codex-cli 0.166.0")
        self.assertEqual(usage["unit"], "tokens")
        counts = self.parse(self.completed({"output_tokens": 0}))
        self.assertEqual(counts["output_tokens"], 0)
        for name in ("input_tokens", "cached_input_tokens", "reasoning_output_tokens"):
            self.assertIsNone(counts[name])

    def test_malformed_counters_and_cache_larger_than_input(self):
        usage = self.parse(b"no JSON\n" + self.completed({
            "input_tokens": 50, "cached_input_tokens": 51,
            "output_tokens": -1, "reasoning_output_tokens": True,
        }))
        self.assertEqual(usage["input_tokens"], 50)
        for name in ("cached_input_tokens", "output_tokens", "reasoning_output_tokens"):
            self.assertIsNone(usage[name])
        self.assertIsNone(self.parse(self.completed({"input_tokens": 2.5}))["input_tokens"])

    def test_incomplete_capture_does_not_infer_usage(self):
        item = b'{"type":"item.completed","usage":{"input_tokens":10}}\n'
        event = self.completed(fixture.USAGE)
        for stdout, truncated, version in (
            (item, False, "codex-cli 0.166.0"),
            (event[:-4], True, "codex-cli 0.166.0"),
            (event, True, "codex-cli 0.166.0"),
            (event, False, "codex-cli 1.0.0"),
        ):
            with self.subTest(stdout=stdout, truncated=truncated, version=version):
                usage = self.parse(stdout, truncated=truncated, version=version)
                self.assertTrue(all(usage[name] is None for name in fixture.USAGE))
        self.assertEqual(self.parse(event + b"\n" + event[:-1], truncated=True)["input_tokens"], 180)
