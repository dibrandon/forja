"""forja adopt contra el OpenSpec fijado real. Opcional: FORJA_ADOPT_REAL_OPENSPEC=1.

No usa red ni npm: necesita una instalación ya resuelta por ``resolve_openspec`` (forja setup o la
instalación global compatible). Comprueba el contrato real de ``init`` y que las skills de OpenSpec
de este repositorio se reconocen como generadas por la versión fijada.
"""

import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from forja.adopt import SKILL_TARGETS, Templates, run_adopt
from forja.change.openspec import OpenSpecError, resolve_openspec
from forja.quota.config import forja_home
from tests.test_adopt import INFO, AdoptCase, git, snapshot


REPO = Path(__file__).resolve().parent.parent
USER_DIRS = ("LOCALAPPDATA", "APPDATA", "HOME", "USERPROFILE", "TEMP", "TMP")
UNSET = ("FORJA_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME")


def tree(base, skip=()):
    """Archivos (SHA-256) y carpetas bajo ``base``, salvo las carpetas de primer nivel de ``skip``."""
    found = {}
    for current, dirs, names in os.walk(base):
        if Path(current) == base:
            dirs[:] = [d for d in dirs if d not in skip]
        for name in dirs:
            found[Path(current, name).relative_to(base).as_posix()] = "carpeta"
        for name in names:
            path = Path(current, name)
            found[path.relative_to(base).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return found


@unittest.skipUnless(os.environ.get("FORJA_ADOPT_REAL_OPENSPEC") == "1",
                     "prueba opcional con OpenSpec real (FORJA_ADOPT_REAL_OPENSPEC=1)")
class AdoptRealOpenSpecTest(AdoptCase):
    @classmethod
    def setUpClass(cls):
        try:
            resolve_openspec()
        except OpenSpecError as exc:
            raise unittest.SkipTest(str(exc)) from exc

    def test_real_nuevo_init_tools_none(self):
        root = self.repo({"README.md": "# Demo\n"})
        report = run_adopt(root, apply=True, forja_info=INFO)
        self.assertEqual(report["codigo"], 0, report)
        self.assertEqual(self.read(root, "openspec/config.yaml"), Templates.load().config_file)
        files = set(snapshot(root))
        self.assertTrue({"openspec/specs/.gitkeep", "openspec/changes/archive/.gitkeep"} <= files)
        self.assertEqual({f for f in files if "/skills/" in f}, set(SKILL_TARGETS))
        self.commit(root)
        self.assertEqual(run_adopt(root, apply=True, forja_info=INFO)["codigo"], 0)

    def test_real_skills_de_este_repositorio_se_retiran(self):
        root = self.repo({"README.md": "# Demo\n", "openspec/config.yaml": "schema: spec-driven\n"})
        copied = []
        for base in (".claude/skills", ".agents/skills"):
            source = REPO.joinpath(*base.split("/"))
            for entry in source.iterdir():
                if entry.name.startswith("openspec") or entry.name == ".openspec-target":
                    target = root.joinpath(*base.split("/"), entry.name)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    (shutil.copytree if entry.is_dir() else shutil.copyfile)(entry, target)
                    copied.append(f"{base}/{entry.name}")
        if not copied:
            self.skipTest("este repositorio ya no tiene skills de OpenSpec")
        self.commit(root)
        report = run_adopt(root, apply=True, forja_info=INFO)
        self.assertEqual((report["codigo"], report["conflictos"]), (0, []), report)
        retired = {a["ruta"].rstrip("/") for a in report["acciones"] if a["tipo"] == "retirar"}
        self.assertEqual(retired, set(copied))
        self.assertEqual(git(root, "status", "--porcelain", "--", ".claude/skills/openspec-propose"),
                         " D .claude/skills/openspec-propose/SKILL.md\n")

    def test_real_sin_escrituras_fuera_del_proyecto_salvo_area_aislada(self):
        # Se resuelve antes de redirigir APPDATA, donde puede estar la instalación global de npm.
        runtime = resolve_openspec()
        homes = self.base / "usuario"
        env = {name: str(homes / name) for name in USER_DIRS}
        for value in env.values():
            Path(value).mkdir(parents=True)
        nuevo = self.repo({"README.md": "# Demo\n"}, name="nuevo")
        con_openspec = self.repo({"README.md": "# Demo\n", "openspec/config.yaml": "schema: spec-driven\n",
                                  ".claude/skills/openspec-propia/SKILL.md": "Skill propia.\n"},
                                 name="con openspec")
        projects = {nuevo.name, con_openspec.name}
        before = tree(self.base, projects)

        with patch.dict(os.environ, env), patch.object(tempfile, "tempdir", env["TEMP"]):
            for name in UNSET:
                os.environ.pop(name, None)
            isolated = forja_home().resolve() / "openspec" / "xdg"
            nuevo_report = run_adopt(nuevo, apply=True, forja_info=INFO, openspec_factory=lambda: runtime)
            openspec_report = run_adopt(con_openspec, apply=True, forja_info=INFO,
                                        openspec_factory=lambda: runtime)

        self.assertEqual((nuevo_report["codigo"], nuevo_report["modo_detectado"]), (0, "nuevo"), nuevo_report)
        self.assertEqual((openspec_report["codigo"], openspec_report["modo_detectado"]), (2, "openspec"),
                         openspec_report)
        self.assertEqual([(c["tipo"], c["ruta"]) for c in openspec_report["conflictos"]],
                         [("skill-openspec", ".claude/skills/openspec-propia")],
                         "la referencia de OpenSpec se generó y comparó")
        self.assertTrue(isolated.is_relative_to(homes), "el área aislada de FORJA sigue al usuario simulado")

        after = tree(self.base, projects)
        changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
        outside = [p for p in changed
                   if not (self.base / p).resolve() == isolated
                   and not (self.base / p).resolve().is_relative_to(isolated)
                   and not (after.get(p) == "carpeta" and isolated.is_relative_to((self.base / p).resolve()))]
        self.assertEqual(outside, [], "nada cambia fuera de los proyectos salvo el área aislada")
        self.assertEqual(list(Path(env["TEMP"]).iterdir()), [], "la referencia temporal se borró")

        registry = isolated / "data" / "openspec" / "projects.json"
        registered = [Path(p).resolve() for p in json.loads(registry.read_bytes())["projects"]]
        self.assertIn(nuevo, registered, "el registro de init queda en el área aislada")

        # Control: sin el aislamiento del adaptador, el mismo detector ve la escritura global de init.
        control = self.repo({"README.md": "# Demo\n"}, name="control")
        projects.add(control.name)
        before = tree(self.base, projects)
        with patch.dict(os.environ, env), patch.object(tempfile, "tempdir", env["TEMP"]), \
                patch("forja.change.openspec._isolated_env", return_value={}):
            for name in UNSET:
                os.environ.pop(name, None)
            self.assertEqual(run_adopt(control, apply=True, forja_info=INFO,
                                       openspec_factory=lambda: runtime)["codigo"], 0)
        after = tree(self.base, projects)
        leaked = [p for p in set(before) | set(after) if before.get(p) != after.get(p)
                  and not (self.base / p).resolve().is_relative_to(isolated)]
        self.assertTrue(any(p.endswith("projects.json") for p in leaked), leaked)


if __name__ == "__main__":
    unittest.main()
