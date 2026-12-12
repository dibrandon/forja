"""Prueba del kit A2 con CLI y SQLite reales y supervisor sustituido."""

from contextlib import redirect_stderr, redirect_stdout
import importlib.util
from io import StringIO
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from forja.cli import main as mission_cli
from forja.mission import process


SOURCE = (Path(__file__).resolve().parents[1] / "openspec" / "changes" / "archive" / "2026-12-12-estabilizacion-v050"
          / "validation" / "a2_run.py")
SPEC = importlib.util.spec_from_file_location("a2_run", SOURCE)
kit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(kit)


class A2KitTest(unittest.TestCase):
    def run_kit(self, *, extra_launch=False, setup_error=None, out_under_git=False, windows_newlines=False):
        qualification = process.Qualification(process.METHOD, "sintético", True, "fixture")
        launches = []

        def execute(command, receipt, qualified):
            launches.append(command.argv)
            child = subprocess.run(command.argv, cwd=command.cwd, capture_output=True, timeout=10)
            return process.ProcessResult("exited", True, "fixture", child.returncode, child.stdout, child.stderr)

        def invoke(argv, **kwargs):
            launcher = argv.index(str(kit.FORJA))
            output, error = StringIO(), StringIO()
            with redirect_stdout(output), redirect_stderr(error):
                code = mission_cli(argv[launcher + 1:])
            stdout = output.getvalue()
            if extra_launch and "### X · blocked" in stdout:
                stdout += "- #99 · control · task_running · tarea Y · intento simulado\n"
            if windows_newlines:
                stdout = stdout.replace("\n", "\r\n")
            return subprocess.CompletedProcess(argv, code, stdout.encode(), error.getvalue().encode())

        with tempfile.TemporaryDirectory(prefix="forja-a2-test-") as temporary:
            out = Path(temporary)
            if out_under_git:
                (out / ".git").mkdir()
                out /= "evidence"
            with (patch.object(kit, "prepare_git", return_value="a" * 40, side_effect=setup_error),
                  patch.object(kit, "subprocess", SimpleNamespace(run=invoke, DEVNULL=subprocess.DEVNULL,
                                                               TimeoutExpired=subprocess.TimeoutExpired)),
                  patch.object(process, "qualify", return_value=qualification),
                  patch.object(process, "execute", side_effect=execute), redirect_stdout(StringIO())):
                code = kit.main(["--out", str(out)])
            return (code, json.loads((out / "A2-EVIDENCIA.json").read_bytes()),
                    (out / "A2-EVIDENCIA.md").read_text(encoding="utf-8"), launches)

    def test_records_all_points_and_shell_outputs_after_real_cli_resolves(self):
        code, result, markdown, launches = self.run_kit()
        self.assertEqual(code, 0, (result.get("error"), result["points"]))
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual([point["verdict"] for point in result["points"]], ["PASS"] * 7)
        self.assertEqual(len(launches), 3)
        steps = {step["name"]: step for step in result["commands"]}
        self.assertEqual(steps["Ciclo con referencia alterada"]["exit"], 2)
        self.assertIn("P.txt (digest_distinto)", steps["Resolve con referencia alterada"]["stderr"])
        self.assertEqual(steps["Resolve tras restaurar"]["exit"], 0)
        self.assertEqual(steps["Ciclo de continuación"]["exit"], 0)
        for point in result["points"]:
            self.assertTrue(point["observed"])
            self.assertTrue(point["steps"])
            self.assertTrue(all(step in steps for step in point["steps"]))
            self.assertIn(f"{point['id']}. {point['title']} · PASS", markdown)

    def test_fails_when_report_shows_a_dependent_launch(self):
        code, result, markdown, _ = self.run_kit(extra_launch=True)
        self.assertEqual(code, 1)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual([point["verdict"] for point in result["points"]],
                         ["PASS", "PASS", "PASS", "FAIL", "PASS", "PASS", "PASS"])
        self.assertIn("4. Mantiene Y sin ejecutar · FAIL", markdown)

    def test_evidence_under_git_does_not_put_private_sqlite_under_git(self):
        code, result, _, launches = self.run_kit(out_under_git=True)
        self.assertEqual(code, 0, result.get("error"))
        self.assertEqual([point["verdict"] for point in result["points"]], ["PASS"] * 7)
        self.assertEqual(len(launches), 3)

    def test_windows_newlines_preserve_all_seven_checks(self):
        code, result, _, _ = self.run_kit(windows_newlines=True)
        self.assertEqual(code, 0, result["points"][4])
        self.assertEqual([point["verdict"] for point in result["points"]], ["PASS"] * 7)

    def test_writes_both_reports_if_setup_fails(self):
        code, result, markdown, launches = self.run_kit(setup_error=OSError("fallo sintético de Git"))
        self.assertEqual(code, 1)
        self.assertEqual([point["verdict"] for point in result["points"]], ["FAIL"] * 7)
        self.assertIn("fallo sintético de Git", result["error"])
        self.assertIn("fallo sintético de Git", markdown)
        self.assertEqual(launches, [])
