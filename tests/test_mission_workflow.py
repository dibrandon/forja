"""V.1. CLI y SQLite reales con los límites de proceso y cuota sustituidos."""

import ast
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from datetime import datetime
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier, Event
from time import monotonic
import unittest
from unittest.mock import ANY, patch

from forja.cli import main
from forja.mission import codex, process
from forja.mission.state import Outcome
from forja.mission.store import MissionStore
from tests.fixtures import mission_validation as case


ROOT = Path(__file__).resolve().parents[1]
ID = "validacion-v1"
QUALIFIED = process.Qualification(process.METHOD, "sintético", True, "fixture")
USAGE = b'{"type":"turn.completed","usage":{"input_tokens":13,"cached_input_tokens":5,"output_tokens":3}}\n'
OK = process.ProcessResult("exited", True, "fixture", 0)
QUOTA = {
    "code": 0, "reason": "fixture",
    "observation": {
        "provider": "codex", "source": "fixture", "observed_at": "2026-12-11T00:00:00+00:00",
        "freshness": "fresh", "windows": [{"id": "weekly", "remaining_percent": 60}],
    },
}
LEGACY = "central-agentes-lab"


class LegacyAccess(AssertionError):
    pass


def legacy(value):
    if isinstance(value, bytes):
        value = os.fsdecode(value)
    if isinstance(value, (str, Path)):
        return LEGACY in str(value).casefold()
    if isinstance(value, (list, tuple)):
        return any(map(legacy, value))
    return False


class LegacyGuard:
    """Observa intentos Python incluso cuando la apertura o ejecución habría fallado."""

    active = False
    aliases = ()

    @classmethod
    def audit(cls, event, args):
        if not cls.active:
            return
        if event == "import":
            # Nombre, ruta del módulo (si existe) y rutas de búsqueda.
            paths = args[:3]
        elif event in {"subprocess.Popen", "_winapi.CreateProcess", "os.exec", "os.spawn",
                       "os.posix_spawn", "os.system", "os.startfile", "os.startfile/2"}:
            paths = args[:3]  # Se excluye el entorno.
        elif event in {"open", "os.listdir", "os.scandir", "os.chdir", "ctypes.dlopen", "sqlite3.connect"}:
            paths = args[:1]
        else:
            return
        if (legacy(paths) or any(cls.alias_in(paths, alias) for alias in cls.aliases)
                or cls.resolved_legacy(paths)):
            raise LegacyAccess(f"Acceso a DW Forge detectado por {event}")

    @classmethod
    def alias_in(cls, value, alias):
        if isinstance(value, (list, tuple)):
            return any(cls.alias_in(item, alias) for item in value)
        if isinstance(value, (str, bytes, Path)):
            return alias in os.fsdecode(value).replace("\\", "/").casefold()
        return False

    @classmethod
    def resolved_legacy(cls, value):
        if isinstance(value, (list, tuple)):
            return any(map(cls.resolved_legacy, value))
        if isinstance(value, (str, bytes, Path)):
            path = os.fsdecode(value)
            if os.path.isabs(path) and "\0" not in path:
                try:
                    return legacy(os.path.realpath(path))
                except OSError:
                    return False
        return False


sys.addaudithook(LegacyGuard.audit)


@contextmanager
def guard(*aliases):
    LegacyGuard.aliases = tuple(Path(alias).as_posix().casefold() for alias in aliases)
    LegacyGuard.active = True
    try:
        yield
    finally:
        LegacyGuard.active = False
        LegacyGuard.aliases = ()


def profile(config, scope):
    executable = Path(config["executable"])
    info = executable.stat()
    return codex.CodexQualification(
        executable, "codex-cli 0.166.0",
        (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns),
    )


def orphan(db, marker):
    def execute(command, receipt, qualification):
        marker_path = Path(marker)
        case.json_file(marker_path.with_suffix(".tmp"), {"receipt": receipt}).rename(marker_path)
        Event().wait(40)
        return OK

    with guard(), patch.object(process, "qualify", return_value=QUALIFIED), patch.object(
        process, "execute", side_effect=execute
    ):
        return main(["mission", "--db", db, "run", ID])


class MissionWorkflowTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="forja-v1-")
        self.addCleanup(temporary.cleanup)
        self.out = Path(temporary.name).resolve()
        self.project = self.out / "proyecto"
        self.project.mkdir()
        self.db = self.out / "mission.sqlite3"
        self.store = MissionStore(self.db, ID)
        scope_guard = guard()
        scope_guard.__enter__()
        self.addCleanup(scope_guard.__exit__, None, None, None)
        path = os.pathsep.join(part for part in os.environ.get("PATH", "").split(os.pathsep) if not legacy(part))
        clean_path = patch.dict(os.environ, {"PATH": path})
        clean_path.start()
        self.addCleanup(clean_path.stop)
        self.base = case.freeze_corpus(self.project)
        self.qualify = self.start_patch(process, "qualify", return_value=QUALIFIED)
        self.start_patch(codex, "qualify", side_effect=profile)
        self.observe = self.start_patch("forja.mission.quota.admit", return_value=QUOTA)
        self.execute = self.start_patch(process, "execute", side_effect=self.synthetic)
        self.launches = []
        self.t_attempts = 0

    def start_patch(self, target, attribute=None, **options):
        patcher = patch(target, **options) if attribute is None else patch.object(target, attribute, **options)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def cli(self, command, *args, code=0):
        output, error = StringIO(), StringIO()
        with redirect_stdout(output), redirect_stderr(error):
            result = main(["mission", "--db", str(self.db), command, ID, *map(str, args)])
        self.assertEqual(result, code, (command, args, output.getvalue(), error.getvalue()))
        return output.getvalue(), error.getvalue()

    def initialize(self, tasks=None, parallel=2):
        manifest = case.json_file(self.out / "mission.json", case.manifest(self.project, self.base, parallel))
        self.cli("init", "--manifest", manifest)
        self.cli("init", "--manifest", manifest)
        tasks = case.plan(self.base, case.EXECUTABLE, Path(case.__file__)) if tasks is None else tasks
        self.add(tasks)
        return tasks

    def add(self, tasks, *, code=0):
        return self.cli("add", "--file", case.json_file(self.out / "tasks.json", tasks), code=code)

    def rows(self, query, parameters=()):
        with self.store.read() as conn:
            return [dict(row) for row in conn.execute(query, parameters)]

    def status(self):
        return json.loads(self.cli("status", "--json")[0])

    def states(self):
        return {row["id"]: row["state"] for row in self.status()["tasks"]}

    def handoff(self, task_id):
        return json.loads(self.cli("handoff", task_id)[0])

    def synthetic(self, command, receipt, qualification):
        task_id = command.cwd.name.upper()
        self.launches.append(task_id)
        self.assertTrue(Path(receipt).is_file())
        self.assertEqual(qualification, QUALIFIED)
        if task_id == "T":
            self.t_attempts += 1
            if self.t_attempts == 1:
                return process.ProcessResult("exited", True, "fallo inyectado", 23)
        if task_id in ("T", "R"):
            (self.project / case.OUTPUTS[task_id]).write_text("recuperado", encoding="utf-8")
        else:
            try:
                case.synthetic_result(self.project, task_id)
            except ValueError as exc:
                return process.ProcessResult("exited", True, str(exc), 17)
        if command.stdin:
            self.assertIn("features.multi_agent=false", command.argv)
            self.assertEqual(command.timeout, 180)
            return process.ProcessResult("exited", True, "fixture", 0, USAGE)
        return OK

    def assert_references(self, task_id, producers):
        handoff = self.handoff(task_id)
        self.assertEqual(handoff["schema"], "forja.mission-handoff/1")
        self.assertEqual(handoff["missing_outputs"], [])
        self.assertEqual({ref["task_id"] for ref in handoff["references"]}, set(producers))
        for ref in handoff["references"]:
            producer = ref["task_id"]
            self.assertEqual(ref["path"], case.OUTPUTS[producer])
            self.assertEqual(ref["sha256"], case.digest(self.project / ref["path"]))
            self.assertEqual(ref["base_sha"], self.base)
            self.assertEqual(ref["authority"], "forja:operador" if producer == "M" else "forja:runner:codex")
            self.assertEqual(ref["status"], "current")
        return handoff

    def test_cli_mission_registration_plan_parallel_handoff_validation_and_report(self):
        # §9.1–4, 6–9, 13–16. El mismo DAG y corpus que V.2.
        tasks = self.initialize()
        mission, = self.rows("SELECT * FROM mission")
        self.assertEqual((mission["id"], mission["scope_root"], mission["base_sha"], mission["max_parallel"]),
                         (ID, str(self.project), self.base, 2))
        self.assertEqual(json.loads(mission["quota_policy_json"]), case.POLICY)
        status = self.status()
        self.assertEqual([(t["id"], t["agent"], t["executor"]) for t in status["tasks"]],
                         [(t["id"], t["agent"], t["executor"]) for t in tasks])
        self.assertEqual(self.rows("SELECT * FROM dependency ORDER BY task_id, prerequisite_id"),
                         [{"task_id": child, "prerequisite_id": parent}
                          for child, parent in (("C", "M"), ("M", "A"), ("M", "B"), ("R", "T"), ("W", "C"))])
        bad = [case.task("X", self.base, "manual", {}, depends=("Y",)),
               case.task("Y", self.base, "manual", {}, depends=("X",))]
        self.assertIn("Ciclo", self.add(bad, code=2)[1])
        # El ETA incluye el tiempo transcurrido; el resto del estado no cambia.
        after = self.status()
        self.assertEqual(after.pop("eta")["total"], status.pop("eta")["total"])
        self.assertEqual(after, status)
        self.cli("complete", "M", code=2)
        self.cli("run", code=3)
        self.assertEqual(self.launches, ["T", "T", "R"])
        self.assertEqual(self.rows("SELECT state, exit_code FROM attempt WHERE task_id='T' ORDER BY number"),
                         [{"state": "failed", "exit_code": 23}, {"state": "completed", "exit_code": 0}])
        self.observe.assert_not_called()

        barrier = Barrier(2, timeout=10)
        times = {}

        def execute(command, receipt, qualification):
            task_id = command.cwd.name.upper()
            started = monotonic()
            if task_id in "AB":
                barrier.wait()
            if task_id == "C":
                handoff = json.loads(command.stdin.split(b"<forja_handoff>\n", 1)[1].split(b"\n</forja_handoff>")[0])
                self.assertEqual(handoff["references"], context["references"])
                self.assertEqual(handoff["schema"], context["schema"])
            result = self.synthetic(command, receipt, qualification)
            times[task_id] = (started, monotonic())
            return result

        self.execute.side_effect = execute
        self.cli("run", "--allow-codex", "all", code=3)
        self.assertLess(max(times["A"][0], times["B"][0]), min(times["A"][1], times["B"][1]))
        self.assertEqual(self.states()["M"], "pending")
        self.assert_references("M", "AB")
        case.reconcile(self.project)
        self.cli("complete", "M", "--evidence", case.OUTPUTS["M"])
        context = self.assert_references("C", "M")
        self.cli("run", "--allow-codex", "all")
        self.assertEqual(set(self.states().values()), {"completed"})
        self.assert_references("W", "C")
        self.assertFalse(any(self.project.rglob("intruso.txt")))
        validated = case.read_output(self.project, "W")
        self.assertEqual(validated["sha256_sintesis"], case.digest(self.project / case.OUTPUTS["C"]))

        attempts = self.rows("SELECT * FROM attempt WHERE state='completed'")
        ranges = {row["task_id"]: tuple(datetime.fromisoformat(row[key]) for key in ("started_at", "finished_at"))
                  for row in attempts}
        self.assertLess(max(ranges["A"][0], ranges["B"][0]), min(ranges["A"][1], ranges["B"][1]))
        for predecessor, consumer in (("A", "M"), ("B", "M"), ("M", "C"), ("C", "W")):
            self.assertLessEqual(ranges[predecessor][1], ranges[consumer][0])
        events = {row["task_id"]: row["seq"] for row in self.rows(
            "SELECT task_id, seq FROM event WHERE kind='task_completed'")}
        self.assertLess(max(events["A"], events["B"]), events["M"])
        self.assertLess(events["M"], events["C"])
        self.assertLess(events["C"], events["W"])
        bindings = self.rows(
            "SELECT consumer.task_id AS consumer, producer.task_id AS producer FROM attempt_input i "
            "JOIN evidence e ON e.id=i.evidence_id JOIN attempt producer ON producer.id=e.attempt_id "
            "JOIN attempt consumer ON consumer.id=i.attempt_id ORDER BY consumer, producer"
        )
        self.assertEqual([(row["consumer"], row["producer"]) for row in bindings],
                         [("C", "M"), ("M", "A"), ("M", "B"), ("R", "T"), ("W", "C")])
        private = self.out / "mission.sqlite3.private"
        for row in attempts:
            if row["task_id"] in "ABC":
                usage = json.loads(row["usage_json"])
                self.assertEqual([usage[key] for key in ("input_tokens", "cached_input_tokens", "output_tokens",
                                                        "reasoning_output_tokens")], [13, 5, 3, None])
                stdout = usage["captures"]["stdout"]
                self.assertEqual((private / stdout["path"]).read_bytes(), USAGE)
                self.assertEqual(stdout["sha256"], case.digest(private / stdout["path"]))
                self.assertEqual(json.loads(row["quota_json"]), QUOTA)
        count = self.observe.call_count
        self.assertEqual(count, 6)
        self.cli("report", "--output", "direccion.md")
        report = (private / "direccion.md").read_text(encoding="utf-8")
        for text in (f"secuencia de eventos {self.status()['event_seq']}", "UTC ", "### W · completed",
                     "Tokens · entrada 13", "razonamiento desconocido", "0 disponible", "MISION.md",
                     validated["sha256_sintesis"]):
            self.assertIn(text, report)
        self.assertEqual(self.observe.call_count, count)

    def test_serial_and_quota_veto_without_claim(self):
        # §9.5–6. Un slot y dos vetos independientes de la entrada de CLI.
        tasks = case.plan(self.base, case.EXECUTABLE, Path(case.__file__))[:2]
        self.initialize(tasks, parallel=1)
        for task_id, code in (("A", 1), ("B", 2)):
            self.observe.return_value = QUOTA | {"code": code, "reason": "veto sintético"}
            self.cli("run", "--allow-codex", task_id, code=2)
            self.assertEqual(self.rows("SELECT * FROM attempt"), [])
            event = self.rows("SELECT data_json FROM event WHERE kind='task_blocked' ORDER BY seq")[-1]
            self.assertEqual(json.loads(event["data_json"])["details"]["code"], code)
            self.qualify.assert_not_called()
            self.execute.assert_not_called()
            self.observe.assert_called_with("codex", case.POLICY, priority=ANY)
            self.observe.return_value = QUOTA
            self.cli("resolve", task_id, "--reason", "Cuota sintética restablecida")

        def execute(command, receipt, qualification):
            self.assertEqual(len(self.rows("SELECT id FROM attempt WHERE state='running'")), 1)
            return self.synthetic(command, receipt, qualification)

        self.execute.side_effect = execute
        self.cli("run", "--allow-codex", "all")
        a, b = self.rows("SELECT task_id, started_at, finished_at FROM attempt ORDER BY started_at")
        self.assertEqual((a["task_id"], b["task_id"]), ("A", "B"))
        self.assertLessEqual(a["finished_at"], b["started_at"])

    def test_stale_reference_blocks_another_ready_task_and_restored_input_resolves(self):
        # §9.10. Bloqueo global incluso con otro trabajo elegible.
        tasks = {item["id"]: item for item in case.plan(self.base, case.EXECUTABLE, Path(case.__file__))}
        tasks["M"]["depends_on"] = []
        tasks["C"]["priority"] = 100
        self.initialize([tasks[key] for key in "MCT"], parallel=1)
        decision = case.json_file(self.project / case.OUTPUTS["M"], case.DECISION)
        original = decision.read_bytes()
        self.cli("complete", "M", "--evidence", case.OUTPUTS["M"])
        decision.write_bytes(b"modificada")
        self.assertEqual(self.handoff("C")["references"][0]["status"], "obsolete")
        self.cli("run", "--allow-codex", "all", code=2)
        self.execute.assert_not_called()
        self.assertEqual(self.states(), {"M": "completed", "C": "blocked", "T": "pending"})
        report, _ = self.cli("report")
        self.assertIn("Causa del bloqueo · evidence", report)
        self.assertIn("obsoleta", report)
        self.cli("resolve", "C", "--reason", "control de evidencia obsoleta", code=2)
        decision.write_bytes(original)
        self.cli("resolve", "C", "--reason", "Se restauraron bytes originales")
        self.cli("run", "--allow-codex", "all")

    def test_pause_drains_t_and_resume_requires_a_new_run(self):
        # §9.11. Pausa persistente observada con el adaptador T activo.
        tasks = case.plan(self.base, case.EXECUTABLE, Path(case.__file__))[-2:]
        self.initialize(tasks)

        def execute(command, receipt, qualification):
            if not self.launches:
                self.assertEqual(self.states()["T"], "running")
                self.cli("pause", "--reason", "T activo")
            return self.synthetic(command, receipt, qualification)

        self.execute.side_effect = execute
        self.cli("run", code=3)
        before = self.rows("SELECT id FROM attempt")
        self.assertTrue(self.status()["paused"])
        self.assertEqual(self.states(), {"T": "pending", "R": "pending"})
        self.cli("run", code=3)
        self.cli("resume", "--reason", "Continuar con un ciclo nuevo")
        self.assertFalse(self.status()["paused"])
        self.assertEqual(self.rows("SELECT id FROM attempt"), before)
        self.cli("run")
        events = [row["kind"] for row in self.rows("SELECT kind FROM event ORDER BY seq")]
        paused, resumed = events.index("mission_paused"), events.index("mission_resumed")
        self.assertNotIn("task_running", events[paused:resumed])
        self.assertEqual(self.launches, ["T", "T", "R"])

    def test_terminal_failure_has_no_third_attempt(self):
        # §9.9. Control agotado.
        self.initialize(case.plan(self.base, case.EXECUTABLE, Path(case.__file__))[-2:])
        self.execute.side_effect = None
        self.execute.return_value = process.ProcessResult("exited", True, "fallo permanente", 23)
        self.cli("run", code=1)
        self.cli("run", code=1)
        self.assertEqual(self.execute.call_count, 2)
        self.assertEqual(self.states(), {"T": "failed", "R": "pending"})

    def test_runner_death_recovers_only_a_proven_idempotent_attempt(self):
        # §9.12. La muerte del runner es real, la acreditación de fin del árbol es sintética.
        for suffix, repeat, ended in (("repetible", True, True), ("efecto", False, True),
                                      ("proceso", True, False)):
            with self.subTest(suffix=suffix):
                self.db = self.out / f"{suffix}.sqlite3"
                self.store = MissionStore(self.db, ID)
                r = case.plan(self.base, case.EXECUTABLE, Path(case.__file__), idempotent=repeat)[-1]
                r["depends_on"] = []
                self.initialize([r])
                marker = self.out / f"{suffix}.json"
                with subprocess.Popen([case.EXECUTABLE, "-B", "-X", "utf8", "-m", "tests.test_mission_workflow",
                                       "--orphan", str(self.db), str(marker)], cwd=ROOT) as runner:
                    try:
                        case.wait_for(marker, timeout=15)
                        original, = self.rows("SELECT * FROM attempt")
                        self.assertEqual(original["state"], "running")
                        self.assertEqual(original["process_receipt"], json.loads(marker.read_bytes())["receipt"])
                    finally:
                        runner.kill()
                        runner.wait(timeout=10)
                self.assertNotEqual(runner.returncode, 0)

                def proof(attempt):
                    self.assertEqual(attempt.id, original["id"])
                    self.assertIsNotNone(runner.poll())
                    return ended

                retry = repeat and ended
                with patch.object(process, "prove_end", side_effect=proof) as observed:
                    self.cli("run", code=0 if retry else 2)
                    observed.assert_called_once()
                attempts = self.rows("SELECT number, state FROM attempt ORDER BY number")
                self.assertEqual(attempts, [{"number": 1, "state": "interrupted"}]
                                 + ([{"number": 2, "state": "completed"}] if retry else []))
                if not retry:
                    self.assertEqual(self.status()["tasks"][0]["block_reason"],
                                     "effect_uncertain" if ended else "process_uncertain")
                self.assertIsNone(self.store.finish(original["id"], original["run_id"], Outcome(True, True, "tardío")))
                self.assertEqual(self.rows("SELECT number, state FROM attempt ORDER BY number"), attempts)

    def test_validator_rejects_an_intact_but_wrong_artifact(self):
        # §9.14. El digest acredita integridad, el contenido incorrecto falla W.
        tasks = {item["id"]: item for item in case.plan(self.base, case.EXECUTABLE, Path(case.__file__))}
        tasks["M"]["depends_on"] = []
        self.initialize([tasks[key] for key in "MCW"])
        case.json_file(self.project / case.OUTPUTS["M"], case.DECISION)
        self.cli("complete", "M", "--evidence", case.OUTPUTS["M"])

        def execute(command, receipt, qualification):
            result = self.synthetic(command, receipt, qualification)
            if command.cwd.name == "c":
                data = case.read_output(self.project, "C")
                case.json_file(self.project / case.OUTPUTS["C"], data | {"vigente": "D-001"})
            return result

        self.execute.side_effect = execute
        self.cli("run", "--allow-codex", "all", code=1)
        self.assertEqual(self.states(), {"M": "completed", "C": "completed", "W": "failed"})
        self.assert_references("W", "C")
        self.assertFalse((self.project / case.OUTPUTS["W"]).exists())

    def test_forja_runtime_code_and_python_boundary_exclude_dw_forge(self):
        # §9.16. Solo se permiten las citas documentales en los módulos.
        for path in (ROOT / "forja").rglob("*.py"):
            tree = ast.parse(path.read_bytes(), filename=str(path))
            for scope in (node for node in ast.walk(tree) if isinstance(
                node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
            )):
                if ast.get_docstring(scope) is not None:
                    scope.body.pop(0)
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant):
                    self.assertFalse(legacy(node.value), (path, node.lineno))
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    self.assertFalse(legacy(ast.unparse(node).replace("_", "-")), (path, node.lineno))

        sentinel = self.out / LEGACY
        with patch.object(LegacyGuard, "active", False):
            sentinel.mkdir()
            (sentinel / "informe.txt").touch()
            (sentinel / "sentinela_forja_v1.py").write_text(
                "raise RuntimeError('No debe importarse')\n", encoding="utf-8"
            )
        for attempted in (sentinel / "informe.txt", sentinel / ".." / LEGACY / "ausente"):
            with self.assertRaisesRegex(LegacyAccess, "open"):
                attempted.read_bytes()
        with self.assertRaisesRegex(LegacyAccess, "Popen"):
            subprocess.run([case.EXECUTABLE, str(sentinel / "sentinela_forja_v1.py")], check=True)
        with patch.object(sys, "path", [str(sentinel), *sys.path]), self.assertRaisesRegex(LegacyAccess, "import"):
            import sentinela_forja_v1  # noqa: F401
        alias = self.out / "ruta-alternativa"
        # La política puede aportar alias conocidos incluso si el host prohíbe crear un enlace.
        with patch.object(LegacyGuard, "aliases", (alias.as_posix().casefold(),)):
            with self.assertRaisesRegex(LegacyAccess, "open"):
                (alias / "informe.txt").read_bytes()


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--orphan":
        raise SystemExit(orphan(*sys.argv[2:]))
    unittest.main()
