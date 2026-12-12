import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from time import monotonic, sleep
import unittest
from unittest.mock import patch

from forja.mission import MissionError, process, shell
from forja.mission.state import Attempt
from tests.fixtures import mission_process as fixture


class ShellValidationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.workspace = self.root / "work"
        self.workspace.mkdir()
        self.config = {
            "argv": [str(Path(sys.executable).resolve()), "-V"],
            "cwd": str(self.workspace), "write_root": str(self.workspace), "timeout": 5,
        }

    def test_rejects_bad_cwd_executable_argv_and_timeout(self):
        for field, value in (
            ("cwd", str(self.root)),
            ("cwd", str(self.workspace / "missing")),
            ("cwd", str(Path(sys.executable))),
            ("write_root", str(self.workspace / "missing")),
            ("argv", ["python", "-V"]),
            ("argv", [str(self.workspace / "missing.exe")]),
            ("argv", [str(Path(sys.executable).resolve()), "null\0byte"]),
            ("argv", []),
            ("timeout", False),
            ("timeout", 0),
            ("timeout", float("inf")),
            ("timeout", float("nan")),
        ):
            with self.subTest(field=field, value=value), self.assertRaises(MissionError):
                shell.prepare(self.config | {field: value}, self.root)

    @unittest.skipUnless(os.name == "nt", "shims de Windows")
    def test_rejects_windows_shell_shims(self):
        for suffix in (".cmd", ".BAT", ".ps1"):
            path = self.workspace / ("shim" + suffix)
            path.touch()
            with self.subTest(suffix=suffix), self.assertRaisesRegex(MissionError, "shim"):
                shell.prepare(self.config | {"argv": [str(path)]}, self.root)

    def test_unqualified_supervisor_blocks_without_launch(self):
        task = shell.prepare(self.config, self.root)
        receipt = process.prepare_receipt(self.root)
        qualification = process.Qualification(process.METHOD, "prueba", False, "Job no disponible")
        with patch.object(process, "_execute_windows") as execute:
            result = process.execute(task, receipt, qualification)
        execute.assert_not_called()
        self.assertEqual(result.status, "blocked")
        self.assertEqual(result.reason, "Job no disponible")

    def test_missing_corrupt_or_denied_receipt_is_uncertain(self):
        receipt = process.prepare_receipt(self.root)
        attempt = Attempt("a", "task", 1, "run", receipt)
        with patch.object(Path, "open", side_effect=PermissionError(13, "denegado")):
            self.assertIsNone(process.prove_end(attempt))
        Path(receipt).write_bytes(b"recibo incompleto")
        self.assertIsNone(process.prove_end(attempt))
        Path(receipt).unlink()
        self.assertIsNone(process.prove_end(attempt))


@unittest.skipUnless(os.name == "nt", "cualificación de Windows")
class WindowsProcessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qualification = process.qualify(Path(tempfile.gettempdir()))
        if not cls.qualification.qualified:
            raise AssertionError(cls.qualification)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.receipt = process.prepare_receipt(self.root)
        self.attempt = Attempt("a", "task", 1, "run", self.receipt)

    def execute(self, mode, *args, timeout=5, stdin=b"", limit=process.CAPTURE_LIMIT):
        task = process.prepare_command(
            fixture.command(mode, *args), cwd=self.root, write_root=self.root, scope=self.root,
            timeout=timeout, stdin=stdin,
        )
        return process.execute(task, self.receipt, self.qualification, capture_limit=limit)

    def spawn(self, argv, **kwargs):
        child = subprocess.Popen(argv, **kwargs)
        self.addCleanup(self.close_child, child)
        return child

    @staticmethod
    def close_child(child):
        if child.poll() is None:
            child.kill()
        child.wait(timeout=5)
        if child.stdout is not None:
            child.stdout.close()

    def wait_handle(self, marker):
        import _winapi

        path = self.root / marker
        deadline = monotonic() + 5
        while monotonic() < deadline:
            try:
                pid = int(path.read_text(encoding="ascii"))
                handle = _winapi.OpenProcess(_winapi.SYNCHRONIZE, False, pid)
                self.addCleanup(_winapi.CloseHandle, handle)
                return handle
            except (FileNotFoundError, ValueError):
                sleep(0.01)
        self.fail(f"No se observó el proceso {marker}")

    def test_qualification_registers_version_and_method(self):
        self.assertEqual(self.qualification.method, process.METHOD)
        self.assertIn("Windows", self.qualification.version)
        self.assertIn("Python", self.qualification.version)
        self.assertTrue(self.qualification.qualified)

    def test_literal_argv_and_one_shot_receipt(self):
        args = ("", "espacio y ñ", '& | > < % ^ ! \" comilla', "barra\\")
        result = self.execute("echo", *args)
        self.assertTrue(result.succeeded, result)
        self.assertEqual(json.loads(result.stdout), list(args))
        self.assertIs(process.prove_end(self.attempt), True)
        self.assertEqual(self.execute("echo").status, "blocked")

    def test_capture_is_binary_bounded_per_stream_and_stdin_is_delivered(self):
        result = self.execute("capture", stdin=b"entrada\x1a", limit=47)
        self.assertTrue(result.succeeded, result)
        expected = b"A\r\n\x1a\xff" * 10
        self.assertEqual(result.stdout, expected[:47])
        self.assertEqual(result.stderr, (b"entrada\x1a" + expected)[:47])
        self.assertTrue(result.stdout_truncated)
        self.assertTrue(result.stderr_truncated)

    def test_timeout_closes_child_and_descendant(self):
        import _winapi
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(max_workers=1) as pool:
            result = pool.submit(self.execute, "tree", self.root, timeout=2)
            handles = [self.wait_handle(marker) for marker in ("child", "descendant")]
        outcome = result.result()
        self.assertEqual(outcome.status, "timed_out", outcome)
        self.assertIs(outcome.process_ended, True)
        for handle in handles:
            self.assertEqual(_winapi.WaitForSingleObject(handle, 0), _winapi.WAIT_OBJECT_0)
        self.assertIs(process.prove_end(self.attempt), True)

    def test_normal_exit_waits_briefly_for_root_signal_after_job_empties(self):
        import _winapi

        from forja.mission import process_windows

        for signal, expected in ((_winapi.WAIT_OBJECT_0, "exited"), (_winapi.WAIT_TIMEOUT, "error")):
            with (
                self.subTest(signal=signal),
                patch.object(process_windows, "_active_processes", return_value=0),
                patch.object(_winapi, "WaitForSingleObject",
                             side_effect=lambda handle, ms: signal if ms else _winapi.WAIT_TIMEOUT) as wait,
                patch.object(_winapi, "GetExitCodeProcess", return_value=0) as exit_code,
            ):
                result = process_windows._wait("job", "child", "parent", (), 5)
                self.assertEqual(result.status, expected)
                self.assertIs(result.process_ended, True)
                self.assertTrue(any(args[0] == "child" and 0 < args[1] <= 3000 for args, _ in wait.call_args_list))
                self.assertEqual(exit_code.call_count, int(expected == "exited"))

    def test_shell_timeout_is_certain_when_job_empties_before_root_signal(self):
        import _winapi

        from forja.mission import process_windows
        from forja.mission.db import init_mission
        from forja.mission.plan import add_tasks
        from forja.mission.runner import run_mission
        from forja.mission.store import MissionStore

        mission = "timeout-test"
        db = self.root / "mission.sqlite3"
        (self.root / "handoff.md").touch()
        base = "1" * 40
        init_mission(db, mission, {
            "project_root": str(self.root), "scope_root": ".", "handoff_path": "handoff.md",
            "base_sha": base,
        })
        marker = self.root / "child"
        add_tasks(db, mission, [{
            "id": "A", "block_id": "CLOSE", "base_sha": base, "executor": "shell",
            "agent": "shell", "idempotent": True, "max_attempts": 1,
            "config": {"argv": fixture.command("stay", marker), "cwd": ".",
                       "write_root": ".", "timeout": 1},
        }])
        wait = process_windows._wait
        finished = process_windows._finished

        def delay_root_signal(job, child, parent, captures, timeout):
            # El Job y su contabilidad son reales. Solo se retrasa la señal observada.
            with patch.object(process_windows, "_finished",
                              side_effect=lambda handle: handle != child and finished(handle)):
                result = wait(job, child, parent, captures, timeout)
            self.assertEqual(process_windows._active_processes(job), 0)
            return result

        def execute(command, receipt, qualification):
            self.assertTrue(qualification.qualified, qualification)
            request = fixture.request(command.cwd, receipt, command.argv)
            request["timeout"] = command.timeout
            with patch.object(process_windows, "_wait", side_effect=delay_root_signal):
                return process_windows._supervise(request, _winapi.GetCurrentProcess())

        store = MissionStore(db, mission)
        code = run_mission(store, execute=execute)
        self.assertTrue(marker.exists())
        with store.read() as conn:
            state = conn.execute("SELECT state, block_reason FROM task").fetchone()
            attempt = conn.execute("SELECT state, reason, process_receipt FROM attempt").fetchone()
        self.assertEqual(tuple(state), ("failed", None))
        self.assertEqual(tuple(attempt)[:2], ("failed", "Timeout y árbol cerrado"))
        self.assertEqual(process._read_receipt(attempt["process_receipt"]), process._ENDED)
        self.assertEqual(code, 1)

    def test_runner_dies_after_create_and_tree_is_confirmed_closed(self):
        import _winapi

        from forja.mission.db import init_mission
        from forja.mission.plan import add_tasks
        from forja.mission.store import MissionStore

        mission = "c3-test"
        db = self.root / "mission.sqlite3"
        handoff = self.root / "handoff.md"
        handoff.touch()
        base = "1" * 40
        init_mission(db, mission, {
            "project_root": str(self.root), "scope_root": ".", "handoff_path": handoff.name,
            "base_sha": base,
        })
        add_tasks(db, mission, [{
            "id": "A", "block_id": "C3", "base_sha": base, "executor": "shell", "agent": "shell",
            "idempotent": True, "max_attempts": 2, "config": {
                "argv": fixture.command("tree", self.root), "cwd": ".", "write_root": ".", "timeout": 15,
            },
        }])
        runner = self.spawn(
            [sys.executable, "-m", "tests.fixtures.mission_process", "runner",
             str(self.root), self.receipt, str(db), mission],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        handles = [self.wait_handle(marker) for marker in ("child", "descendant")]
        runner.kill()
        runner.wait(timeout=5)
        store = MissionStore(db, mission)
        with store.runner() as cycle:
            self.assertEqual(cycle.recover(process.prove_end), {"A": "pending"})
        for handle in handles:
            self.assertEqual(_winapi.WaitForSingleObject(handle, 0), _winapi.WAIT_OBJECT_0)
        with store.read() as conn:
            self.assertEqual(conn.execute("SELECT state FROM attempt").fetchone()[0], "interrupted")

    def test_runner_dies_before_create_and_suspended_child_executes_no_code(self):
        import _winapi

        from forja.mission import process_windows

        runner = self.spawn(fixture.command("stay", self.root / "runner"))
        with_handle = _winapi.OpenProcess(_winapi.SYNCHRONIZE, False, runner.pid)
        try:
            inherited = process_windows._duplicate(with_handle)
        finally:
            _winapi.CloseHandle(with_handle)
        try:
            startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [inherited]})
            worker = self.spawn(
                [sys.executable, "-m", "tests.fixtures.mission_process", "guardian-before-create",
                 str(self.root), self.receipt, str(inherited)],
                startupinfo=startup, close_fds=True, stdout=subprocess.PIPE,
            )
        finally:
            _winapi.CloseHandle(inherited)
        fixture.wait_for(self.root / "before-create")
        runner.kill()
        runner.wait(timeout=5)
        (self.root / "continue").touch()
        output, _ = worker.communicate(timeout=6)
        self.assertEqual(json.loads(output), ["interrupted", True])
        self.assertIs(process.prove_end(self.attempt), True)
        self.assertFalse((self.root / "unexpected").exists())

    def test_job_handle_is_not_inherited_by_grandchild(self):
        import _winapi

        from forja.mission import process_windows

        launch = process_windows._launch

        def append_job_value(argv, cwd, job, handles):
            self.assertFalse(os.get_handle_inheritable(job))
            return launch([*argv, str(job)], cwd, job, handles)

        with patch.object(process_windows, "_launch", side_effect=append_job_value):
            result = process_windows._supervise(
                fixture.request(self.root, self.receipt, fixture.command("forward-handle")),
                _winapi.GetCurrentProcess(),
            )
        self.assertTrue(result.succeeded, result)
        self.assertEqual(result.stdout.strip(), b"handle-inaccesible")

    def test_denied_job_query_keeps_receipt_uncertain(self):
        import _winapi
        import ctypes as ct

        from forja.mission import process_windows

        def deny_query(*_):
            ct.set_last_error(5)  # ERROR_ACCESS_DENIED
            return False

        with patch.object(process_windows, "_query_job", side_effect=deny_query):
            result = process_windows._supervise(
                fixture.request(self.root, self.receipt, fixture.command("stay", self.root / "child")),
                _winapi.GetCurrentProcess(),
            )
        self.assertIsNone(result.process_ended)
        self.assertIn("WinError 5", result.reason)
        self.assertEqual(process._read_receipt(self.receipt), process._ARMED)
        with patch.object(process, "monotonic", side_effect=[0, 4]):
            self.assertIsNone(process.prove_end(self.attempt))

    def test_nested_job_failure_is_before_execution(self):
        import ctypes as ct
        import _winapi

        from forja.mission import process_windows

        create_job = process_windows._job

        def restrict_parent_job(cleanup):
            job = create_job(cleanup)
            limits = process_windows._ExtendedLimits()
            limits.basic.flags = process_windows._KILL_ON_JOB_CLOSE | 8  # LIMIT_ACTIVE_PROCESS
            limits.basic.active_limit = 1
            process_windows._check(process_windows._set_job(
                job, process_windows._EXTENDED_LIMITS, ct.byref(limits), ct.sizeof(limits),
            ))
            return job

        request = fixture.request(
            Path.cwd(), self.receipt,
            [sys.executable, "-m", "tests.fixtures.mission_process", "nested", str(self.root)],
        )
        request["timeout"] = 8
        with patch.object(process_windows, "_job", side_effect=restrict_parent_job):
            outer = process_windows._supervise(request, _winapi.GetCurrentProcess())
        self.assertTrue(outer.succeeded, outer)
        status, ended, reason = json.loads(outer.stdout)
        self.assertEqual(status, "launch_failed", reason)
        self.assertIs(ended, True)
        self.assertIn("WinError", reason)
        self.assertFalse((self.root / "unexpected").exists())
