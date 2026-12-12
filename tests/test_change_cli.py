"""Contrato del router de FORJA con un paquete OpenSpec simulado y Node local."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forja.change import openspec
from forja.cli import main
from forja.mission.db import init_mission
from forja.mission.plan import add_tasks


NODE = shutil.which("node")
FAKE = """
const fs = require('node:fs');
const path = require('node:path');
const args = process.argv.slice(2);
const [cmd, value] = args;
const entry = {args, cwd: process.cwd()};
if (cmd === 'new' && process.env.TEST_CHANGE_NEW !== 'skip') {
  fs.mkdirSync(path.join('openspec', 'changes', args[2]), {recursive: true});
}
if (cmd === 'archive') {
  entry.tasks = fs.readFileSync(path.join('openspec', 'changes', value, 'tasks.md'), 'utf8');
}
fs.appendFileSync(process.env.TEST_CHANGE_LOG, JSON.stringify(entry) + '\\n');
if (cmd === 'validate') {
  if (!args.includes('--strict')) process.exit(23);
  if (process.env.TEST_CHANGE_INVALID === '1') process.exit(7);
} else if (cmd === 'status') {
  const status = (name) => ({changeName: name, schemaName: process.env.TEST_CHANGE_SCHEMA,
                           artifacts: [{id: 'tasks', status: 'done'}]});
  console.log(JSON.stringify(value === '--all' ? {changes: [status('demo')]} : status(args[2])));
} else {
  console.log(JSON.stringify({
    ...entry,
    env: Object.fromEntries(JSON.parse(process.env.TEST_CHANGE_FLAGS).map(key => [key, process.env[key]])),
    stdin: fs.readFileSync(0, 'utf8'),
  }));
}
"""


@unittest.skipUnless(NODE, "Node es necesario para ejecutar el OpenSpec simulado")
class ChangeCliTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.dict(os.environ, {"FORJA_NODE": str(NODE)}):
            try:
                openspec.check_node(openspec.probe_node(), openspec.read_pin())
            except openspec.OpenSpecError as exc:
                raise unittest.SkipTest(str(exc)) from exc

    def setUp(self):
        area = TemporaryDirectory(prefix="forja cambio ")
        self.addCleanup(area.cleanup)
        self.base = Path(area.name).resolve()
        self.pin = openspec.read_pin()
        self.home = self.base / "datos forja"
        self.package = self.base / "paquete con espacios"
        self.appdata = self.base / "npm global aislado"
        self.log = self.base / "llamadas.jsonl"
        self.root = self.base / "proyecto"
        self.tasks = self.root / "openspec" / "changes" / "demo" / "tasks.md"
        self.tasks.parent.mkdir(parents=True)
        self.db = self.base / "cola #1.sqlite3"
        self.env = {
            **dict.fromkeys(openspec.QUIET_ENV, "incompatible"),
            "FORJA_NODE": str(NODE), "FORJA_HOME": str(self.home),
            "FORJA_OPENSPEC": str(self.package), "APPDATA": str(self.appdata),
            "TEST_CHANGE_LOG": str(self.log), "TEST_CHANGE_INVALID": "0",
            "TEST_CHANGE_SCHEMA": "spec-driven", "TEST_CHANGE_NEW": "",
            "XDG_CONFIG_HOME": str(self.base / "config ajena"), "XDG_DATA_HOME": str(self.base / "datos ajenos"),
            "TEST_CHANGE_FLAGS": json.dumps([*openspec.QUIET_ENV, "XDG_CONFIG_HOME", "XDG_DATA_HOME"]),
        }
        self.make_package(self.package)

    def make_package(self, path, *, version=None):
        (path / "bin").mkdir(parents=True, exist_ok=True)
        (path / "package.json").write_text(json.dumps({"version": version or self.pin.version}), encoding="utf-8")
        (path / "bin" / "openspec.js").write_text(FAKE, encoding="utf-8")

    def call(self, *args, code=0, **env):
        out, err = StringIO(), StringIO()
        with patch.dict(os.environ, {**self.env, **env}), redirect_stdout(out), redirect_stderr(err):
            result = main([str(arg) for arg in args])
        self.assertEqual(result, code, (out.getvalue(), err.getvalue()))
        return out.getvalue(), err.getvalue()

    def change(self, *args, code=0, **env):
        return self.call("change", "--root", self.root, *args, code=code, **env)

    def entries(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def set_states(self, *rows, db=None, mission="demo", project=None):
        db = db or self.db
        project = project or self.root
        project.mkdir(parents=True, exist_ok=True)
        (project / "activa.md").write_text("Misión sintética", encoding="utf-8")
        base = "a" * 40
        init_mission(db, mission, {
            "base_sha": base, "project_root": str(project), "scope_root": ".", "handoff_path": "activa.md",
        })
        add_tasks(db, mission, [
            {"id": task_id, "block_id": "S1", "base_sha": base, "agent": "manual", "executor": "manual"}
            for task_id, _ in rows
        ])
        with sqlite3.connect(db) as conn:
            conn.executemany("UPDATE task SET state = ? WHERE id = ?", [(state, task_id) for task_id, state in rows])
        conn.close()

    def test_setup_check_honors_resolution_order_without_writing(self):
        initial = self.package / "package.json"
        content = initial.read_bytes()
        out, _ = self.call("setup", "--check", "--json")
        report = json.loads(out)
        self.assertEqual(report["version"], self.pin.version)
        self.assertEqual(report["installation"], {"source": "FORJA_OPENSPEC", "path": str(self.package)})
        self.assertTrue(Path(report["node"]["path"]).is_absolute())
        self.assertFalse(self.home.exists())
        self.assertFalse(self.log.exists())
        self.assertEqual(initial.read_bytes(), content)

        self.make_package(self.package, version="0.0.1")
        out, _ = self.call("setup", "--check", "--json", code=1)
        self.assertIn("0.0.1", json.loads(out)["rejected"][0])
        _, error = self.change("list", code=3)
        self.assertIn("forja setup", error)
        self.assertFalse(self.home.exists())
        self.assertFalse(self.log.exists())

        managed = self.home / "openspec" / self.pin.version / openspec.PACKAGE_PATH
        self.make_package(managed)
        out, _ = self.call("setup", "--check", "--json")
        self.assertEqual(json.loads(out)["installation"]["source"], "managed")
        if os.name == "nt":
            global_pkg = self.appdata / "npm" / openspec.PACKAGE_PATH
            self.make_package(global_pkg, version="0.0.2")
            self.make_package(managed, version="0.0.3")
            out, _ = self.call("setup", "--check", "--json", code=1)
            self.assertIn("npm-global", json.loads(out)["rejected"][-1])
            self.make_package(global_pkg)
            out, _ = self.call("setup", "--check", "--json")
            self.assertEqual(json.loads(out)["installation"]["source"], "npm-global")

    def test_setup_installs_once_and_retries_failed_npm_ci(self):
        fake_npm = self.base / "npm-cli.js"
        fake_npm.write_text("""
const fs = require('node:fs');
const entry = {args: process.argv.slice(2), cwd: process.cwd()};
fs.appendFileSync(process.env.TEST_CHANGE_LOG, JSON.stringify(entry) + '\\n');
const pin = require(process.cwd() + '/package-lock.json').packages['node_modules/@fission-ai/openspec'];
const pkg = 'node_modules/@fission-ai/openspec';
fs.mkdirSync(pkg + '/bin', {recursive:true});
fs.writeFileSync(pkg + '/package.json', JSON.stringify({version:pin.version}));
fs.writeFileSync(pkg + '/bin/openspec.js', '');
if (process.env.TEST_CHANGE_INVALID === '1') process.exit(9);
""", encoding="utf-8")
        with patch("forja.change.openspec._npm_cli", return_value=fake_npm):
            out, _ = self.call("setup", "--json", code=1, FORJA_OPENSPEC="", TEST_CHANGE_INVALID="1")
            self.assertIn("npm ci falló", json.loads(out)["errors"][0])
            target = self.home / "openspec" / self.pin.version
            self.assertFalse(target.exists())
            out, _ = self.call("setup", "--json", FORJA_OPENSPEC="")
            self.assertTrue(json.loads(out)["installed"])
            self.assertEqual((target / "package-lock.json").read_bytes(),
                             (openspec.VENDOR / "package-lock.json").read_bytes())
            self.assertEqual((target / "package.json").read_bytes(),
                             (openspec.VENDOR / "package.json").read_bytes())
            self.assertEqual(self.entries()[-1]["args"][:4], ["ci", "--ignore-scripts", "--no-audit", "--no-fund"])
        with patch("forja.change.openspec._npm_cli", side_effect=AssertionError("npm ya instalado")):
            out, _ = self.call("setup", "--json", FORJA_OPENSPEC="")
        self.assertFalse(json.loads(out)["installed"])
        self.assertEqual(len(self.entries()), 2)

    def test_setup_reports_node_below_minimum(self):
        with patch("forja.change.openspec._run", return_value=subprocess.CompletedProcess(
            [], 0, stdout="v22.19.0\n", stderr="",
        )):
            out, _ = self.call("setup", "--check", "--json", code=1)
        report = json.loads(out)
        self.assertEqual(report["node"]["version"], "22.19.0")
        self.assertIn("no cumple", report["errors"][0])
        self.assertFalse(self.home.exists())

    def test_wrappers_pass_expected_arguments_and_disable_telemetry(self):
        out, _ = self.call("openspec", "--", "--version")
        report = json.loads(out)
        self.assertEqual(report["args"], ["--version"])
        xdg = self.home / "openspec" / "xdg"
        self.assertEqual(report["env"], {
            **openspec.QUIET_ENV, "XDG_CONFIG_HOME": str(xdg / "config"), "XDG_DATA_HOME": str(xdg / "data"),
        })
        self.assertTrue(all(path.is_dir() for path in (xdg / "config", xdg / "data")))
        self.assertFalse(Path(self.env["XDG_DATA_HOME"]).exists())
        self.assertFalse(Path(self.env["XDG_CONFIG_HOME"]).exists())
        self.assertEqual(report["stdin"], "")
        self.change("new", "nuevo", "--description", "Texto de prueba")
        self.assertTrue(self.tasks.parent.with_name("nuevo").is_dir())
        self.change("list", "--specs")
        self.call("change", "show", "demo", "--root", self.root, "--type", "change")
        self.change("instructions", "tasks", "--change", "demo", "--json")
        self.change("validate", "--all", "--json")
        self.change("validate", "demo")
        entries = self.entries()[1:]
        self.assertTrue(all(Path(entry["cwd"]) == self.root for entry in entries))
        self.assertEqual([entry["args"] for entry in entries], [
            ["new", "change", "nuevo", "--description", "Texto de prueba"],
            ["list", "--specs"],
            ["show", "demo", "--no-interactive", "--type", "change"],
            ["instructions", "tasks", "--change", "demo", "--json"],
            ["validate", "--all", "--strict", "--no-interactive", "--json"],
            ["validate", "demo", "--strict", "--no-interactive"],
        ])

    def test_change_rejects_missing_or_empty_root_even_below_an_openspec_project(self):
        descendant = self.root / "otro"
        descendant.mkdir()
        for empty in (False, True):
            if empty:
                (descendant / "openspec").mkdir()
            for args in (("list",), ("new", "demostracion"), ("status", "demo"), ("archive", "demo")):
                self.call("change", "--root", descendant, *args, code=3)
        self.assertEqual(self.entries(), [])

    def test_new_rejects_success_without_the_expected_directory(self):
        _, error = self.change("new", "ausente", code=3, TEST_CHANGE_NEW="skip")
        self.assertIn("OpenSpec no creó el cambio", error)
        self.assertIn(str(self.tasks.parent.with_name("ausente")), error)

    def test_passthrough_allows_only_read_commands_in_the_local_root(self):
        with patch("forja.change.cli.Path.cwd", return_value=self.root):
            read = ("--version", "--help", "help", "list", "show", "validate", "status",
                    "instructions", "schemas", "templates")
            for command in read:
                args = {"status": ["--change", "demo"], "validate": ["--strict"]}.get(command, [])
                self.call("openspec", "--", command, *args)
            for args in (
                ("init",), ("config", "set", "defaultStore", "otro"), ("new", "change", "otro"),
                ("archive", "demo"), ("update",), ("status", "--store=otro"), ("show", "--store", "otro"),
                ("--help", "init"), ("--version", "update"),
            ):
                _, error = self.call("openspec", "--", *args, code=3)
                self.assertIn("forja change", error)
        self.assertEqual([entry["args"][0] for entry in self.entries()], list(read))

    def test_status_uses_queue_and_drift_and_supports_change_without_queue(self):
        original = b"- [ ] uno (forja: A)\r\n- [ X ] dos (forja: B)\r\n"
        self.tasks.write_bytes(original)
        db = self.home / "missions" / "cola" / "mission.sqlite3"
        self.set_states(("A", "completed"), ("B", "ready"), ("C", "ready"), db=db, mission="cola")
        out, _ = self.change("status", "demo", "--mission", "cola", "--json")
        report = json.loads(out)
        self.assertEqual(report["artifacts"][0]["id"], "tasks")
        local = report["forja"]
        self.assertEqual(local["queue"], {"completed": 1, "ready": 2})
        self.assertEqual(local["tasks"]["drift"]["pending"], [1])
        self.assertEqual(local["tasks"]["drift"]["conflicts"], [2])
        self.assertEqual(self.tasks.read_bytes(), original)
        out, _ = self.change("status", "demo", "--json", code=3)
        info = json.loads(out)["forja"]["tasks"]
        self.assertIsNone(info["drift"])
        self.assertIn("No se encontró la base", info["error"])
        out, _ = self.change("status", "demo", code=3)
        self.assertIn("Deriva: desconocida", out)
        self.assertNotIn("0 pendientes", out)
        out, _ = self.change("status", "--json")
        self.assertIsNone(json.loads(out)["changes"][0]["forja"]["tasks"]["drift"])
        out, _ = self.change("status", "demo", "--db", db, "--json", code=3)
        info = json.loads(out)["forja"]["tasks"]
        self.assertIsNone(info["drift"])
        self.assertIn("El ID solicitado no coincide", info["error"])

        self.tasks.write_bytes(b"- [x] sin enlace")
        out, _ = self.change("status", "--json")
        local = json.loads(out)["changes"][0]["forja"]
        self.assertEqual(local["level"], "cambio")
        self.assertIsNone(local["queue"])
        self.assertEqual(local["tasks"]["checked"], 1)

    def test_archive_checks_validation_before_inputs(self):
        self.tasks.write_bytes(b"- [ ] tarea (forja: A)")
        self.change("archive", "demo", "--db", self.db, code=7, TEST_CHANGE_INVALID="1")
        self.assertEqual([entry["args"][0] for entry in self.entries()], ["validate"])
        self.assertFalse(self.db.exists())
        self.assertEqual(self.tasks.read_bytes(), b"- [ ] tarea (forja: A)")

    def test_archive_rejects_missing_input_incomplete_task_and_open_checkbox(self):
        self.change("archive", "demo", code=3)
        original = b"- [ ] falta sincronizar (forja: A)\r\n- [ X ] tarea cancelada (forja: C)\r\n"
        self.tasks.write_bytes(original)
        _, err = self.change("archive", "demo", "--db", self.db, code=3)
        self.assertIn("No se encontró la base", err)
        self.set_states(("A", "completed"), ("C", "cancelled"))
        _, err = self.change("archive", "demo", "--db", self.db, code=2)
        self.assertIn("sin completar: C", err)
        self.assertEqual(self.tasks.read_bytes(), original)

        original = b"- [ ] falta sincronizar (forja: A)\r\n  + [~] abierta sin enlace\r\n"
        self.tasks.write_bytes(original)
        _, err = self.change("archive", "demo", "--db", self.db, code=2)
        self.assertIn("Casillas abiertas", err)
        self.assertEqual(self.tasks.read_bytes(), original)
        self.assertEqual([entry["args"][0] for entry in self.entries()], ["validate", "status"] * 4)

    def test_archive_syncs_then_archives_without_bypassing_validation(self):
        self.tasks.write_bytes(b"- [ ] tarea (forja: A, B)\r\n- [ X ] manual")
        self.set_states(("A", "completed"), ("B", "completed"))
        self.change("archive", "demo", "--db", self.db)
        validate, status, archive = self.entries()
        self.assertEqual(validate["args"], ["validate", "demo", "--strict", "--type", "change", "--no-interactive"])
        self.assertEqual(archive["args"], ["archive", "demo", "-y"])
        self.assertEqual(status["args"], ["status", "--change", "demo", "--json"])
        self.assertEqual(archive["tasks"], "- [x] tarea (forja: A, B)\r\n- [ X ] manual")

    def test_archive_accepts_change_with_only_manually_completed_tasks(self):
        self.tasks.write_bytes(b"- [x] manual\n")
        self.change("archive", "demo")
        self.assertEqual(self.entries()[-1]["args"], ["archive", "demo", "-y"])
        self.assertFalse((self.home / "missions").exists())

    def test_archive_rejects_open_queue_even_without_linked_checkboxes(self):
        self.tasks.write_bytes(b"- [x] manual\n")
        db = self.home / "missions" / "demo" / "mission.sqlite3"
        self.set_states(("A", "completed"), ("B", "cancelled"), ("C", "ready"), ("D", "failed"), db=db)
        _, error = self.change("archive", "demo", code=2)
        self.assertIn("tareas abiertas: C", error)
        self.assertEqual([entry["args"][0] for entry in self.entries()], ["validate", "status"])
        with sqlite3.connect(db) as conn:
            conn.execute("UPDATE task SET state = 'cancelled' WHERE id = 'C'")
        conn.close()
        self.change("archive", "demo")
        self.assertEqual(self.entries()[-1]["args"], ["archive", "demo", "-y"])

    def test_archive_rejects_custom_schema_before_sync_or_archive(self):
        original = b"- [ ] sincronizable (forja: A)"
        self.tasks.write_bytes(original)
        self.set_states(("A", "completed"))
        _, error = self.change("archive", "demo", "--db", self.db, code=3, TEST_CHANGE_SCHEMA="otro")
        self.assertIn("requiere el esquema spec-driven", error)
        self.assertEqual(self.tasks.read_bytes(), original)
        self.assertEqual([entry["args"][0] for entry in self.entries()], ["validate", "status"])

    def test_archive_rejects_missing_explicit_base(self):
        self.tasks.write_bytes(b"- [x] manual\n")
        _, error = self.change("archive", "demo", "--db", self.base / "ausente.sqlite3", code=3)
        self.assertIn("No se encontró la base", error)
        _, error = self.change("archive", "demo", "--mission", "otra", code=3)
        self.assertIn("No se encontró la base", error)
        self.assertNotIn(["archive", "demo", "-y"], [entry["args"] for entry in self.entries()])

    def test_archive_rejects_local_spec_driven_schema(self):
        original = b"- [x] manual\n"
        self.tasks.write_bytes(original)
        (self.root / "openspec" / "schemas" / "spec-driven").mkdir(parents=True)
        _, error = self.change("archive", "demo", code=3)
        self.assertIn("incorporado", error)
        self.assertEqual(self.tasks.read_bytes(), original)
        self.assertEqual([entry["args"][0] for entry in self.entries()], ["validate", "status"])

    def test_archive_rejects_user_spec_driven_schema_in_isolated_area(self):
        original = b"- [x] manual\n"
        self.tasks.write_bytes(original)
        user = self.home / "openspec" / "xdg" / "data" / "openspec" / "schemas" / "spec-driven"
        user.mkdir(parents=True)
        _, error = self.change("archive", "demo", code=3)
        self.assertIn("de usuario", error)
        self.assertEqual(self.tasks.read_bytes(), original)
        self.assertNotIn(["archive", "demo", "-y"], [entry["args"] for entry in self.entries()])

    def test_sync_rejects_missing_explicit_base_without_links(self):
        self.tasks.write_bytes(b"- [x] manual\n")
        _, error = self.change("sync", "demo", "--db", self.base / "ausente.sqlite3", code=3)
        self.assertIn("No se encontró la base", error)

    def test_archive_rejects_foreign_queue_and_displaced_link(self):
        original = b"- [ ] sincronizable (forja: A)"
        self.tasks.write_bytes(original)
        self.set_states(("A", "completed"), project=self.base / "otro")
        database = self.db.read_bytes()
        self.change("archive", "demo", "--db", self.db, code=3)
        self.change("archive", "demo", "--mission", "otra", "--db", self.db, code=3)
        self.assertEqual(self.entries(), [])
        self.assertEqual(self.tasks.read_bytes(), original)
        self.assertEqual(self.db.read_bytes(), database)
        displaced = original + b"\n  texto posterior"
        self.tasks.write_bytes(displaced)
        _, error = self.change("archive", "demo", code=3)
        self.assertIn("Enlace forja desplazado", error)
        self.assertEqual(self.tasks.read_bytes(), displaced)
        self.assertEqual([entry["args"][0] for entry in self.entries()], ["validate", "status"])
