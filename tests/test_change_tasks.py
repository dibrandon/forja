"""Casillas, lote de misión y proyección con archivos y SQLite temporales."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forja.change.tasks import TaskFile
from forja.cli import main
from forja.mission.db import init_mission
from forja.mission.plan import add_tasks


BASE = "a" * 40


class ChangeTasksTest(unittest.TestCase):
    def setUp(self):
        area = TemporaryDirectory(prefix="forja tareas ")
        self.addCleanup(area.cleanup)
        self.base = Path(area.name).resolve()
        self.root = self.base / "proyecto"
        self.path = self.root / "openspec" / "changes" / "demo" / "tasks.md"
        self.path.parent.mkdir(parents=True)
        self.home = self.base / "datos forja"
        self.db = self.home / "missions" / "demo" / "mission.sqlite3"

    def call(self, *args, code=0):
        stdout, stderr = StringIO(), StringIO()
        with patch.dict(os.environ, {"FORJA_HOME": str(self.home)}):
            with redirect_stdout(stdout), redirect_stderr(stderr):
                result = main(["change", "--root", str(self.root), *map(str, args)])
        self.assertEqual(result, code, (stdout.getvalue(), stderr.getvalue()))
        return stdout.getvalue(), stderr.getvalue()

    def set_states(self, *rows, project=None, scope=".", mission="demo"):
        project = project or self.root
        handoff = project / "activa.md"
        handoff.parent.mkdir(parents=True, exist_ok=True)
        handoff.write_text("Misión sintética", encoding="utf-8")
        init_mission(self.db, mission, {
            "base_sha": BASE, "project_root": str(project), "scope_root": str(scope),
            "handoff_path": "activa.md",
        })
        add_tasks(self.db, mission, [
            {"id": task_id, "block_id": "S1", "base_sha": BASE, "agent": "manual", "executor": "manual"}
            for task_id, _ in rows
        ])
        with sqlite3.connect(self.db) as conn:
            conn.executemany("UPDATE task SET state = ? WHERE id = ?", [(state, task_id) for task_id, state in rows])
        conn.close()

    def test_parser_and_sync_preserve_bytes_line_endings_and_unlinked_checkboxes(self):
        original = (
            b"\xef\xbb\xbf## 2. Entrega\r\n"
            b"  - [ ] Revisi\xc3\xb3n (forja: A, B)  \r\n"
            b"* [ X ] Terminada (forja: A)\r\n"
            b"+ [~] Documentaci\xc3\xb3n\n"
            b"  segunda l\xc3\xadnea (forja: B)\r\n"
            b"1) [] Manual \xff\r\n"
            b"- [C](./documento)\r\n"
            b"- [ ] Manual m\xc3\xa1s texto"
        )
        self.path.write_bytes(original)
        boxes = TaskFile.read(self.path).checkboxes
        self.assertEqual([(box.line, box.checked, box.ids) for box in boxes], [
            (2, False, ("A", "B")), (3, True, ("A",)), (4, False, ("B",)),
            (6, False, ()), (8, False, ()),
        ])
        self.set_states(("A", "completed"), ("B", "completed"))
        db_contents = self.db.read_bytes()
        self.call("sync", "demo", code=1)
        self.assertEqual(self.path.read_bytes(), original)
        self.call("sync", "demo", "--write")
        expected = original.replace(b"  - [ ] Revisi", b"  - [x] Revisi").replace(b"+ [~]", b"+ [x]")
        self.assertEqual(self.path.read_bytes(), expected)
        self.call("sync", "demo")
        before = self.path.stat().st_mtime_ns
        self.call("sync", "demo", "--write")
        self.assertEqual(self.path.stat().st_mtime_ns, before)
        self.assertEqual(self.db.read_bytes(), db_contents)

    def test_sync_conflict_never_partially_writes_other_pending_changes(self):
        original = b"- [x] error (forja: A, B)\r\n- [ ] lista (forja: A)"
        self.path.write_bytes(original)
        self.set_states(("A", "completed"), ("B", "cancelled"))
        for flags in ((), ("--write",)):
            _, error = self.call("sync", "demo", *flags, code=2)
            self.assertIn("líneas 1", error)
            self.assertEqual(self.path.read_bytes(), original)

    def test_sync_reports_missing_database_file_and_task_id(self):
        self.call("sync", "demo", code=3)
        original = b"- [ ] lista (forja: A)\n- [ ] inexistente (forja: B)"
        self.path.write_bytes(original)
        self.call("sync", "demo", "--write", code=3)
        self.assertFalse(self.db.parent.exists())
        self.set_states(("A", "completed"))
        _, error = self.call("sync", "demo", "--write", code=3)
        self.assertIn("inexistentes: B", error)
        self.assertEqual(self.path.read_bytes(), original)

    def test_sync_does_not_need_sqlite_when_no_checkbox_is_linked(self):
        original = b"- [ ] manual\r\n- [ X ] terminada\r\n"
        self.path.write_bytes(original)
        self.call("sync", "demo", "--write")
        self.assertFalse(self.home.exists())
        self.assertEqual(self.path.read_bytes(), original)

    def test_sync_rejects_mismatched_mission_and_project_without_writing(self):
        original = b"- [ ] tarea (forja: A)"
        self.path.write_bytes(original)
        self.set_states(("A", "completed"), project=self.base / "otro proyecto")
        database = self.db.read_bytes()
        _, error = self.call("sync", "demo", "--write", code=3)
        self.assertIn("no coincide con el proyecto", error)
        _, error = self.call("sync", "demo", "--mission", "otra", "--db", self.db, "--write", code=3)
        self.assertIn("El ID solicitado no coincide", error)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(self.db.read_bytes(), database)

    def test_sync_accepts_registered_worktree_and_explicit_mission(self):
        self.path.write_bytes(b"- [ ] tarea (forja: A)")
        self.set_states(("A", "completed"), project=self.base / "proyecto principal",
                        scope=self.root, mission="cierre")
        self.call("sync", "demo", "--mission", "cierre", "--db", self.db, "--write")
        self.assertEqual(self.path.read_bytes(), b"- [x] tarea (forja: A)")

    def test_sync_rejects_tasks_symlink_before_reading(self):
        original = b"- [ ] tarea (forja: A)"
        self.path.write_bytes(original)
        with patch.object(Path, "is_symlink", autospec=True, side_effect=lambda path: path == self.path):
            _, error = self.call("sync", "demo", "--write", code=3)
            self.assertIn("enlace simbólico", error)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertFalse(self.db.exists())

    def test_sync_rejects_tasks_symlink_even_when_target_is_inside_project(self):
        target = self.path.with_name("original.md")
        original = b"- [ ] tarea (forja: A)"
        target.write_bytes(original)
        try:
            self.path.symlink_to(target)
        except OSError as exc:
            self.skipTest(f"No se pudo crear el enlace simbólico de prueba: {exc}")
        self.set_states(("A", "completed"))
        for flags in ((), ("--write",)):
            _, error = self.call("sync", "demo", *flags, code=3)
            self.assertIn("enlace simbólico", error)
        self.assertTrue(self.path.is_symlink())
        self.assertEqual(target.read_bytes(), original)

    def test_sync_keeps_empty_box_adjacent_to_markdown_link_recognizable(self):
        self.path.write_bytes(b"- [ ](nota) (forja: A)")
        self.set_states(("A", "completed"))
        self.call("sync", "demo", "--write")
        checkbox, = TaskFile.read(self.path).checkboxes
        self.assertTrue(checkbox.checked)
        self.assertEqual(checkbox.ids, ("A",))
        self.assertEqual(self.path.read_bytes(), b"- [x] (nota) (forja: A)")

    def test_plan_produces_a_repeatable_batch_accepted_by_mission_add(self):
        original = (
            b"## 1. Preparar\r\n"
            b"- [ ] preparaci\xc3\xb3n  \r\n"
            b"- [ ] existente (forja: T1-1)\r\n"
            b"- [x] cerrar\r\n"
            b"## 4) Pruebas\r\n"
            b"  1. [ ] probar\r\n"
            b"  con cuidado"
        )
        self.path.write_bytes(original)
        preview, _ = self.call("plan", "demo", "--base-sha", BASE)
        self.assertEqual(self.path.read_bytes(), original)
        output = self.base / "lote.json"
        self.call("plan", "demo", "--base-sha", BASE, "--write", "--output", output)
        batch = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(batch, json.loads(preview))
        self.assertEqual([(item["id"], item["block_id"]) for item in batch],
                         [("T1-2", "S1"), ("T4-1", "S4")])
        self.assertTrue(all(item["base_sha"] == BASE and item["agent"] == item["executor"] == "manual"
                            for item in batch))
        expected = (original.replace(b"raci\xc3\xb3n  ", b"raci\xc3\xb3n (forja: T1-2)  ")
                    .replace(b"cuidado", b"cuidado (forja: T4-1)"))
        self.assertEqual(self.path.read_bytes(), expected)
        repeated, _ = self.call("plan", "demo", "--base-sha", BASE, "--write")
        self.assertEqual(json.loads(repeated), [])
        self.assertEqual(self.path.read_bytes(), expected)

        handoff = self.root / "activa.md"
        handoff.write_text("Misión sintética", encoding="utf-8")
        init_mission(self.db, "demo", {
            "base_sha": BASE, "project_root": str(self.root), "scope_root": ".",
            "handoff_path": "activa.md",
        })
        add_tasks(self.db, "demo", batch)
        with sqlite3.connect(self.db) as conn:
            ids = [row[0] for row in conn.execute("SELECT id FROM task ORDER BY seq")]
        conn.close()
        self.assertEqual(ids, ["T1-2", "T4-1"])

    def test_plan_protects_existing_output_and_reports_an_empty_retry(self):
        self.path.write_bytes(b"- [ ] nueva")
        output = self.base / "lote.json"
        output.write_bytes(b"lote previo")
        _, error = self.call("plan", "demo", "--base-sha", BASE, "--write", "--output", output, code=3)
        self.assertIn("--force", error)
        self.assertEqual(output.read_bytes(), b"lote previo")
        self.assertEqual(self.path.read_bytes(), b"- [ ] nueva")
        self.call("plan", "demo", "--base-sha", BASE, "--write", "--output", output, "--force")
        batch = output.read_bytes()
        self.assertEqual(json.loads(batch)[0]["id"], "T1-1")
        new_output = self.base / "nuevo.json"
        for destination, flags in ((output, ()), (output, ("--force",)), (new_output, ())):
            _, message = self.call("plan", "demo", "--base-sha", BASE, "--write", "--output", destination, *flags)
            self.assertIn("No hay tareas nuevas", message)
        self.assertEqual(output.read_bytes(), batch)
        self.assertFalse(new_output.exists())

    def test_plan_links_inside_comment_before_its_closing_marker(self):
        original = (b"<!--\r\n- [ ] tarea\r\n  sigue  \r\n-->\r\n"
                    b"<!--\n- [ ] cierre en linea <!-- contenido -->\n"
                    b"<!--\n- [ ] cierre alternativo --!>\n")
        self.path.write_bytes(original)
        self.call("plan", "demo", "--base-sha", BASE, "--write")
        self.assertEqual(self.path.read_bytes(), original.replace(b"sigue  ", b"sigue (forja: T1-1)  ")
                         .replace(b"contenido -->", b"contenido (forja: T1-2) -->")
                         .replace(b"alternativo --!>", b"alternativo (forja: T1-3) --!>"))
        self.assertEqual([box.ids for box in TaskFile.read(self.path).checkboxes],
                         [("T1-1",), ("T1-2",), ("T1-3",)])

    def test_plan_and_sync_reject_displaced_links(self):
        for original in (
            b"- [ ] lista (forja: A) texto", b"- [ ] lista (forja: A)\n  continuacion",
            b"- [ ] lista (forja: A) (forja: B)", b"- [ ] lista --> (forja: A)",
            b"<!--\n- [ ] lista\n--> (forja: A)",
        ):
            with self.subTest(original=original):
                self.path.write_bytes(original)
                for args in (("plan", "demo", "--base-sha", BASE), ("sync", "demo")):
                    _, error = self.call(*args, "--write", code=3)
                    self.assertIn("Enlace forja desplazado", error)
                self.assertEqual(self.path.read_bytes(), original)

    def test_plan_validates_sha_and_does_not_replace_tasks_with_output(self):
        original = b"- [ ] manual"
        self.path.write_bytes(original)
        self.call("plan", "demo", "--base-sha", "abc", "--write", code=3)
        self.call("plan", "demo", "--base-sha", BASE, "--write", "--output", self.path, code=3)
        self.assertEqual(self.path.read_bytes(), original)

    def test_plan_uses_enclosing_git_worktree_from_a_subdirectory(self):
        original = b"- [ ] desde subdirectorio"
        self.path.write_bytes(original)
        (self.root / ".git").write_text("gitdir: temporal\n", encoding="utf-8")
        with patch("forja.change.cli.Path.cwd", return_value=self.path.parent), redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["change", "plan", "demo", "--base-sha", BASE]), 0)
        self.assertEqual(json.loads(out.getvalue())[0]["id"], "T1-1")
