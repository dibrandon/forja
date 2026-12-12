"""forja adopt con repositorios Git temporales, datos sintéticos y OpenSpec simulado (sin red ni npm)."""

from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forja import adopt
from forja.adopt import ForjaInfo, PRESERVED_HEADING, Templates, run_adopt, scan_blocks
from forja.change.openspec import OpenSpecError
from forja.cli import main


INFO = ForjaInfo("v0.6.0", "a" * 40, "12/12/2026")
GENERATED = {
    ".claude/skills/openspec/SKILL.md": b"---\nname: openspec\n---\nRouter generado.\n",
    ".claude/skills/openspec/references/answers.md": b"Respuestas generadas.\n",
    ".claude/skills/openspec-propose/SKILL.md": b"---\nname: openspec-propose\n---\nPropose generado.\n",
    ".agents/skills/openspec/SKILL.md": b"---\nname: openspec\n---\nRouter generado.\n",
    ".agents/skills/openspec/references/answers.md": b"Respuestas generadas.\n",
    ".agents/skills/openspec-propose/SKILL.md": b"---\nname: openspec-propose\n---\nPropose generado.\n",
    ".agents/skills/.openspec-target": b"claude own-files\ncodex\n",
}
INIT_NONE = {
    "openspec/config.yaml": b"schema: spec-driven\n# generado por init\n",
    "openspec/specs/.gitkeep": b"",
    "openspec/changes/archive/.gitkeep": b"",
}
OPENSPEC_PROJECT = {
    "openspec/config.yaml": "schema: spec-driven\ncontext: |\n  Contexto propio del proyecto.\n",
    "openspec/specs/pagos/spec.md": "# pagos\n\n### Requirement: Cobro sintético\nEl sistema SHALL cobrar.\n",
    "openspec/changes/cambio-activo/proposal.md": "## Why\nSintético.\n",
    "openspec/changes/cambio-activo/tasks.md": "## 1. Bloque\n\n- [ ] 1.1 Hacer algo\n- [x] 1.2 Hecho\n",
    "openspec/changes/archive/2026-01-01-viejo/proposal.md": "## Why\nArchivado.\n",
}
OLD_AGENTS_BLOCK = (
    "<!-- forja:start agents · bloque de FORJA: una nueva adopción solo actualiza lo que hay entre estas marcas -->\n"
    "## FORJA y modelo de colaboración\n\n"
    "- Responsable: Persona Sintética.\n"
    "- Reserva de QA de Codex: 15 %.\n"
    "<!-- forja:end agents -->\n"
)
OLD_CLAUDE = ("# CLAUDE.md\n\n<!-- forja:start claude -->\n@AGENTS.md\n\n- Skills de OpenSpec en `.claude/skills/`.\n"
              "- Conector sintético del proyecto.\n<!-- forja:end claude -->\n")
OLD_FORJA = (
    "# FORJA en Demo\n\n| Campo | Valor |\n| --- | --- |\n"
    "| Versión de FORJA | v0.3.0 (`bbbba66`) · rama main · estado adoptada |\n"
    "| Responsable | Persona Sintética |\n\n## Historial\n\n"
    "| Fecha | Versión de FORJA | Agente | Acción | Rama |\n| --- | --- | --- | --- | --- |\n"
    "| 06/12/2026 | v0.3.0 | Claude Code | Adopción inicial | chore/forja-adoption |\n"
)
HANDOFF = ("# HANDOFF · Demo\n\n<!-- forja:start mision-activa -->\n## Misión activa\n\n"
           "- Misión: sintética · origen: encargo de prueba\n- Coordinador vigente: Codex\n"
           "<!-- forja:end mision-activa -->\n\n## Historial\n")


class FakeOpenSpec:
    """Sustituto del adaptador: init escribe lo mismo que la versión fijada según A0."""

    def __init__(self, *, generated=None, extra=None):
        self.calls = []
        self.generated = GENERATED if generated is None else generated
        self.extra = extra or {}

    def run(self, args, *, cwd):
        self.calls.append((list(args), Path(cwd)))
        target = Path(args[-1])
        tools = args[args.index("--tools") + 1]
        files = dict(INIT_NONE)
        if tools == "claude,codex":
            files.update(self.generated)
        else:
            files.update(self.extra)
        for rel, data in files.items():
            path = target.joinpath(*rel.split("/"))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        return subprocess.CompletedProcess(args, 0, "ok", "")

    def tools(self):
        return [args[args.index("--tools") + 1] for args, _ in self.calls]


def git(cwd, *args):
    result = subprocess.run(
        ["git", "-C", str(cwd), "-c", "user.name=Prueba", "-c", "user.email=prueba@example.invalid",
         "-c", "commit.gpgsign=false", *args],
        capture_output=True, encoding="utf-8", errors="replace",
    )
    if result.returncode:
        raise AssertionError(f"git {' '.join(args)}: {result.stderr}")
    return result.stdout


def snapshot(root, prefix=""):
    found = {}
    for current, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in names:
            path = Path(current, name)
            rel = path.relative_to(root).as_posix()
            if rel.startswith(prefix):
                found[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return found


class AdoptCase(unittest.TestCase):
    """Utilidades comunes, sin pruebas propias (la reutiliza la prueba con OpenSpec real)."""

    def setUp(self):
        area = TemporaryDirectory(prefix="forja adopt ", ignore_cleanup_errors=True)
        self.addCleanup(area.cleanup)
        self.base = Path(area.name).resolve()
        self.fake = FakeOpenSpec()
        self.templates = Templates.load()

    def repo(self, files, name="proyecto demo"):
        root = self.base / name
        root.mkdir()
        git(root, "init", "-q")
        git(root, "config", "core.autocrlf", "false")
        git(root, "symbolic-ref", "HEAD", "refs/heads/chore/forja-adoption")
        for rel, data in files.items():
            path = root.joinpath(*rel.split("/"))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        self.commit(root, "base")
        return root

    def commit(self, root, message="adopción"):
        git(root, "add", "-A")
        git(root, "commit", "-q", "--no-verify", "--allow-empty", "-m", message)

    def adopt(self, root, **kwargs):
        kwargs.setdefault("openspec_factory", lambda: self.fake)
        kwargs.setdefault("forja_info", INFO)
        return run_adopt(root, **kwargs)

    def assert_clean(self, root):
        self.assertEqual(git(root, "status", "--porcelain", "--untracked-files=all"), "")

    def read(self, root, rel):
        return root.joinpath(*rel.split("/")).read_text(encoding="utf-8")


class AdoptTest(AdoptCase):
    # -- escenarios ------------------------------------------------------------------------

    def test_nuevo_diagnostico_aplicacion_e_idempotencia(self):
        root = self.repo({"README.md": "# Demo\n"})
        before = snapshot(root)
        report = self.adopt(root)
        self.assertEqual((report["codigo"], report["modo"], report["aplicado"]), (1, "nuevo", False))
        self.assertEqual(snapshot(root), before, "el diagnóstico no escribe")
        self.assertEqual(self.fake.calls, [], "el diagnóstico no ejecuta init")
        self.assertIn("openspec-init", [a["tipo"] for a in report["acciones"]])

        report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["resultado"], report["aplicado"]), (0, "aplicado", True))
        self.assertEqual(self.fake.tools(), ["none"])
        args, cwd = self.fake.calls[0]
        self.assertEqual(args[:8], adopt.INIT_ARGS)
        self.assertEqual(cwd, root)
        self.assertEqual(self.read(root, "openspec/config.yaml"), self.templates.config_file)
        self.assertTrue((root / "openspec" / "specs" / ".gitkeep").is_file())
        for rel in adopt.SKILL_TARGETS:
            self.assertEqual(self.read(root, rel), self.templates.skill)
        self.assertFalse(any(any((root / base).glob("openspec*")) for base in adopt.SKILL_ROOTS))
        self.assertEqual(self.read(root, "AGENTS.md"), self.templates.agents_file)
        self.assertEqual(self.read(root, "CLAUDE.md"), self.templates.claude_file)
        forja = self.read(root, "docs/FORJA.md")
        self.assertNotIn("{{", forja)
        self.assertIn("- Versión de FORJA: v0.6.0", forja)
        self.assertIn(f"- Commit de FORJA: {'a' * 40}", forja)
        self.assertIn("# FORJA en proyecto demo", forja)
        self.assertIn("inicializado por forja adopt", forja)
        self.assertIn("| docs/HANDOFF.md |", forja)
        self.assertIn("PENDIENTE: nombre del responsable", forja)
        self.assertIn("| chore/forja-adoption |", forja)
        self.assertTrue((root / "docs" / "HANDOFF.md").is_file())
        self.assertTrue((root / "docs" / "coordination" / "BRIEF.md").is_file())
        self.assertTrue(any("PENDIENTE" in p for p in report["pendientes"]))

        self.assertEqual(self.adopt(root)["codigo"], 0, "tras aplicar ya no quedan acciones")
        applied = snapshot(root)
        self.fake.calls.clear()
        report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["modo"], report["acciones"], report["aplicado"]),
                         (0, "al-dia", [], False), "repetir --apply antes de confirmar está al día")
        self.assertIsNone(report["error"])
        self.assertEqual(snapshot(root), applied)
        self.assertEqual(self.fake.calls, [])
        self.commit(root)
        after = snapshot(root)
        self.fake.calls.clear()
        report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["modo"], report["acciones"]), (0, "al-dia", []))
        self.assertEqual(snapshot(root), after)
        self.assert_clean(root)
        self.assertEqual(self.fake.calls, [])

    def test_openspec_conserva_specs_y_retira_skills_generadas(self):
        root = self.repo({"README.md": "# Demo\n", **OPENSPEC_PROJECT, **GENERATED,
                          "AGENTS.md": "# AGENTS.md — Demo\n\nReglas propias.\n", "CLAUDE.md": "# CLAUDE.md\n\nNotas.\n"})
        specs_before = snapshot(root, "openspec/")
        before = snapshot(root)
        report = self.adopt(root)
        self.assertEqual((report["codigo"], report["modo"]), (1, "openspec"))
        self.assertEqual(snapshot(root), before)
        report = self.adopt(root, apply=True)
        self.assertEqual(report["codigo"], 0, report)
        self.assertNotIn("none", self.fake.tools(), "no se ejecuta init en un proyecto con openspec/")
        for args, cwd in self.fake.calls:
            self.assertFalse(cwd.is_relative_to(root), "la referencia se genera fuera del proyecto")
        self.assertEqual(snapshot(root, "openspec/"), specs_before)
        for rel in GENERATED:
            self.assertFalse(root.joinpath(*rel.split("/")).exists(), rel)
        self.assertFalse((root / ".claude" / "skills" / "openspec").exists())
        for rel in adopt.SKILL_TARGETS:
            self.assertEqual(self.read(root, rel), self.templates.skill)
        agents = self.read(root, "AGENTS.md")
        self.assertTrue(agents.startswith("# AGENTS.md — Demo\n\nReglas propias.\n\n<!-- forja:start agents"))
        self.assertTrue(agents.endswith(self.templates.agents_block))
        self.assertTrue(self.read(root, "CLAUDE.md").endswith(self.templates.claude_block))
        self.assertIn("ya existía", self.read(root, "docs/FORJA.md"))
        self.assertTrue(any("config.yaml propio" in p for p in report["pendientes"]))
        deleted = git(root, "diff", "--diff-filter=D", "--name-only", "HEAD").split()
        self.assertEqual(sorted(deleted), sorted(GENERATED))
        self.commit(root)
        self.assertEqual(self.adopt(root, apply=True)["codigo"], 0)
        self.assert_clean(root)

    def test_actualizacion_desde_version_anterior_preserva_bloques(self):
        agents_head = "# AGENTS.md — Demo\n\nTexto del proyecto.\n\n"
        root = self.repo({"README.md": "# Demo\n", **OPENSPEC_PROJECT, **GENERATED,
                          "AGENTS.md": agents_head + OLD_AGENTS_BLOCK, "CLAUDE.md": OLD_CLAUDE,
                          "docs/FORJA.md": OLD_FORJA, "docs/HANDOFF.md": HANDOFF})
        specs_before = snapshot(root, "openspec/")
        report = self.adopt(root)
        self.assertEqual((report["codigo"], report["modo"]), (1, "actualizacion"))
        report = self.adopt(root, apply=True)
        self.assertEqual(report["codigo"], 0, report)
        self.assertEqual(self.read(root, "AGENTS.md"), agents_head + self.templates.agents_block)
        self.assertEqual(self.read(root, "CLAUDE.md"), "# CLAUDE.md\n\n" + self.templates.claude_block)
        self.assertEqual(self.read(root, "docs/HANDOFF.md"), HANDOFF, "mision-activa intacta")
        self.assertFalse((root / "docs" / "coordination").exists(), "con mision-activa no se crea coordinación")
        self.assertEqual(snapshot(root, "openspec/"), specs_before)
        forja = self.read(root, "docs/FORJA.md")
        self.assertTrue(forja.startswith("# FORJA en Demo\n\n<!-- forja:start version"))
        self.assertIn("- Versión de FORJA: v0.6.0", forja)
        self.assertIn("| 06/12/2026 | v0.3.0 | Claude Code | Adopción inicial | chore/forja-adoption |\n"
                      "| 12/12/2026 | v0.6.0 | PENDIENTE: agente | Actualización desde v0.3.0 con forja adopt |", forja)
        self.assertIn(PRESERVED_HEADING, forja)
        self.assertIn("### 12/12/2026 · AGENTS.md · versión registrada v0.3.0", forja)
        self.assertIn("- Responsable: Persona Sintética.\n- Reserva de QA de Codex: 15 %.\n```", forja)
        self.assertIn("- Conector sintético del proyecto.\n```", forja)
        self.assertEqual(scan_blocks(forja)[1], [], "los bloques copiados no generan marcas")
        self.assertTrue(any("Trasladar los datos del proyecto del bloque anterior a FORJA.md" in p
                            for p in report["pendientes"]))

        self.commit(root)
        report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["modo"]), (0, "al-dia"))
        self.assert_clean(root)
        forja = self.read(root, "docs/FORJA.md")
        self.assertEqual(forja.count(PRESERVED_HEADING), 1)
        self.assertEqual(forja.count("\n### "), 2)
        self.assertTrue(any("Trasladar" in p for p in report["pendientes"]), "el pendiente persiste")

    def test_rollback_con_git_deja_el_arbol_como_antes(self):
        root = self.repo({"README.md": "# Demo\n", **OPENSPEC_PROJECT, **GENERATED,
                          "AGENTS.md": "# A\n\n" + OLD_AGENTS_BLOCK, "docs/FORJA.md": OLD_FORJA})
        before = snapshot(root)
        self.assertEqual(self.adopt(root, apply=True)["codigo"], 0)
        self.assertNotEqual(snapshot(root), before)
        git(root, "checkout", "--", ".")
        git(root, "clean", "-fdq")
        self.assertEqual(snapshot(root), before)
        self.assert_clean(root)

    # -- precondiciones ---------------------------------------------------------------------

    def test_arbol_sucio_devuelve_3_sin_escribir(self):
        root = self.repo({"README.md": "# Demo\n"})
        (root / "README.md").write_text("# Demo cambiado\n", encoding="utf-8")
        before = snapshot(root)
        report = self.adopt(root, apply=True)
        self.assertEqual(report["codigo"], 3)
        self.assertIn("árbol limpio", report["error"])
        self.assertEqual(snapshot(root), before)
        self.assertEqual(self.adopt(root)["codigo"], 1, "el diagnóstico no exige árbol limpio")
        git(root, "checkout", "--", "README.md")
        (root / "nuevo.txt").write_text("sin confirmar\n", encoding="utf-8")
        self.assertEqual(self.adopt(root, apply=True)["codigo"], 3)
        self.assertEqual(self.fake.calls, [])

    def test_repeticion_de_apply_con_arbol_sucio_exige_limpio_solo_si_hay_acciones(self):
        root = self.repo({"README.md": "# Demo\n"})
        self.assertEqual(self.adopt(root, apply=True)["codigo"], 0)
        (root / "README.md").write_text("# Demo con cambio propio\n", encoding="utf-8")
        before = snapshot(root)
        report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["resultado"], report["aplicado"]), (0, "al día", False))
        self.assertEqual(snapshot(root), before)
        skill = root / ".claude" / "skills" / "forja" / "SKILL.md"
        skill.unlink()
        before = snapshot(root)
        report = self.adopt(root, apply=True)
        self.assertEqual(report["codigo"], 3, "con acciones pendientes sigue exigiendo el árbol limpio")
        self.assertIn("árbol limpio", report["error"])
        self.assertEqual(snapshot(root), before)
        self.assertEqual(self.adopt(root)["codigo"], 1)

    def test_destinos_ignorados_son_bloqueantes_y_no_se_escribe_nada(self):
        cases = {
            "FORJA.md ignorado existente con bloque que preservar": (
                {"AGENTS.md": "# A\n\n" + OLD_AGENTS_BLOCK, "docs/FORJA.md": OLD_FORJA,
                 ".gitignore": "docs/FORJA.md\n"},
                {("ruta-ignorada", "docs/FORJA.md"), ("preservacion", "AGENTS.md")}),
            "FORJA.md ignorado por crear": (
                {"README.md": "# Demo\n", ".gitignore": "docs/FORJA.md\n"},
                {("ruta-ignorada", "docs/FORJA.md")}),
            "estructura de init ignorada": (
                {"README.md": "# Demo\n", ".gitignore": "openspec/changes/\n"},
                {("ruta-ignorada", "openspec/changes/archive/.gitkeep")}),
            "skills ignoradas": (
                {"README.md": "# Demo\n", ".gitignore": ".claude/\n"},
                {("ruta-ignorada", ".claude/skills/forja/SKILL.md")}),
        }
        for index, (label, (files, expected)) in enumerate(cases.items()):
            with self.subTest(label):
                self.fake = FakeOpenSpec()
                root = self.repo(files, name=f"ignorados {index}")
                before = snapshot(root)
                for apply in (False, True):
                    report = self.adopt(root, apply=apply)
                    self.assertEqual((report["codigo"], report["aplicado"]), (2, False), report)
                    found = {(c["tipo"], c["ruta"]) for c in report["conflictos"] if c["bloqueante"]}
                    self.assertEqual(found, expected)
                self.assertEqual(snapshot(root), before, "ni diagnóstico ni --apply escriben")
                self.assertEqual(self.fake.calls, [], "no se ejecuta init")
                self.assert_clean(root)

    def test_sustitucion_sin_copia_preservada_no_se_aplica(self):
        root = self.repo({"AGENTS.md": "# A\n\n" + OLD_AGENTS_BLOCK, "docs/FORJA.md": OLD_FORJA})
        before = snapshot(root)
        with patch.object(adopt.Planner, "_preserved_section", lambda self, text, nl, registered: (text, 0)):
            report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["aplicado"]), (2, False), report)
        self.assertIn({"tipo": "preservacion", "ruta": "AGENTS.md", "bloqueante": True},
                      [{k: c[k] for k in ("tipo", "ruta", "bloqueante")} for c in report["conflictos"]])
        self.assertEqual(snapshot(root), before)

    # -- revalidación al aplicar -------------------------------------------------------------

    def test_cambio_entre_plan_y_aplicacion_detiene_sin_escribir(self):
        root = self.repo({"README.md": "# Demo\n", **OPENSPEC_PROJECT, **GENERATED,
                          "AGENTS.md": "# A\n\n" + OLD_AGENTS_BLOCK, "docs/FORJA.md": OLD_FORJA})
        target = root / ".claude" / "skills" / "openspec" / "SKILL.md"
        original_check = adopt.check_clean

        def check_then_edit(path):
            # La otra sesión escribe después del plan y de la comprobación del árbol limpio.
            original_check(path)
            target.write_bytes(b"---\nname: openspec\n---\nEditada por otra sesion.\n")

        with patch.object(adopt, "check_clean", check_then_edit):
            before = snapshot(root)
            report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["aplicado"]), (3, False), report)
        self.assertIn(".claude/skills/openspec/SKILL.md cambió después de planificar", report["error"])
        self.assertIn("Aún no se había escrito nada", report["error"])
        self.assertIn("git restore", report["error"])
        before[".claude/skills/openspec/SKILL.md"] = hashlib.sha256(target.read_bytes()).hexdigest()
        self.assertEqual(snapshot(root), before, "solo queda la edición concurrente")

    def test_cambio_durante_la_aplicacion_detiene_las_escrituras_restantes(self):
        root = self.repo({"README.md": "# Demo\n", **OPENSPEC_PROJECT, **GENERATED,
                          "AGENTS.md": "# A\n\n" + OLD_AGENTS_BLOCK, "docs/FORJA.md": OLD_FORJA})
        forja = root / "docs" / "FORJA.md"
        concurrent = b"# FORJA editado por otra sesion\n"
        original_write = adopt._atomic_write
        written = []

        def write_then_edit(path, data):
            original_write(path, data)
            written.append(path)
            if len(written) == 1:
                forja.write_bytes(concurrent)

        with patch.object(adopt, "_atomic_write", write_then_edit):
            report = self.adopt(root, apply=True)
        self.assertEqual(report["codigo"], 3, report)
        self.assertIn("docs/FORJA.md cambió después de planificar", report["error"])
        self.assertIn("Ya se habían aplicado: .claude/skills/forja/SKILL.md", report["error"])
        self.assertIn("git restore", report["error"])
        self.assertEqual(forja.read_bytes(), concurrent, "la edición concurrente se conserva")
        self.assertNotIn(forja, written)
        for rel in GENERATED:
            self.assertTrue(root.joinpath(*rel.split("/")).exists(), f"{rel}: no se elimina tras detenerse")

    def test_proyectos_protegidos(self):
        root = self.repo({"README.md": "# Demo\n"}, name="NensGo-copia")
        before = snapshot(root)
        for apply in (False, True):
            report = self.adopt(root, apply=apply)
            self.assertEqual(report["codigo"], 3)
            self.assertIn("protegido", report["error"])
        self.assertEqual(snapshot(root), before)
        self.assertEqual(self.adopt(root, allow_protected=True)["codigo"], 1)
        self.assertEqual(self.adopt(root, apply=True, allow_protected=True)["codigo"], 0)

        other = self.repo({"README.md": "# Demo\n"}, name="demo remoto")
        git(other, "remote", "add", "origin", "https://example.invalid/equipo/BrunoMath.git")
        report = self.adopt(other)
        self.assertEqual(report["codigo"], 3)
        self.assertIn("remoto «origin»", report["error"])
        self.assertNotIn("example.invalid", report["error"])

    def test_ruta_sin_git_o_subcarpeta(self):
        plain = self.base / "sin git"
        plain.mkdir()
        self.assertEqual(self.adopt(plain)["codigo"], 3)
        root = self.repo({"src/app.py": "print()\n"})
        report = self.adopt(root / "src")
        self.assertEqual(report["codigo"], 3)
        self.assertIn("raíz del repositorio", report["error"])

    def test_openspec_no_disponible(self):
        root = self.repo({"README.md": "# Demo\n"})

        def missing():
            raise OpenSpecError("OpenSpec 2.2.0 no está disponible. Ejecuta forja setup")

        report = self.adopt(root, openspec_factory=missing)
        self.assertEqual(report["codigo"], 3)
        self.assertIn("forja setup", report["error"])

    def test_init_que_escribe_fuera_de_openspec_se_detiene(self):
        root = self.repo({"README.md": "# Demo\n"})
        self.fake = FakeOpenSpec(extra={"AGENTS.md": b"generado\n"})
        report = self.adopt(root, apply=True)
        self.assertEqual(report["codigo"], 3)
        self.assertIn("fuera de openspec/", report["error"])
        self.assertIn("git restore", report["error"])
        self.assertFalse((root / ".claude").exists())

    # -- conflictos -------------------------------------------------------------------------

    def test_skill_openspec_personalizada_se_conserva(self):
        custom = b"---\nname: openspec-propose\n---\nPropose con reglas propias.\n"
        mine = b"---\nname: openspec-mine\n---\nSkill propia.\n"
        root = self.repo({"README.md": "# Demo\n", **OPENSPEC_PROJECT, **GENERATED,
                          ".claude/skills/openspec-propose/SKILL.md": custom,
                          ".claude/skills/openspec-mine/SKILL.md": mine})
        report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["aplicado"]), (2, True))
        paths = {c["ruta"] for c in report["conflictos"]}
        self.assertEqual(paths, {".claude/skills/openspec-propose", ".claude/skills/openspec-mine"})
        self.assertFalse(any(c["bloqueante"] for c in report["conflictos"]))
        self.assertEqual((root / ".claude/skills/openspec-propose/SKILL.md").read_bytes(), custom)
        self.assertEqual((root / ".claude/skills/openspec-mine/SKILL.md").read_bytes(), mine)
        self.assertFalse((root / ".claude/skills/openspec").exists())
        self.assertFalse((root / ".agents/skills/openspec-propose").exists())
        self.assertEqual(self.read(root, ".claude/skills/forja/SKILL.md"), self.templates.skill)
        self.commit(root)
        before = snapshot(root)
        report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["acciones"]), (2, []))
        self.assertEqual(snapshot(root), before)

    def test_marcas_mal_formadas_son_conflicto_sin_escrituras(self):
        cases = {
            "duplicada": "<!-- forja:start agents -->\na\n<!-- forja:end agents -->\n"
                         "<!-- forja:start agents -->\nb\n<!-- forja:end agents -->\n",
            "sin cierre": "# A\n\n<!-- forja:start agents -->\na\n",
            "otro identificador": "<!-- forja:start agents -->\na\n<!-- forja:end claude -->\n",
            "desconocido": "<!-- forja:start agentes -->\na\n<!-- forja:end agentes -->\n",
        }
        for index, (label, content) in enumerate(cases.items()):
            with self.subTest(label):
                self.fake = FakeOpenSpec()
                root = self.repo({"AGENTS.md": content}, name=f"marcas {index}")
                before = snapshot(root)
                for apply in (False, True):
                    report = self.adopt(root, apply=apply)
                    self.assertEqual(report["codigo"], 2, report)
                    self.assertFalse(report["aplicado"])
                    self.assertIn({"tipo": "marcas", "ruta": "AGENTS.md"},
                                  [{"tipo": c["tipo"], "ruta": c["ruta"]} for c in report["conflictos"]])
                self.assertEqual(snapshot(root), before)
                self.assertNotIn("none", self.fake.tools())

    def test_skill_forja_personalizada_y_version_conocida(self):
        root = self.repo({"README.md": "# Demo\n"})
        self.assertEqual(self.adopt(root, apply=True)["codigo"], 0)
        skill = root / ".claude" / "skills" / "forja" / "SKILL.md"
        skill.write_text("skill retocada\n", encoding="utf-8")
        self.commit(root)
        report = self.adopt(root, apply=True)
        self.assertEqual(report["codigo"], 2)
        self.assertEqual([c["tipo"] for c in report["conflictos"]], ["skill-forja"])
        self.assertEqual(skill.read_text(encoding="utf-8"), "skill retocada\n")
        known = frozenset({hashlib.sha256(b"skill retocada\n").hexdigest()})
        report = self.adopt(root, apply=True, known_skill_hashes=known)
        self.assertEqual(report["codigo"], 0, report)
        self.assertEqual(skill.read_text(encoding="utf-8"), self.templates.skill)

    # -- detalles de escritura --------------------------------------------------------------

    def test_cambio_de_version_registra_historial_una_vez(self):
        root = self.repo({"README.md": "# Demo\n"})
        self.assertEqual(self.adopt(root, apply=True)["codigo"], 0)
        self.commit(root)
        same_version = ForjaInfo("v0.6.0", "c" * 40, "13/12/2026")
        report = self.adopt(root, apply=True, forja_info=same_version)
        self.assertEqual((report["codigo"], report["modo"]), (0, "al-dia"), "solo el SHA no exige cambios")
        newer = ForjaInfo("v0.7.0", "b" * 40, "14/12/2026")
        report = self.adopt(root, forja_info=newer)
        self.assertEqual((report["codigo"], report["modo"]), (1, "actualizacion"))
        self.assertEqual([a["ruta"] for a in report["acciones"]], ["docs/FORJA.md"])
        self.assertEqual(self.adopt(root, apply=True, forja_info=newer)["codigo"], 0)
        forja = self.read(root, "docs/FORJA.md")
        self.assertIn("- Versión de FORJA: v0.7.0\n- Commit de FORJA: " + "b" * 40 + "\n- Registrada: 14/12/2026",
                      forja)
        self.assertIn("| 14/12/2026 | v0.7.0 | PENDIENTE: agente | Actualización desde v0.6.0 con forja adopt |",
                      forja)
        self.commit(root)
        self.assertEqual(self.adopt(root, apply=True, forja_info=newer)["codigo"], 0)
        self.assertEqual(self.read(root, "docs/FORJA.md").count("Actualización desde"), 1)
        self.assert_clean(root)

    def test_marca_con_texto_extra_y_finales_crlf(self):
        claude_inner = "".join(self.templates.claude_block.splitlines(keepends=True)[1:-1])
        claude = ("# CLAUDE.md\n\n<!-- forja:start claude · texto libre del proyecto -->\n" + claude_inner +
                  "<!-- forja:end claude -->\n")
        agents = b"# A\r\n\r\nTexto propio\r\n"
        root = self.repo({"AGENTS.md": agents, "CLAUDE.md": claude})
        self.assertEqual(self.adopt(root, apply=True)["codigo"], 0)
        data = (root / "AGENTS.md").read_bytes()
        self.assertTrue(data.startswith(agents + b"\r\n<!-- forja:start agents"))
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"), "se conservan los finales CRLF")
        self.assertEqual(self.read(root, "CLAUDE.md"), "# CLAUDE.md\n\n" + self.templates.claude_block)
        self.assertNotIn(PRESERVED_HEADING, self.read(root, "docs/FORJA.md"),
                         "si solo cambia la marca de inicio no hay nada que preservar")

    def test_mision_activa_en_agents_md_queda_intacta(self):
        mision = ("<!-- forja:start mision-activa -->\n## Misión activa\n\n- Misión: sintética\n"
                  "<!-- forja:end mision-activa -->\n")
        root = self.repo({"AGENTS.md": "# A\n\n" + mision + "\n" + OLD_AGENTS_BLOCK})
        self.assertEqual(self.adopt(root, apply=True)["codigo"], 0)
        self.assertEqual(self.read(root, "AGENTS.md"), "# A\n\n" + mision + "\n" + self.templates.agents_block)
        self.assertFalse((root / "docs" / "HANDOFF.md").exists())

    MISION_EN_FORJA = (
        "<!-- forja:start mision-activa -->\n# Misión activa\n\n## Historial\n\n"
        "| Fecha | Tarea |\n| --- | --- |\n| 01/12/2026 | sintética |\n"
        "<!-- forja:end mision-activa -->\n"
    )
    FORJA_CON_MISION = (
        MISION_EN_FORJA + "\n# FORJA en Demo\n\n| Campo | Valor |\n| --- | --- |\n"
        "| Versión de FORJA | v0.3.0 (`bbbba66`) · rama main · estado adoptada |\n"
    )

    def test_mision_activa_en_forja_md_queda_intacta(self):
        root = self.repo({"README.md": "# Demo\n", "openspec/config.yaml": "schema: spec-driven\n",
                          "docs/FORJA.md": self.FORJA_CON_MISION})
        report = self.adopt(root, apply=True)
        self.assertEqual(report["codigo"], 0, report)
        forja = self.read(root, "docs/FORJA.md")
        self.assertTrue(forja.startswith(self.MISION_EN_FORJA), "el bloque mision-activa no cambia")
        after_block = forja[len(self.MISION_EN_FORJA):]
        self.assertTrue(after_block.startswith("\n# FORJA en Demo\n\n<!-- forja:start version"),
                        "el bloque version va tras el primer título fuera de bloques")
        self.assertEqual(forja.count("## Historial"), 2, "el historial propio se crea fuera del bloque")
        self.assertIn("## Historial\n\n| Fecha | Versión de FORJA | Agente | Acción | Rama |\n| --- | --- | --- | --- "
                      "| --- |\n| 12/12/2026 | v0.6.0 | PENDIENTE: agente | Actualización desde v0.3.0", after_block)
        self.commit(root)
        report = self.adopt(root, apply=True)
        self.assertEqual((report["codigo"], report["modo"]), (0, "al-dia"))
        self.assertTrue(self.read(root, "docs/FORJA.md").startswith(self.MISION_EN_FORJA))

    def test_plan_que_alteraria_mision_activa_se_detiene_con_3(self):
        root = self.repo({"README.md": "# Demo\n", "openspec/config.yaml": "schema: spec-driven\n",
                          "docs/FORJA.md": self.FORJA_CON_MISION})
        before = snapshot(root)

        def heading_ignoring_blocks(lines, matches):
            return next((i for i, line in enumerate(lines) if matches(line.rstrip("\r\n"))), None)

        with patch.object(adopt, "_heading", heading_ignoring_blocks):
            for apply in (False, True):
                report = self.adopt(root, apply=apply)
                self.assertEqual((report["codigo"], report["aplicado"]), (3, False), report)
                self.assertIn("bloque mision-activa de docs/FORJA.md", report["error"])
        self.assertEqual(snapshot(root), before)

    def test_plantillas_deterministas(self):
        t = self.templates
        for block in (t.agents_block, t.claude_block, t.version_block(INFO)):
            self.assertNotIn("{{", block)
        self.assertIn("docs/FORJA.md", t.agents_block)
        self.assertIn("skill `forja`", t.agents_block)
        self.assertNotIn("openspec-propose", t.agents_file)
        lines = t.skill.splitlines()
        self.assertLessEqual(len(lines), 150)
        self.assertEqual(lines[:2], ["---", "name: forja"])
        self.assertTrue(lines[2].startswith("description: "))
        for text in ("forja change instructions", "forja mission", "forja adopt", "(forja: ", "QA",
                     "openspec init"):
            self.assertIn(text, t.skill)
        self.assertNotIn("D-009", t.config_file)
        self.assertNotIn("§6", t.config_file)
        self.assertNotIn("§6", (adopt.TEMPLATES / "README.md").read_text(encoding="utf-8"))

    def test_cli_json_y_salida_humana(self):
        root = self.repo({"README.md": "# Demo\n"})
        with patch("forja.adopt.resolve_openspec", return_value=self.fake), \
                patch("forja.adopt.current_forja_info", return_value=INFO):
            out = StringIO()
            with redirect_stdout(out):
                code = main(["adopt", str(root), "--json"])
            report = json.loads(out.getvalue())
            self.assertEqual((code, report["codigo"], report["modo"]), (1, 1, "nuevo"))
            for key in ("acciones", "conflictos", "pendientes", "avisos", "forja", "schema"):
                self.assertIn(key, report)
            out = StringIO()
            with redirect_stdout(out):
                code = main(["adopt", str(root)])
            self.assertEqual(code, 1)
            self.assertIn("modo nuevo (diagnóstico, sin escrituras)", out.getvalue())
            self.assertIn("Resultado: cambios pendientes (código 1)", out.getvalue())


if __name__ == "__main__":
    unittest.main()
