import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SOURCE = Path(__file__).resolve().parents[1] / "openspec" / "changes" / "estabilizacion-v050" / "validation"
SPEC = importlib.util.spec_from_file_location("a1_trace", SOURCE / "a1_trace.py")
trace = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(trace)
RUN_SPEC = importlib.util.spec_from_file_location("a1_run", SOURCE / "a1_run.py")
kit = importlib.util.module_from_spec(RUN_SPEC)
with patch.dict(sys.modules, {"a1_trace": trace}), patch.object(sys, "dont_write_bytecode"):
    RUN_SPEC.loader.exec_module(kit)


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.root = Path.cwd().resolve()
        self.stream = io.StringIO()
        self.audit = trace.Audit(self.stream, self.root)

    def records(self):
        return [json.loads(row) for row in self.stream.getvalue().splitlines()]

    def test_file_database_import_and_child_attempts(self):
        database = self.root / "plan con espacios.sqlite"
        self.audit("sqlite3.connect", (database.as_uri() + "?mode=ro",))
        self.audit("import", ("sample", None, [], [], []))
        self.audit("open", (str(self.root / "missing"), "r", os.O_RDONLY))
        self.audit("subprocess.Popen", (sys.executable, [sys.executable, "--password=fixture"], str(self.root), None))
        with self.assertRaises(PermissionError):
            self.audit("_winapi.CreateProcess",
                       (None, '"D:\\dev\\dw-forge-legacy\\runner.exe" --private=fixture', str(self.root)))
        database_event, imported, opened, child, native = self.records()
        self.assertEqual(database_event["targets"][0]["value"], str(database))
        self.assertEqual(imported["targets"], [{"kind": "module", "value": "sample", "markers": []}])
        self.assertTrue(opened["targets"][0]["value"].endswith("missing"))
        self.assertTrue(all(row["pid"] == os.getpid() and row["phase"] == "mission" for row in self.records()))
        self.assertEqual(child["argument_markers"], [])
        self.assertEqual(native["argument_markers"], ["DW Forge", "forge"])
        self.assertNotIn("fixture", self.stream.getvalue())

    def test_legacy_and_reserved_paths_are_recorded_before_denial(self):
        for path, rule in (
            (self.root / "one" / ".." / "CENTRAL-agentes-lab" / ".runtime" / "mission.sqlite", "legacy_target"),
            (self.root / ".credentials-secret", "reserved_target"),
        ):
            with self.assertRaises(PermissionError):
                self.audit("open", (str(path), "r", os.O_RDONLY))
            self.assertEqual(self.records()[-1]["denied"], rule)
        self.assertEqual(self.records()[0]["targets"][0]["markers"], ["central-agentes-lab", ".runtime"])
        self.assertNotIn(".credentials-secret", self.stream.getvalue())

    def test_other_project_writes_are_denied_and_controls_remain_attributed(self):
        with self.assertRaises(PermissionError):
            self.audit("os.rename", (str(self.root / "one"), str(self.root.parent / "other"), -1, -1))
        self.assertEqual(self.records()[-1]["denied"], "external_write")
        with trace.control():
            path = str(self.root.parent / "dw-forge-legacy")
            self.audit("os.scandir", (path,))
        self.assertEqual(self.records()[-1]["phase"], "control")
        self.assertIsNone(self.records()[-1]["denied"])
        with self.assertRaises(PermissionError):
            self.audit("os.scandir", (path,))
        self.assertEqual(self.records()[-1]["phase"], "mission")

    def test_environment_reports_known_names_and_never_values(self):
        env = {"DW_QUEUE": "private", "PATH": r"C:\bin;D:\dev\central-agentes-lab",
               "API_TOKEN": "DW Forge fixture", "PYTHONPATH": r"D:\dev\.runtime"}
        self.assertEqual(trace.env_indicators(env), [
            {"key": "DW_QUEUE", "markers": []},
            {"key": "PATH", "markers": ["central-agentes-lab"]},
            {"key": "PYTHONPATH", "markers": [".runtime"]},
        ])
        self.audit("os.putenv", (b"PROBE_PATH", b"D:/dev/.runtime/fixture"))
        self.assertEqual(self.records()[0]["targets"][0]["markers"], [".runtime"])
        self.assertNotIn("fixture", self.stream.getvalue())

    def test_marker_boundaries(self):
        self.assertEqual(trace.markers("Forja / forged / forgeable / example.runtime"), [])
        self.assertEqual(trace.markers("forge.exe DW_FORGE central_agentes_lab /.runtime"),
                         ["central-agentes-lab", "DW Forge", "forge", ".runtime"])

    def test_hook_observes_failed_and_successful_open_in_a_python_child(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / "sitecustomize.py").write_text(
                "from a1_trace import install\ninstall()\n", encoding="ascii",
            )
            (root / "fixture.txt").write_text("fixture", encoding="ascii")
            code = (
                "from pathlib import Path\n"
                "assert Path('fixture.txt').read_text() == 'fixture'\n"
                "try:\n    Path('missing.txt').read_text()\n"
                "except FileNotFoundError:\n    pass\n"
            )
            env = os.environ.copy()
            env.update(PYTHONPATH=os.pathsep.join(map(str, (root, SOURCE))), A1_TRACE_DIR=str(root),
                       A1_WRITE_ROOT=str(root.resolve()))
            subprocess.run([sys.executable, "-B", "-s", "-c", code], env=env, cwd=root,
                           check=True, capture_output=True, timeout=15)
            path, = root.glob("*.jsonl")
            records = [json.loads(line) for line in path.read_text(encoding="ascii").splitlines()]
            self.assertEqual(records[0]["event"], "a1.ready")
            names = {Path(item["value"]).name for row in records if row["event"] == "open"
                     for item in row["targets"]}
            self.assertTrue({"missing.txt", "fixture.txt"} <= names)


class CoverageTest(unittest.TestCase):
    def run_evidence(self, mode, isolated):
        root = Path.cwd()
        python = root / "python.exe"
        windows = root / "Windows"
        processes = [
            {"pid": 42, "image": str(python), "images": [], "exit_code": 0, "expected_token": isolated},
            {"pid": 43, "image": str(windows / "System32" / "conhost.exe"),
             "images": [], "exit_code": 0, "expected_token": False},
        ]
        audit = [
            {"pid": 42, "phase": "mission", "event": "a1.ready", "executable": str(python)},
            *[{"pid": 42, "phase": "mission", "event": event}
              for event in ("open", "sqlite3.connect", "import", "subprocess.Popen")],
        ]
        run = {
            "mode": mode, "native": {"processes": processes, "root_pid": 42,
                                     "job": {"total": 2, "active": 0},
                                     "timed_out": False, "rip_events": 0},
            "audit": audit, "errors": [], "environment": {"markers": []},
            "result": {"completed": True, "private_directories": True, "outputs": {"result": "sha"},
                       "probes": [{"outcome": "denied" if isolated else "accessible"}]},
        }
        kit.evaluate_trace(run, python, [], windows)
        return run, python, windows

    def test_job_and_debug_events_must_agree_and_every_python_has_a_hook(self):
        run, python, windows = self.run_evidence("clean", False)
        self.assertTrue(run["coverage"]["complete"])
        self.assertEqual(run["coverage"]["system_console_processes"], 1)
        run["native"]["job"]["total"] = 3
        kit.evaluate_trace(run, python, [], windows)
        self.assertFalse(run["coverage"]["complete"])
        run["native"]["job"]["total"] = 2
        del run["audit"][0]
        kit.evaluate_trace(run, python, [], windows)
        self.assertFalse(run["coverage"]["complete"])
        self.assertEqual(run["coverage"]["pids_without_hook"], [42])

    def test_verdict_requires_isolation_and_distinguishes_indications_from_use(self):
        clean, _, _ = self.run_evidence("clean", False)
        isolated, _, _ = self.run_evidence("appcontainer", True)
        report = {"runs": [clean, isolated], "errors": [],
                  "inventory": {"tasks": {"ok": True}, "services": {"ok": True}}}
        self.assertEqual(kit.verdict(report), 0)
        isolated["result"]["probes"][0]["outcome"] = "accessible"
        self.assertEqual(kit.verdict(report), 2)
        isolated["result"]["probes"][0]["outcome"] = "denied"
        isolated["audit_matches"].append({"phase": "mission", "denied": "legacy_target"})
        self.assertEqual(kit.verdict(report), 2)
        isolated["native_matches"].append({"legacy": True})
        self.assertEqual(kit.verdict(report), 1)
