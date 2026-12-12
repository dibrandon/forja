"""forja adopt contra el OpenSpec fijado real. Opcional: FORJA_ADOPT_REAL_OPENSPEC=1.

No usa red ni npm: necesita una instalación ya resuelta por ``resolve_openspec`` (forja setup o la
instalación global compatible). Comprueba el contrato real de ``init`` y que las skills de OpenSpec
de este repositorio se reconocen como generadas por la versión fijada.
"""

import os
from pathlib import Path
import shutil
import unittest

from forja.adopt import SKILL_TARGETS, Templates, run_adopt
from forja.change.openspec import OpenSpecError, resolve_openspec
from tests.test_adopt import INFO, AdoptCase, git, snapshot


REPO = Path(__file__).resolve().parent.parent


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


if __name__ == "__main__":
    unittest.main()
