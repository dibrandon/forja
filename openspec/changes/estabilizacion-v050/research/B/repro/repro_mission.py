"""Reproduce B-AUD con bases y archivos desechables dentro de research/B.

OK significa que se observó el defecto, salvo en los controles indicados.
Los ejecutores son dobles locales. No se inicia Codex ni se consulta la cuota.
"""

from contextlib import closing, redirect_stdout
from io import StringIO
import sqlite3
import sys
import tempfile
from pathlib import Path
from threading import Event, Thread
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[6]))
tempfile.tempdir = str(HERE.parents[1])

from forja.cli import main
from forja.mission import cli, db, process, quota, report, runner
from forja.mission.db import init_mission
from forja.mission.evidence import collect_outputs
from forja.mission.handoff import build_handoff
from forja.mission.plan import add_tasks
from forja.mission.store import MissionStore
from tests.test_mission_db import MissionFixture
from tests.test_mission_runner import RunnerFixture


SUCCESS = process.ProcessResult("exited", True, "éxito sintético", 0)


class LocalDatabase:
    def setUp(self):
        # La base sintética queda dentro del único perímetro de escritura.
        # Se sustituye el guard de Git para esta base desechable y sus respaldos.
        location = patch.object(db, "_outside_git", side_effect=self.check_fixture_path)
        location.start()
        self.addCleanup(location.stop)
        super().setUp()

    def check_fixture_path(self, path):
        if not path.is_relative_to(self.root):
            raise AssertionError(f"Ruta ajena al fixture: {path}")


class RunnerFindings(LocalDatabase, RunnerFixture):
    def create_producer(self):
        source = self.reference("informe", "a/origen.txt")
        self.add(self.task("M", agent="claude", outputs=[(source.kind, source.path)]),
                 self.task("A", root="b", depends_on=["M"], outputs=[("validación", "b/resultado.txt")]))
        self.store.complete_manual("M", evidence=[source])
        return self.project / source.path

    def test_fix_01_report_reader_loses_a_successful_finish(self):
        evidence = self.reference("informe", "a/origen.txt")
        self.add(self.task("M", agent="claude", outputs=[(evidence.kind, evidence.path)]),
                 self.task("A", idempotent=True, max_attempts=2))
        self.store.complete_manual("M", evidence=[evidence])
        report_requested, reading_file, release_report = Event(), Event(), Event()
        reports = []
        executions = []
        evidence_line = report._evidence_line

        def verify_slowly(*args, **kwargs):
            reading_file.set()
            self.assertTrue(release_report.wait(db.SQLITE_TIMEOUT + 5))
            return evidence_line(*args, **kwargs)

        def read_report():
            if report_requested.wait(5):
                reports.append(report.mission_report(self.store))

        def execute(command, receipt, qualification):
            executions.append(receipt)
            # Simula el recibo final de un supervisor que devolvió éxito.
            Path(receipt).write_bytes(process._ENDED)
            if len(executions) == 1:
                report_requested.set()
                self.assertTrue(reading_file.wait(5))
            return SUCCESS

        reader = Thread(target=read_report)
        with patch.object(report, "_evidence_line", side_effect=verify_slowly):
            reader.start()
            try:
                with self.assertRaisesRegex(sqlite3.OperationalError, "database is locked"):
                    self.run_cycle(execute)
            finally:
                release_report.set()
                reader.join(6)

        self.assertFalse(reader.is_alive())
        self.assertEqual(len(reports), 1)
        self.assertEqual(self.rows("SELECT state FROM task WHERE id = 'A'"), [("running",)])
        self.assertEqual(self.run_cycle(execute), 0)
        self.assertEqual(self.rows("SELECT state FROM attempt WHERE task_id = 'A' ORDER BY number"),
                         [("interrupted",), ("completed",)])
        self.assertEqual(len(executions), 2)
        self.assertEqual(self.rows("PRAGMA integrity_check"), [("ok",)])
        self.assertEqual(self.rows("PRAGMA foreign_key_check"), [])

    def test_fix_02a_reference_changes_between_admission_check_and_start(self):
        source = self.create_producer()
        prepare_receipt = process.prepare_receipt
        observed = []

        def prepare_then_edit(directory):
            receipt = prepare_receipt(directory)
            source.write_bytes(b"edicion local despues de verificar")
            return receipt

        def execute(command, receipt, qualification):
            observed.append(source.read_bytes())
            (command.cwd / "resultado.txt").write_bytes(b"resultado sintetico")
            return SUCCESS

        with patch.object(process, "prepare_receipt", side_effect=prepare_then_edit):
            self.assertEqual(self.run_cycle(execute), 2)
        self.assertEqual(observed, [b"edicion local despues de verificar"])
        self.assertEqual(self.states()[-1], ("A", "blocked", "evidence"))
        self.assertEqual(self.rows("SELECT COUNT(*) FROM attempt WHERE task_id = 'A'"), [(1,)])

    def test_fix_02b_reference_changes_during_output_collection(self):
        source = self.create_producer()

        def execute(command, receipt, qualification):
            (command.cwd / "resultado.txt").write_bytes(b"resultado sintetico")
            return SUCCESS

        def collect_then_edit(*args, **kwargs):
            outputs = collect_outputs(*args, **kwargs)
            source.write_bytes(b"edicion local antes de cerrar")
            return outputs

        with patch.object(runner, "collect_outputs", side_effect=collect_then_edit):
            self.assertEqual(self.run_cycle(execute), 0)
        self.assertEqual(self.states()[-1], ("A", "completed", None))
        with self.store.read() as conn:
            handoff = build_handoff(conn, "A")
        self.assertEqual(handoff["references"][0]["issue"], "digest_distinto")

    def test_fix_03_non_idempotent_timeout_has_no_reconciliation_path(self):
        self.add(self.task("A"), self.task("B", depends_on=["A"]))

        def execute(command, receipt, qualification):
            (command.cwd / "parcial.txt").write_bytes(b"primer paso de dos")
            return process.ProcessResult("timed_out", True, "Timeout y árbol cerrado", 1)

        self.assertEqual(self.run_cycle(execute), 1)
        self.assertEqual((self.project / "a" / "parcial.txt").read_bytes(), b"primer paso de dos")
        self.assertEqual(self.states(), [("A", "failed", None), ("B", "pending", None)])
        with self.assertRaisesRegex(ValueError, "no está bloqueada"):
            self.store.resolve("A", "comprobar el efecto", verify=lambda blocked: True)
        self.assertEqual(self.rows("SELECT task_id FROM attempt"), [("A",)])


class PlanFindings(LocalDatabase, MissionFixture):
    def test_fix_05_invalid_quota_policy_survives_init_and_cannot_be_replaced(self):
        self.manifest["quota_policy"] = {"codex": {"weekly": "30"}}
        self.init()
        with patch.object(quota.service, "build_report") as report_quota:
            denied = quota.admit("codex", self.manifest["quota_policy"])
            report_quota.assert_not_called()
        self.assertEqual(denied["code"], 2)
        self.assertIn("mínimo semanal", denied["reason"])
        fixed = {**self.manifest, "quota_policy": {"codex": {"weekly": 30}}}
        with self.assertRaisesRegex(ValueError, "no coincide"):
            init_mission(self.db, "mision-1", fixed)

    def test_fix_06_plan_accepts_id_reserved_by_cli_grant(self):
        self.init()
        task = {
            "block_id": "B", "base_sha": self.manifest["base_sha"],
            "executor": "codex", "agent": "codex", "config": {
                "cwd": ".", "write_root": ".", "timeout": 1, "executable": sys.executable,
                "brief": "handoff.md", "model": "sintetico", "effort": "high",
            },
        }
        add_tasks(self.db, "mision-1", [{**task, "id": task_id} for task_id in ("all", "otra")])
        with MissionStore(self.db, "mision-1").read() as conn:
            self.assertEqual([row[0] for row in conn.execute("SELECT id FROM task ORDER BY seq")],
                             ["all", "otra"])
        # Se comprueba el despacho, sin entrar al runner ni lanzar tareas.
        with patch.object(cli, "run_mission", return_value=3) as run, redirect_stdout(StringIO()):
            code = main(["mission", "--db", str(self.db), "run", "mision-1", "--allow-codex", "all"])
        self.assertEqual(code, 3)
        self.assertEqual(run.call_args.kwargs, {"allow_codex": "all"})

    def test_control_migration_preserves_data_and_backup(self):
        self.init()
        store = MissionStore(self.db, "mision-1")
        store.set_paused(True, "pausa previa a migrar")

        def migration(conn):
            conn.execute("CREATE TABLE ejemplo (valor INTEGER)")
            conn.execute("INSERT INTO ejemplo VALUES (7)")

        with patch.object(db, "MIGRATIONS", (*db.MIGRATIONS, migration)):
            for _ in range(2):
                with db.open_mission(self.db, "mision-1", write=True) as conn:
                    self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 2)
                    self.assertEqual(conn.execute("SELECT valor FROM ejemplo").fetchone()[0], 7)
                    self.assertEqual(db.read_mission(conn)["paused"], 1)
        backup, = self.db.parent.glob("*.v1-*.sqlite3")
        with closing(sqlite3.connect(backup)) as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 1)
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(conn.execute("SELECT paused FROM mission").fetchone()[0], 1)


@unittest.skipUnless(sys.platform == "win32", "requiere módulo Windows")
class WindowsFinding(unittest.TestCase):
    def test_fix_04_empty_job_without_root_signal_loses_the_exit_code(self):
        from forja.mission import process_windows

        with patch.object(process_windows, "_active_processes", return_value=0), \
                patch.object(process_windows, "_finished", side_effect=[False, True]) as signaled, \
                patch.object(process_windows._winapi, "GetExitCodeProcess", return_value=0) as exit_code:
            result = process_windows._wait("job", "raíz", "runner", (), 1)
            signaled.assert_called_once_with("raíz")
            exit_code.assert_not_called()
        self.assertEqual((result.status, result.process_ended, result.exit_code), ("error", True, None))
        self.assertFalse(result.succeeded)


if __name__ == "__main__":
    unittest.main(verbosity=2)
