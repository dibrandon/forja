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

    def set_states(self, *rows):
        self.db.parent.mkdir(parents=True)
        with sqlite3.connect(self.db) as conn:
            conn.execute("CREATE TABLE task (id TEXT PRIMARY KEY, state TEXT)")
            conn.executemany("INSERT INTO task VALUES (?, ?)", rows)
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
            b"- [ ] Manual (forja: no-es-sufijo) m\xc3\xa1s texto"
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
                         [("T1-2", "S1"), ("T1-3", "S1"), ("T4-1", "S4")])
        self.assertTrue(all(item["base_sha"] == BASE and item["agent"] == item["executor"] == "manual"
                            for item in batch))
        expected = (original.replace(b"raci\xc3\xb3n  ", b"raci\xc3\xb3n (forja: T1-2)  ")
                    .replace(b"cerrar\r", b"cerrar (forja: T1-3)\r")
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
        self.assertEqual(ids, ["T1-2", "T1-3", "T4-1"])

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
