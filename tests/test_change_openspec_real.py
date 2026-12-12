"""Comprobaciones del adaptador con el OpenSpec fijado ya instalado."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forja.change import openspec


def installed_runtime():
    try:
        return openspec.resolve_openspec(), ""
    except openspec.OpenSpecError as exc:
        return None, str(exc)


RUNTIME, SKIP_REASON = installed_runtime()


@unittest.skipUnless(RUNTIME, SKIP_REASON or "Requiere Node y el OpenSpec fijado")
class ChangeOpenSpecRealTest(unittest.TestCase):
    def setUp(self):
        area = TemporaryDirectory(prefix="forja openspec real ")
        self.addCleanup(area.cleanup)
        self.base = Path(area.name).resolve()
        self.home = self.base / "forja"
        self.root = self.base / "proyecto"
        self.root.mkdir()
        self.env = {name: str(self.base / name) for name in (
            "LOCALAPPDATA", "APPDATA", "HOME", "USERPROFILE", "XDG_DATA_HOME", "XDG_CONFIG_HOME",
        )}
        self.env["FORJA_HOME"] = str(self.home)

    def test_init_updates_only_forja_project_registry(self):
        fallback_dirs = [Path(self.env[key]) / "openspec" for key in ("LOCALAPPDATA", "APPDATA", "XDG_DATA_HOME")]
        fallback_dirs.append(Path(self.env["HOME"]) / ".local" / "share" / "openspec")
        global_paths = [directory / "projects.json" for directory in fallback_dirs]
        sentinel = b'{ "projects": [] }\n'
        for path in global_paths[:-1]:
            path.parent.mkdir(parents=True)
            path.write_bytes(sentinel)
        config_dirs = [Path(self.env[key]) / "openspec" for key in ("APPDATA", "XDG_CONFIG_HOME")]
        config_dirs.append(Path(self.env["HOME"]) / ".config" / "openspec")
        config = b'{"defaultStore":"ajeno"}\n'
        for directory in config_dirs:
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "config.json").write_bytes(config)
        before = {path: path.read_bytes() if path.exists() else None for path in global_paths}

        with patch.dict(os.environ, self.env):
            result = RUNTIME.run(["init", "--tools", "none"], cwd=self.root)
        self.assertEqual(result.returncode, 0, (result.stdout, result.stderr))
        self.assertEqual({path: path.read_bytes() if path.exists() else None for path in global_paths}, before)
        for directory in config_dirs:
            self.assertEqual((directory / "config.json").read_bytes(), config)

        xdg = self.home / "openspec" / "xdg"
        self.assertTrue((xdg / "config").is_dir())
        registry = xdg / "data" / "openspec" / "projects.json"
        projects = json.loads(registry.read_bytes())["projects"]
        self.assertEqual([Path(path).resolve() for path in projects], [self.root])
        self.assertTrue((self.root / "openspec" / "changes").is_dir())

    def test_rejects_store_in_yaml_and_yml_before_creation(self):
        directory = self.root / "openspec"
        directory.mkdir()
        for config_name, content in (
            ("config.yaml", "store: otro\n"),
            ("config.yaml", "{'store': otro, schema: spec-driven}\n"),
            ("config.yml", "\"store\": null\n"),
        ):
            with self.subTest(config_name=config_name, content=content):
                config = directory / config_name
                config.write_text(content, encoding="utf-8")
                with patch.dict(os.environ, self.env), self.assertRaisesRegex(openspec.OpenSpecError, "Quita store:"):
                    RUNTIME.run(["new", "change", "demo"], cwd=self.root)
                self.assertFalse((directory / "changes").exists())
                config.unlink()

        (directory / "config.yaml").write_text("schema: spec-driven\ncontext: |\n  store: ejemplo\n", encoding="utf-8")
        with patch.dict(os.environ, self.env):
            result = RUNTIME.run(["new", "change", "demo"], cwd=self.root)
        self.assertEqual(result.returncode, 0, (result.stdout, result.stderr))
        self.assertTrue((directory / "changes" / "demo").is_dir())
