"""Contrato de mission desde el router común y los lanzadores de Windows."""

from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forja.cli import main
from forja.mission.process import ProcessResult, Qualification
from forja.mission.state import Outcome
from forja.mission.store import MissionStore


ROOT = Path(__file__).resolve().parents[1]
BASE = "a" * 40


class MissionCliTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="forja misión ")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.project = self.root / "proyecto"
        self.project.mkdir()
        self.active = self.project / "activa.md"
        self.active.write_text("Misión sintética", encoding="utf-8")
        self.manifest = self.write_json("manifiesto.json", {
            "base_sha": BASE, "project_root": str(self.project), "scope_root": ".",
            "handoff_path": "activa.md",
        })
        self.home = self.root / "datos forja"
        self.db = self.root / "otra base.sqlite3"
        self.store = MissionStore(self.db, "demo")
        self.env = {"FORJA_HOME": str(self.home), "FORJA_PYTHON": sys.executable}

    def write_json(self, name, document):
        path = self.root / name
        path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
        return path

    def task(self, task_id, *, output=None, executor="manual", depends=(), attempts=1):
        config = {}
        agent = "claude" if executor == "manual" else executor
        if executor != "manual":
            config.update(cwd=str(self.project), write_root=str(self.project), timeout=5)
        if executor == "shell":
            config["argv"] = [str(Path(sys.executable).resolve()), "-c", "print('hola')"]
        if executor == "codex":
            config.update(executable=str(Path(sys.executable).resolve()), brief="activa.md",
                          model="test-model", effort="high")
        if output:
            config["outputs"] = [{"kind": "informe", "path": output}]
        return {
            "id": task_id, "block_id": "C7", "base_sha": BASE, "agent": agent, "executor": executor,
            "config": config, "depends_on": list(depends), "max_attempts": attempts,
        }

    def call(self, *args, code=0, explicit=True):
        stdout, stderr = StringIO(), StringIO()
        base = ["mission", "--db", str(self.db)] if explicit else ["mission"]
        with patch.dict(os.environ, self.env), redirect_stdout(stdout), redirect_stderr(stderr):
            try:
                returned = main(base + [str(arg) for arg in args])
            except SystemExit as exc:
                returned = exc.code
        self.assertEqual(returned, code, (stdout.getvalue(), stderr.getvalue()))
        return stdout.getvalue(), stderr.getvalue()

    def init(self, *tasks):
        self.call("init", "demo", "--manifest", self.manifest)
        if tasks:
            self.call("add", "demo", "--file", self.write_json("tareas.json", tasks))

    def status(self):
        return json.loads(self.call("status", "demo", "--json")[0])

    def test_help_lists_commands_and_uses_the_common_db_option(self):
        help_text, _ = self.call("--help", explicit=False)
        for item in ("--db", "init", "add", "status", "run", "pause", "resume", "handoff",
                     "complete", "resolve", "cancel", "report"):
            self.assertIn(item, help_text)
        self.assertIn("--manifest", self.call("init", "--help")[0])
        self.assertIn("--allow-codex", self.call("run", "--help")[0])
        self.assertIn("--evidence", self.call("complete", "--help")[0])
        self.assertIn("--output", self.call("report", "--help")[0])
        self.call("pause", "demo", code=2)

    def test_default_and_explicit_paths_require_the_registered_id(self):
        for command in (("status", "demo"), ("handoff", "demo", "A"), ("report", "demo")):
            self.assertIn("No existe la base", self.call(*command, code=2, explicit=False)[1])
        self.assertFalse(self.home.exists())
        self.call("init", "demo", "--manifest", self.manifest, explicit=False)
        default = self.home / "missions" / "demo" / "mission.sqlite3"
        self.assertTrue(default.is_file())
        self.assertFalse(self.db.exists())
        self.call("status", "demo", "--json", explicit=False)
        self.init()
        before = self.db.read_bytes()
        self.call("status", "distinta", code=2)
        self.call("init", "../demo", "--manifest", self.manifest, code=2)
        self.call("init", "distinta", "--manifest", self.manifest, code=2)
        self.assertEqual(self.db.read_bytes(), before)

    def test_parse_errors_report_context_without_echoing_json(self):
        malformed = self.root / "inválido.json"
        malformed.write_text('{"dato privado": }', encoding="utf-8")
        error = self.call("init", "demo", "--manifest", malformed, code=2)[1]
        self.assertIn("forja mission init: Manifiesto: JSON inválido", error)
        self.assertNotIn("dato privado", error)
        self.assertFalse(self.db.exists())
        self.init()
        before = self.db.read_bytes()
        self.call("add", "demo", "--file", self.write_json("objeto.json", {}), code=2)
        self.assertEqual(self.db.read_bytes(), before)

    def test_queries_read_snapshot_without_executing_or_mutating_mission(self):
        self.init(self.task("A", output="salida.txt"), self.task("B", depends=("A",)))
        self.call("pause", "demo", "--reason", "relevo")
        before = self.db.read_bytes()
        with patch("forja.mission.cli.run_mission") as runner, patch("forja.mission.quota.admit") as admit:
            status = self.status()
            self.assertTrue(status["paused"])
            a, b = status["tasks"]
            self.assertEqual((a["waiting"], b["waiting"]), ("manual", "dependencies"))
            self.assertEqual(b["unmet_dependencies"][0]["prerequisite_id"], "A")
            self.assertIn("espera cierre manual", self.call("status", "demo")[0])
            handoff = json.loads(self.call("handoff", "demo", "B")[0])
            self.assertEqual(handoff["references"], [])
            self.assertEqual(handoff["event_seq"], status["event_seq"])
            self.assertIn("demo", self.call("report", "demo")[0])
            self.call("report", "demo", "--output", "dirección.md")
            self.call("report", "demo", "--output", self.active, code=2)
            runner.assert_not_called()
            admit.assert_not_called()
        self.assertIn("demo", (self.root / (self.db.name + ".private") / "dirección.md").read_text(
            encoding="utf-8",
        ))
        self.assertEqual(self.db.read_bytes(), before)
        self.assertEqual(self.active.read_text(encoding="utf-8"), "Misión sintética")

    def test_manual_completion_validates_outputs_and_binds_current_inputs_while_paused(self):
        self.init(self.task("A", output="salida A.txt"), self.task("B", output="b.txt", depends=("A",)))
        self.call("run", "demo", code=3)
        self.call("pause", "demo", "--reason", "pausa manual")
        self.call("complete", "demo", "A", code=2)
        a = self.project / "salida A.txt"
        self.call("complete", "demo", "A", "--evidence", a, code=2)
        a.write_bytes(b"evidencia A")
        b = self.project / "b.txt"
        b.write_bytes(b"evidencia B")
        self.call("complete", "demo", "B", "--evidence", b, code=2)
        self.call("complete", "demo", "A", "--evidence", a)
        self.call("complete", "demo", "A", "--evidence", a, code=2)
        a.write_bytes(b"cambio")
        refs = json.loads(self.call("handoff", "demo", "B")[0])["references"]
        self.assertEqual(refs[0]["status"], "obsolete")
        self.assertEqual(refs[0]["sha256"], sha256(b"evidencia A").hexdigest())
        self.assertIn("Evidencia obsoleta", self.call("complete", "demo", "B", "--evidence", b, code=2)[1])
        a.write_bytes(b"evidencia A")
        self.call("complete", "demo", "B", "--evidence", "b.txt")
        self.assertTrue(self.status()["paused"])
        self.call("resume", "demo", "--reason", "fin")
        self.call("run", "demo")
        with self.store.read() as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM attempt").fetchone()[0], 2)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM attempt_input").fetchone()[0], 1)

    def test_run_exit_codes_for_failure_cancel_and_busy(self):
        self.init(self.task("A", executor="shell"), self.task("B", depends=("A",)))
        with (patch("forja.mission.runner.process.qualify",
                    return_value=Qualification("test", "1", True, "ok")),
              patch("forja.mission.runner.process.execute",
                    return_value=ProcessResult("failed", True, "fallo", exit_code=7))):
            self.call("run", "demo", code=1)
        with self.store.runner():
            self.call("run", "demo", code=4)
        self.call("cancel", "demo", "B", "--reason", "retirada")
        self.assertEqual([task["state"] for task in self.status()["tasks"]], ["failed", "cancelled"])
        self.call("run", "demo", code=1)

    def test_codex_grants_and_quota_resolution_without_launch(self):
        self.init(self.task("A", executor="codex"), self.task("B", executor="codex"))
        with patch("forja.mission.quota.admit") as admit:
            self.call("run", "demo", code=3)
            self.call("run", "demo", "--allow-codex", "desconocida", code=2)
            self.call("run", "demo", "--allow-codex", "all", "--allow-codex", "B", code=2)
            admit.assert_not_called()
            admit.return_value = {"code": 1, "reason": "reserva"}
            self.assertIn("bloqueo persistente", self.call("run", "demo", "--allow-codex", "all", code=2)[0])
            # Un bloqueo por cuota no cierra la admisión: B también se evalúa y se bloquea.
            self.assertEqual([t["block_reason"] for t in self.status()["tasks"]], ["quota", "quota"])
            self.assertIn("reserva", self.call("resolve", "demo", "A", "--reason", "revisada", code=2)[1])
            admit.return_value = {"code": 0}
            self.call("resolve", "demo", "A", "--reason", "revisada")
            self.call("run", "demo", code=2)
            self.assertEqual(admit.call_count, 4)
        with self.store.read() as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM attempt").fetchone()[0], 0)

    def test_resolve_checks_scope_and_restored_input_before_reopening(self):
        self.init(self.task("A", output="a.txt"), self.task("B", executor="shell", depends=("A",)))
        artifact = self.project / "a.txt"
        artifact.write_bytes(b"original")
        self.call("complete", "demo", "A", "--evidence", artifact)
        artifact.write_bytes(b"stale")
        self.call("run", "demo", code=2)
        self.assertEqual(self.status()["tasks"][1]["block_reason"], "evidence")
        self.call("resolve", "demo", "B", "--reason", "revisión", code=2)
        artifact.write_bytes(b"original")
        self.call("resolve", "demo", "B", "--reason", "restaurada")
        with self.store.runner() as cycle:
            self.assertTrue(cycle.block_candidate("B", "scope", "ruta no acreditada"))
        with patch("forja.mission.cli.shell.prepare", side_effect=OSError):
            self.call("resolve", "demo", "B", "--reason", "ruta aún ausente", code=2)
        self.call("resolve", "demo", "B", "--reason", "ruta acreditada")

    def test_resolve_checks_supervisor_and_receipt_without_claiming(self):
        self.init(self.task("A", executor="shell"))
        with self.store.runner() as cycle:
            self.assertTrue(cycle.block_candidate("A", "supervisor", "sin cualificación"))
        with patch("forja.mission.cli.process.qualify",
                   return_value=Qualification("test", "1", False, "sin cualificación")) as qualify:
            self.call("resolve", "demo", "A", "--reason", "revisión", code=2)
            qualify.return_value = Qualification("test", "1", True, "ok")
            self.call("resolve", "demo", "A", "--reason", "supervisor acreditado")

        with self.store.runner() as cycle:
            self.assertTrue(cycle.block_candidate("A", "process_receipt", "sin recibo"))
        with patch("forja.mission.cli.process.prepare_receipt", side_effect=OSError):
            self.call("resolve", "demo", "A", "--reason", "revisión", code=2)
        self.call("resolve", "demo", "A", "--reason", "escritura acreditada")
        self.assertEqual(self.status()["tasks"][0]["state"], "pending")
        self.assertFalse(list(self.root.rglob("*.forja-job")))
        with self.store.read() as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM attempt").fetchone()[0], 0)

    def test_resolve_after_missing_output_checks_the_output_and_preserves_attempts(self):
        self.init(self.task("A", executor="shell", output="salida.txt", attempts=2))
        with (patch("forja.mission.runner.process.qualify",
                    return_value=Qualification("test", "1", True, "ok")),
              patch("forja.mission.runner.process.execute",
                    return_value=ProcessResult("exited", True, "ok", exit_code=0))):
            self.call("run", "demo", code=2)
        self.assertIn("ausente", self.call("resolve", "demo", "A", "--reason", "revisión", code=2)[1])
        (self.project / "salida.txt").write_bytes(b"salida verificada")
        self.call("resolve", "demo", "A", "--reason", "salida restaurada")
        self.assertEqual(self.status()["tasks"][0]["state"], "pending")
        with self.store.read() as conn:
            self.assertEqual(conn.execute("SELECT state FROM attempt").fetchone()[0], "failed")

    def test_resolve_profile_rechecks_brief_without_executing(self):
        self.init(self.task("A", executor="codex"))
        with self.store.runner(allow_codex="all") as cycle:
            self.assertTrue(cycle.block_candidate("A", "profile", "perfil no acreditado"))
        with (patch("forja.mission.cli.quota.admit", return_value={"code": 0}),
              patch("forja.mission.cli.codex.qualify") as qualify,
              patch("forja.mission.cli.codex.prepare") as prepare,
              patch("forja.mission.cli.run_mission") as runner):
            prepare.side_effect = OSError
            self.call("resolve", "demo", "A", "--reason", "brief no acreditado", code=2)
            prepare.side_effect = None
            self.call("resolve", "demo", "A", "--reason", "perfil acreditado")
            self.assertEqual(qualify.call_count, 2)
            self.assertEqual(prepare.call_args.kwargs["qualification"], qualify.return_value)
            runner.assert_not_called()
        self.assertEqual(self.status()["tasks"][0]["state"], "pending")

    def test_uncertain_cancel_requires_proof_and_reconciliation_with_hash(self):
        self.init(self.task("A", executor="shell"))
        with self.store.runner() as cycle:
            attempt = cycle.claim("A", process_receipt="recibo sintético").consume()
            self.store.finish(attempt.id, attempt.run_id, Outcome(False, None, "fin incierto"))
        self.call("cancel", "demo", "A", "--reason", "retirada", code=2)
        outside = self.root / "fuera.txt"
        outside.write_bytes(b"fuera")
        self.call("cancel", "demo", "A", "--reason", "retirada", "--evidence", outside, code=2)
        proof = self.project / "conciliación.txt"
        proof.write_bytes(b"efecto revisado")
        with patch("forja.mission.cli.process.prove_end", return_value=None):
            self.call("cancel", "demo", "A", "--reason", "retirada", "--evidence", proof, code=2)
        with patch("forja.mission.cli.process.prove_end", return_value=True):
            self.call("resolve", "demo", "A", "--reason", "reintento", "--evidence", proof, code=2)
            self.call("cancel", "demo", "A", "--reason", "retirada", "--evidence", proof)
        with self.store.read() as conn:
            event = conn.execute("SELECT data_json FROM event WHERE kind = 'task_cancelled'").fetchone()
        ref = json.loads(event[0])["reconciliation"][0]
        self.assertEqual((ref["path"], ref["kind"], ref["sha256"]),
                         (proof.name, "reconciliation", sha256(proof.read_bytes()).hexdigest()))

    def test_module_launcher(self):
        self.check_launcher([sys.executable, "-X", "utf8", "-m", "forja"])

    @unittest.skipUnless(os.name == "nt", "Lanzador de PowerShell y cmd disponible en Windows")
    def test_cmd_launcher(self):
        self.check_launcher([str(ROOT / "bin" / "forja.cmd")])

    def test_bash_launcher(self):
        bash = shutil.which("bash")
        if bash is None:
            self.skipTest("Bash no está en PATH")
        version = subprocess.run([bash, "--version"], capture_output=True, timeout=15)
        if os.name == "nt" and version.returncode == 0xC0000142:
            self.skipTest("Git Bash no puede inicializarse en este entorno (0xC0000142)")
        self.assertEqual(version.returncode, 0, version.stderr)
        self.check_launcher([bash, "./bin/forja"])

    def check_launcher(self, launcher):
        batch = self.write_json("lote lanzador.json", [self.task("A", output="prueba ñ.txt")])
        output = self.project / "prueba ñ.txt"
        output.write_bytes(b"prueba de lanzadores")
        for args, code, content in (
            (("init", "demo", "--manifest", self.manifest), 0, "Misión demo registrada"),
            (("add", "demo", "--file", batch), 0, "Tareas registradas: 1"),
            (("run", "demo"), 3, "Queda trabajo en espera"),
            (("complete", "demo", "A", "--evidence", output.name), 0, "Tarea A completada"),
            (("run", "demo"), 0, "Todas las tareas están completadas"),
            (("status", "demo", "--json"), 0, '"state": "completed"'),
            (("report", "demo"), 0, "prueba ñ.txt"),
        ):
            result = subprocess.run(
                [*launcher, "mission", "--db", str(self.db), *map(str, args)],
                cwd=ROOT, env={**os.environ, **self.env}, stdin=subprocess.DEVNULL,
                capture_output=True, encoding="utf-8", timeout=15,
            )
            self.assertEqual(result.returncode, code, (args, result.stderr))
            self.assertIn(content, result.stdout)
