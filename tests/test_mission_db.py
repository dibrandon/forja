from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

from forja.mission import MissionError
from forja.mission.db import (
    APPLICATION_ID,
    MIGRATIONS,
    init_mission,
    mission_path,
    open_mission,
    private_directory,
    read_mission,
)
from forja.mission.plan import add_tasks


BASE_SHA = "1" * 40


class MissionFixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.project = self.root / "proyecto"
        self.project.mkdir()
        (self.project / "handoff.md").write_text("# Misión activa", encoding="utf-8")
        self.db = self.root / "datos #1" / "mision.sqlite3"
        self.manifest = {
            "project_root": str(self.project),
            "scope_root": ".",
            "handoff_path": "handoff.md",
            "base_sha": BASE_SHA,
            "quota_policy": {"codex": {"weekly": 30}},
        }

    def init(self):
        init_mission(self.db, "mision-1", self.manifest)

    def symlink(self, link, target, *, directory=False):
        try:
            link.symlink_to(target, target_is_directory=directory)
        except NotImplementedError:
            self.skipTest("El sistema no admite enlaces simbólicos")
        except OSError as exc:
            if getattr(exc, "winerror", None) not in (5, 1314):
                raise
            self.skipTest("El entorno Windows no concede permiso para crear enlaces simbólicos")


class MissionDatabaseTest(MissionFixture):
    def test_invalid_quota_policy_leaves_no_database_and_allows_corrected_init(self):
        for policy in ({"codex": {"weekly": 101}}, {"claude": {"stale_after_minutes": True}},
                       {"desconocido": {}}):
            with self.subTest(policy=policy):
                with self.assertRaisesRegex(MissionError, "cuota|semanal|stale_after_minutes"):
                    init_mission(self.db, "mision-1", self.manifest | {"quota_policy": policy})
                self.assertFalse(self.db.parent.exists())
        self.init()
        self.assertTrue(self.db.is_file())

    def test_default_and_explicit_paths(self):
        with patch.dict(os.environ, {"FORJA_HOME": str(self.root / "forja")}):
            default = mission_path("mision-1")
        self.assertEqual(default, self.root / "forja" / "missions" / "mision-1" / "mission.sqlite3")
        self.assertFalse(default.parent.exists())
        self.assertEqual(mission_path("mision-1", self.db), self.db)
        self.assertEqual(private_directory(self.db), self.db.with_name(self.db.name + ".private"))
        with self.assertRaises(MissionError):
            mission_path("../otra", self.db)
        with self.assertRaises(MissionError):
            mission_path("mision-1", r"\\servidor\compartido\mision.sqlite3")

    def test_reading_absent_database_creates_nothing(self):
        for write in (False, True):
            with self.subTest(write=write), self.assertRaises(FileNotFoundError):
                with open_mission(self.db, "mision-1", write=write):
                    self.fail("Se abrió una base ausente")
            self.assertFalse(self.db.parent.exists())

    def test_reopen_and_reinitialize_preserve_identity_and_data(self):
        self.init()
        with open_mission(self.db, "mision-1", write=True) as conn:
            conn.execute("UPDATE mission SET paused = 1")
        before = self.db.read_bytes()
        self.init()
        with open_mission(self.db, "mision-1") as conn:
            row = read_mission(conn)
            self.assertEqual(row["id"], "mision-1")
            self.assertEqual(row["project_root"], str(self.project))
            self.assertEqual(row["scope_root"], str(self.project))
            self.assertEqual(row["handoff_path"], str(self.project / "handoff.md"))
            self.assertEqual(row["base_sha"], BASE_SHA)
            self.assertEqual(row["max_parallel"], 1)
            self.assertEqual(row["quota_policy_json"], '{"codex": {"weekly": 30}}')
            self.assertEqual(row["paused"], 1)
            self.assertEqual(conn.execute("PRAGMA application_id").fetchone()[0], APPLICATION_ID)
            for pragma in ("foreign_keys", "recursive_triggers"):
                self.assertEqual(conn.execute("PRAGMA " + pragma).fetchone()[0], 1)
            with self.assertRaises(sqlite3.OperationalError):
                conn.execute("UPDATE mission SET paused = 0")
        self.assertEqual(self.db.read_bytes(), before)
        self.assertEqual(list(self.db.parent.iterdir()), [self.db])

    def test_wrong_identity_or_manifest_preserves_data(self):
        self.init()
        before = self.db.read_bytes()
        for write in (False, True):
            with self.subTest(write=write), self.assertRaisesRegex(MissionError, "ID solicitado"):
                with open_mission(self.db, "otra", write=write):
                    self.fail("Se aceptó el ID de otra misión")
        other_scope = self.project / "otra"
        other_scope.mkdir()
        for override in ({"scope_root": str(other_scope)}, {"max_parallel": 2}, {"base_sha": "2" * 40}):
            with self.subTest(override=override), self.assertRaisesRegex(MissionError, "manifiesto"):
                init_mission(self.db, "mision-1", self.manifest | override)
        self.assertEqual(self.db.read_bytes(), before)

    def test_rejects_database_in_git_worktree(self):
        (self.project / ".git").write_text("gitdir: /ruta/sintetica", encoding="utf-8")
        target = self.project / "datos" / "mision.sqlite3"
        with self.assertRaisesRegex(MissionError, "fuera de un árbol de Git"):
            init_mission(target, "mision-1", self.manifest)
        self.assertFalse(target.parent.exists())

    def test_accepts_explicit_write_scope_in_another_local_directory(self):
        separate = self.root / "alcance"
        separate.mkdir()
        init_mission(self.db, "mision-1", self.manifest | {"scope_root": str(separate)})
        with open_mission(self.db, "mision-1") as conn:
            row = read_mission(conn)
            self.assertEqual(row["scope_root"], str(separate))
            self.assertEqual(row["handoff_path"], str(self.project / "handoff.md"))

    def test_rejects_hard_link_to_database(self):
        self.init()
        alias = self.root / "alias.sqlite3"
        try:
            os.link(self.db, alias)
        except OSError as exc:
            if getattr(exc, "winerror", None) not in (5, 50, 1314):
                raise
            self.skipTest("El entorno Windows no concede permiso para crear enlaces duros")
        for path in (self.db, alias):
            with self.subTest(path=path), self.assertRaisesRegex(MissionError, "enlaces duros"):
                mission_path("mision-1", path)

    def test_rejects_non_unique_inode_with_injected_file_metadata(self):
        self.init()
        info = self.db.stat()
        with patch.object(Path, "stat", return_value=os.stat_result((*info[:3], 2, *info[4:]))):
            with self.assertRaisesRegex(MissionError, "enlaces duros"):
                mission_path("mision-1", self.db)

    def test_rejects_handoff_symlink_outside_project(self):
        other = self.root / "otro.md"
        other.write_text("# Otra misión", encoding="utf-8")
        self.symlink(self.project / "enlace.md", other)
        with self.assertRaisesRegex(MissionError, "fuera del alcance"):
            init_mission(self.db, "mision-1", self.manifest | {"handoff_path": "enlace.md"})
        self.assertFalse(self.db.parent.exists())

    def test_rejects_foreign_or_future_sqlite_without_changes(self):
        def verify(message):
            before = self.db.read_bytes()
            for write in (False, True):
                with self.subTest(write=write), self.assertRaisesRegex(MissionError, message):
                    with open_mission(self.db, "mision-1", write=write):
                        self.fail("Se abrió un formato incompatible")
            with self.assertRaisesRegex(MissionError, message):
                self.init()
            self.assertEqual(self.db.read_bytes(), before)

        self.db.parent.mkdir()
        with closing(sqlite3.connect(self.db)) as conn:
            conn.execute("CREATE TABLE ajena (payload TEXT)")
        verify("no tiene formato")
        self.db.unlink()
        self.init()
        with closing(sqlite3.connect(self.db)) as conn:
            conn.execute("PRAGMA user_version = 999")
        verify("Versión de esquema no compatible")

    def test_initialization_rolls_back_schema_and_version_on_failure(self):
        def fail(conn):
            MIGRATIONS[0](conn)
            conn.execute("""CREATE TRIGGER reject_identity BEFORE INSERT ON mission
                            BEGIN SELECT RAISE(ABORT, 'identidad fallida'); END""")

        with patch("forja.mission.db.MIGRATIONS", (fail,)):
            with self.assertRaisesRegex(sqlite3.IntegrityError, "identidad fallida"):
                self.init()
        with closing(sqlite3.connect(self.db)) as conn:
            self.assertEqual(conn.execute("PRAGMA application_id").fetchone()[0], 0)
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 0)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM sqlite_schema").fetchone()[0], 0)
        self.init()

    def test_migration_backs_up_versions_and_rolls_back_ddl_and_data(self):
        self.init()
        current = len(MIGRATIONS)
        before = self.db.read_bytes()

        def migrate(conn):
            conn.execute("CREATE TABLE extra (value INTEGER)")
            conn.execute("INSERT INTO extra VALUES (9)")

        def fail(conn):
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], current + 1)
            conn.execute("UPDATE mission SET paused = 1")
            raise RuntimeError("migración inyectada")

        with patch("forja.mission.db.MIGRATIONS", (*MIGRATIONS, migrate, fail)):
            with self.assertRaisesRegex(MissionError, "requiere una migración"):
                with open_mission(self.db, "mision-1"):
                    self.fail("Se abrió una versión anterior para consultar")
            self.assertEqual(list(self.db.parent.iterdir()), [self.db])
            with self.assertRaisesRegex(RuntimeError, "migración inyectada"):
                with open_mission(self.db, "mision-1", write=True):
                    self.fail("La migración fallida abrió la base")
        self.assertEqual(self.db.read_bytes(), before)
        with open_mission(self.db, "mision-1") as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], current)
            self.assertEqual(read_mission(conn)["paused"], 0)
            self.assertIsNone(conn.execute("SELECT 1 FROM sqlite_schema WHERE name='extra'").fetchone())
        with patch("forja.mission.db.MIGRATIONS", (*MIGRATIONS, migrate)):
            for _ in range(2):
                with open_mission(self.db, "mision-1", write=True) as conn:
                    self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], current + 1)
                    self.assertEqual([row[0] for row in conn.execute("SELECT value FROM extra")], [9])
                    self.assertEqual(read_mission(conn)["base_sha"], BASE_SHA)
        backups = list(self.db.parent.glob(f"mision.sqlite3.v{current}-*.sqlite3"))
        self.assertEqual(len(backups), 2)
        for backup in backups:
            with open_mission(backup, "mision-1") as conn:
                self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], current)
                self.assertEqual(read_mission(conn)["base_sha"], BASE_SHA)


    def test_v1_base_migrates_to_claude_executor_and_keeps_its_data(self):
        with patch("forja.mission.db.MIGRATIONS", MIGRATIONS[:1]):
            self.init()
            with open_mission(self.db, "mision-1", write=True) as conn:
                conn.execute(
                    """INSERT INTO task (id, block_id, base_sha, agent, executor, state, idempotent,
                       max_attempts, config_json) VALUES ('T', 'B', ?, 'claude', 'manual', 'pending', 0, 1, '{}')""",
                    (BASE_SHA,),
                )
                with self.assertRaises(sqlite3.IntegrityError):
                    conn.execute(
                        """INSERT INTO task (id, block_id, base_sha, agent, executor, state, idempotent,
                           max_attempts, config_json) VALUES ('C', 'B', ?, 'claude', 'claude', 'pending', 0, 1, '{}')""",
                        (BASE_SHA,),
                    )
        with open_mission(self.db, "mision-1", write=True) as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 2)
            self.assertEqual([row[0] for row in conn.execute("PRAGMA integrity_check")], ["ok"])
            self.assertEqual(conn.execute("SELECT agent, executor FROM task").fetchone()[:], ("claude", "manual"))
            conn.execute(
                """INSERT INTO task (id, block_id, base_sha, agent, executor, state, idempotent,
                   max_attempts, config_json) VALUES ('C', 'B', ?, 'claude', 'claude', 'pending', 0, 1, '{}')""",
                (BASE_SHA,),
            )
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute(
                    """INSERT INTO task (id, block_id, base_sha, agent, executor, state, idempotent,
                       max_attempts, config_json) VALUES ('X', 'B', ?, 'codex', 'claude', 'pending', 0, 1, '{}')""",
                    (BASE_SHA,),
                )
        self.assertEqual(len(list(self.db.parent.glob("mision.sqlite3.v1-*.sqlite3"))), 1)


class MissionPlanTest(MissionFixture):
    def test_rejects_all_as_codex_task_id_without_rejecting_other_executors(self):
        self.init()
        codex = {"id": "all", "block_id": "P", "base_sha": BASE_SHA, "agent": "codex",
                 "executor": "codex", "config": {"cwd": ".", "write_root": ".", "timeout": 1,
                                                  "executable": sys.executable, "model": "fixture",
                                                  "effort": "low", "brief": "fixture.md"}}
        (self.project / "fixture.md").touch()
        with self.assertRaisesRegex(MissionError, "all.*reservado"):
            add_tasks(self.db, "mision-1", [codex])
        add_tasks(self.db, "mision-1", [codex | {"agent": "claude", "executor": "manual", "config": {}}])

    def setUp(self):
        super().setUp()
        self.init()
        self.work = self.project / "trabajo"
        self.work.mkdir()

    def task(self, task_id, **overrides):
        return {
            "id": task_id, "block_id": "C1", "base_sha": BASE_SHA,
            "agent": "claude", "executor": "manual",
        } | overrides

    def shell(self, task_id, **overrides):
        config = {
            "cwd": "trabajo",
            "write_root": "trabajo",
            "timeout": 5,
            "argv": [sys.executable, "-c", "", "a & b"],
            "outputs": [{"kind": "informe", "path": "trabajo/salida.txt"}],
        } | overrides
        return self.task(task_id, agent="shell", executor="shell", config=config)

    def add(self, *tasks):
        add_tasks(self.db, "mision-1", list(tasks))

    def test_persists_combined_dag_priority_and_order(self):
        self.add(self.task("A", priority=-10))
        self.add(self.shell("C") | {"depends_on": ["B", "A"], "priority": 20},
                 self.task("B", priority=20))
        with open_mission(self.db, "mision-1") as conn:
            tasks = conn.execute("SELECT * FROM task ORDER BY priority DESC, seq").fetchall()
            self.assertEqual([(t["id"], t["priority"], t["seq"]) for t in tasks],
                             [("C", 20, 2), ("B", 20, 3), ("A", -10, 1)])
            self.assertEqual(
                (tasks[0]["block_id"], tasks[0]["base_sha"], tasks[0]["agent"], tasks[0]["state"]),
                ("C1", BASE_SHA, "shell", "pending"),
            )
            config = json.loads(tasks[0]["config_json"])
            self.assertEqual(config["argv"], [str(Path(sys.executable).resolve()), "-c", "", "a & b"])
            self.assertEqual(config["cwd"], str(self.work))
            self.assertEqual(config["write_root"], str(self.work))
            self.assertEqual(config["outputs"], [{"kind": "informe", "path": "trabajo/salida.txt"}])
            edges = conn.execute("SELECT * FROM dependency ORDER BY task_id, prerequisite_id").fetchall()
            self.assertEqual([tuple(edge) for edge in edges], [("C", "A"), ("C", "B")])
            events = conn.execute("SELECT seq, kind, task_id, data_json FROM event ORDER BY seq").fetchall()
            self.assertEqual([tuple(event)[:3] for event in events],
                             [(1, "task_added", "A"), (2, "task_added", "C"), (3, "task_added", "B")])
            self.assertEqual(json.loads(events[1]["data_json"]), {"depends_on": ["B", "A"]})

    def test_rejects_invalid_graphs_without_changes(self):
        self.add(self.task("A"))
        before = self.db.read_bytes()
        cases = [
            ("predecesora inexistente", [self.task("B", depends_on=["absent"])]),
            ("ID de tarea repetido", [self.task("B"), self.task("B")]),
            ("ID de tarea repetido", [self.task("B"), self.task("A")]),
            ("predecesora repetida", [self.task("B", depends_on=["A", "A"])]),
            ("Ciclo de precedencias", [self.task("B", depends_on=["C"]), self.task("C", depends_on=["B"])]),
            ("Ciclo de precedencias", [self.task("B", depends_on=["B"])]),
        ]
        for error, batch in cases:
            with self.subTest(error=error, batch=batch), self.assertRaisesRegex(MissionError, error):
                self.add(*batch)
            self.assertEqual(self.db.read_bytes(), before)

    def test_rejects_invalid_paths_without_registering_the_batch(self):
        before = self.db.read_bytes()
        outside = self.root / "otro"
        outside.mkdir()
        cases = [
            ("fuera del alcance", self.shell("S", cwd=str(outside))),
            ("dentro de write_root", self.shell("S", cwd=".")),
            ("fuera de la raíz de escritura", self.shell("S", outputs=[{"kind": "informe", "path": "salida"}])),
        ]
        for error, task in cases:
            with self.subTest(error=error), self.assertRaisesRegex(MissionError, error):
                self.add(self.task("A"), task)
            self.assertEqual(self.db.read_bytes(), before)

    def test_rejects_actual_link_outside_task_scope(self):
        outside = self.root / "otro"
        outside.mkdir()
        self.symlink(self.work / "enlace", outside, directory=True)
        with self.assertRaisesRegex(MissionError, "fuera del alcance"):
            self.add(self.task("A"), self.shell("S", cwd="trabajo/enlace"))
        with open_mission(self.db, "mision-1") as conn:
            self.assertIsNone(conn.execute("SELECT 1 FROM task").fetchone())

    def test_rejects_link_escape_with_injected_resolution(self):
        outside = self.root / "otro"
        outside.mkdir()
        link = self.work / "enlace"
        resolve = Path.resolve

        def redirected(path, *args, **kwargs):
            return outside if path == link else resolve(path, *args, **kwargs)

        before = self.db.read_bytes()
        with patch.object(Path, "resolve", redirected):
            with self.assertRaisesRegex(MissionError, "fuera del alcance"):
                self.add(self.task("A"), self.shell("S", cwd="trabajo/enlace"))
        self.assertEqual(self.db.read_bytes(), before)

    def test_codex_profile_requires_model_and_effort_to_register(self):
        brief = self.work / "brief.md"
        brief.write_text("Encargo sintético", encoding="utf-8")
        config = {
            "cwd": "trabajo", "write_root": "trabajo", "timeout": 1,
            "executable": sys.executable, "brief": str(brief), "model": "sintetico", "effort": "high",
        }
        for key in ("model", "effort"):
            invalid = config.copy()
            del invalid[key]
            with self.subTest(key=key), self.assertRaisesRegex(MissionError, "configuración inválidos"):
                self.add(self.task("C", agent="codex", executor="codex", config=invalid))
        self.add(self.task("C", agent="codex", executor="codex", config=config))
        with open_mission(self.db, "mision-1") as conn:
            saved = json.loads(conn.execute("SELECT config_json FROM task WHERE id = 'C'").fetchone()[0])
            self.assertEqual(saved["brief"], "trabajo/brief.md")
            self.assertEqual(saved["model"], "sintetico")
            self.assertEqual(saved["effort"], "high")

    def test_sql_failure_rolls_back_tasks_edges_and_events(self):
        self.add(self.task("A"))
        with open_mission(self.db, "mision-1", write=True) as conn:
            conn.execute("""CREATE TRIGGER reject_event BEFORE INSERT ON event
                            WHEN NEW.task_id = 'C'
                            BEGIN SELECT RAISE(ABORT, 'fallo de escritura'); END""")
        before = self.db.read_bytes()
        with self.assertRaisesRegex(sqlite3.IntegrityError, "fallo de escritura"):
            self.add(self.task("B", depends_on=["A"]), self.task("C", depends_on=["B"]))
        self.assertEqual(self.db.read_bytes(), before)
        with open_mission(self.db, "mision-1") as conn:
            self.assertEqual([r[0] for r in conn.execute("SELECT id FROM task")], ["A"])
            self.assertEqual([r[0] for r in conn.execute("SELECT task_id FROM event")], ["A"])
            self.assertIsNone(conn.execute("SELECT 1 FROM dependency").fetchone())

    def test_invalid_batch_also_rolls_back_pending_migration(self):
        def migrate(conn):
            conn.execute("CREATE TABLE extra (value INTEGER)")

        before = self.db.read_bytes()
        with patch("forja.mission.db.MIGRATIONS", (*MIGRATIONS, migrate)):
            with self.assertRaisesRegex(MissionError, "predecesora inexistente"):
                self.add(self.task("A", depends_on=["ausente"]))
        self.assertEqual(self.db.read_bytes(), before)
