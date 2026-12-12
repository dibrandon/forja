#!/usr/bin/env python3
"""Ejecuta la CLI real de FORJA en repositorios y una cola aislados."""

import argparse
from collections import Counter
from contextlib import closing
import hashlib
import html
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile
from uuid import uuid4


PACKAGE = "@fission-ai/openspec"
SKILL_ROOTS = (".agents/skills", ".claude/skills")
PROTECTED = ("nensgo", "brunomath", "callejero")
IDS = ("T1-1", "T1-2", "T1-3")
OUTPUTS = ("evidence/generado.txt", "evidence/revision.txt", "evidence/cierre.txt")
CONTENTS = ("comprobante generado", "comprobante revisado", "cierre de prueba")
PURPOSE = "Conservar un comprobante reproducible de la ejecución local de una misión."
REQUIREMENT = "El motor SHALL generar un comprobante local."
SCENARIO = "#### Scenario: Generar el comprobante"
DELTA = f"""## Purpose

{PURPOSE}

## ADDED Requirements

### Requirement: Comprobante local
{REQUIREMENT}

{SCENARIO}
- **WHEN** se ejecuta la comprobación
- **THEN** queda un comprobante en el proyecto
"""
TASKS = (
    "## 1. Comprobantes\r\n\r\n"
    "- [ ] 1.1 Generar el comprobante\r\n"
    "- [ ] 1.2 Revisar el comprobante\r\n"
    "- [ ] 1.3 Generar el cierre\r\n"
).encode()
BOX = re.compile(rb"^- \[([ x])\] .+? \(forja: ([\w, -]+)\)\r?$", re.M)
ACTIVE = re.compile(
    rb"^<!--\s*forja:start\s+mision-activa\b[^\r\n]*\r?\n.*?"
    rb"^<!--\s*forja:end\s+mision-activa\b[^\r\n]*", re.M | re.S,
)
VERSION = re.compile(
    r"^<!--\s*forja:start\s+version\b[^\n]*\n(.*?)^<!--\s*forja:end\s+version\b", re.M | re.S,
)
TITLES = {
    "0": "Instalación y diagnóstico",
    "1": "Adopción de un proyecto nuevo",
    "2": "Adopción de un proyecto con OpenSpec",
    "3": "Actualización de FORJA con OpenSpec",
    "4": "Creación y validación del cambio",
    "5": "Generación y alta de la misión",
    "6": "Ejecución de la misión",
    "6a": "Ejecutores automáticos de Claude y Codex",
    "7": "Seguimiento de la cola",
    "8": "Pausa y recuperación en un proceso nuevo",
    "9": "Evidencias vigentes",
    "10": "Sincronización y conflicto",
    "11": "Archivo y aplicación del delta",
    "12": "Recuperación del historial",
    "13": "Autoridad única del avance",
    "14": "Rollback de la migración",
}


class CheckError(Exception):
    """La comprobación no observó el resultado esperado."""


class Omitted(Exception):
    """El entorno impide completar la comprobación."""


def require(condition, detail):
    if not condition:
        raise CheckError(detail)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value.encode("utf-8") if isinstance(value, str) else value)


def write_json(path, value):
    write(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clear_temporary(root):
    def remove_readonly(function, name, error):
        path = Path(name)
        if (os.name != "nt" or not isinstance(error[1], PermissionError)
                or function not in (os.unlink, os.rmdir) or path.is_symlink()
                or not path.resolve().is_relative_to(root)):
            raise error[1]
        path.chmod(stat.S_IWRITE)
        function(name)

    shutil.rmtree(root, onerror=remove_readonly)


def snapshot(root):
    """Inventario de archivos y enlaces sin normalizar finales de línea."""
    result = {}
    for folder, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [name for name in dirs if name != ".git"]
        for name in sorted(set(dirs + files) - {".git"}):
            path = Path(folder) / name
            relative = path.relative_to(root).as_posix()
            if path.is_symlink():
                result[relative] = ("enlace", os.readlink(path))
            elif path.is_file():
                result[relative] = ("sha256", digest(path))
    return result


def specs(project):
    return tuple(snapshot(project / "openspec" / name) for name in ("specs", "changes"))


def skills(project):
    return {path.relative_to(project).as_posix() for root in SKILL_ROOTS
            for path in (project / root).glob("openspec*")} | {
                root + "/.openspec-target" for root in SKILL_ROOTS
                if (project / root / ".openspec-target").exists()
            }


def active_blocks(project):
    result = {}
    for relative, (kind, _) in snapshot(project).items():
        path = project / relative
        if kind == "sha256" and path.suffix.lower() == ".md":
            blocks = ACTIVE.findall(path.read_bytes())
            if blocks:
                result[relative] = blocks
    return result


def recorded_version(record):
    block = VERSION.search(record)
    if block:
        value = re.search(r"Versión de FORJA:\s*(\S+)", block[1])
        return value[1] if value else None
    legacy = re.search(r"^\|\s*Versión de FORJA\s*\|[^\n]*?v?(\d+\.\d+\.\d+(?:[-+][\w.-]+)?)", record, re.M)
    return f"v{legacy[1]}" if legacy else None


def history_rows(record):
    section = re.search(r"^## Historial\s*\n(.*?)(?=^#{1,2} |\Z)", record, re.M | re.S)
    return re.findall(r"^\|\s*\d{1,2}/\d{1,2}/\d{4}\s*\|.*$", section[1], re.M) if section else []


class Kit:
    def __init__(self, root, temporary, home, use_global):
        self.root = root
        self.temp = temporary
        self.home = home
        self.use_global = use_global
        self.name = f"e2e-v060-{uuid4().hex[:8]}"
        self.project = temporary / "nuevo"
        self.change_dir = self.project / "openspec" / "changes" / self.name
        self.tasks = self.change_dir / "tasks.md"
        self.db = home / "missions" / self.name / "mission.sqlite3"
        self.rows = []
        self.commands = []
        self.env = {key: value for key, value in os.environ.items()
                    if not key.upper().startswith("GIT_") and key.upper() != "FORJA_OPENSPEC"}
        self.env.update(
            FORJA_HOME=str(home), PYTHONDONTWRITEBYTECODE="1",
            XDG_CONFIG_HOME=str(temporary / "config"),
            OPENSPEC_TELEMETRY="0", OPENSPEC_NO_UPDATE_CHECK="1", DO_NOT_TRACK="1",
            GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file", GIT_LFS_SKIP_SMUDGE="1",
            npm_config_cache=str(temporary / "npm-cache"), npm_config_update_notifier="false",
        )
        self.in_attempt = bool(self.env.get("FORJA_MISSION_ATTEMPT"))

    def row(self, number, result, detail, commands=(), title=None):
        self.rows.append((number, title or TITLES[number], result, detail, list(commands)))

    def step(self, number, test, title=None, prior=()):
        self.commands = list(prior)
        try:
            detail, result = test(), "OK"
        except Omitted as exc:
            detail, result = str(exc), "OMITIDO"
        except (CheckError, OSError, ValueError, LookupError, TypeError, sqlite3.Error) as exc:
            detail, result = str(exc), "FALLO"
        self.row(number, result, detail, self.commands, title)
        return result

    def command(self, argv, cwd, label, expected=0, timeout=90):
        try:
            result = subprocess.run(
                [str(arg) for arg in argv], cwd=cwd, env=self.env, stdin=subprocess.DEVNULL,
                capture_output=True, encoding="utf-8", errors="replace", timeout=timeout,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            self.commands.append(f"{label} → sin código")
            raise CheckError(f"{label}: {exc}") from exc
        self.commands.append(f"{label} → {result.returncode}")
        if expected is not None and result.returncode != expected:
            details = result.stderr.strip() or result.stdout.strip()
            if not details:
                details = "Sin salida."
            raise CheckError(f"{label}: esperado {expected}, recibido {result.returncode}. {details[:650]}")
        return result

    def forja(self, *args, expected=0, timeout=90):
        shown = [str(arg).replace(str(self.home), "<FORJA_HOME>").replace(str(self.temp), "<TEMP>")
                 for arg in args]
        return self.command(
            [sys.executable, "-X", "utf8", "-B", "-m", "forja", *args],
            self.root, subprocess.list2cmdline(["forja", *shown]), expected, timeout,
        )

    def openspec_fixture(self, project, *args):
        """Monta un proyecto «con OpenSpec» como lo haría un usuario externo de OpenSpec.

        `forja openspec --` solo admite diagnóstico de lectura (REV, hallazgo 4), así que el
        fixture usa el adaptador de FORJA directamente, con su estado global aislado.
        """
        code = ("import sys; from pathlib import Path; from forja.change.openspec import resolve_openspec; "
                "r = resolve_openspec().run(sys.argv[2:], cwd=Path(sys.argv[1])); "
                "sys.stdout.write(r.stdout); sys.stderr.write(r.stderr); raise SystemExit(r.returncode)")
        shown = " ".join(str(a).replace(str(self.temp), "<TEMP>") for a in args)
        return self.command([sys.executable, "-X", "utf8", "-B", "-c", code, str(project), *map(str, args)],
                            self.root, f"openspec (fixture externo) {shown}", 0, 120)

    def git(self, project, *args):
        return self.command(
            ["git", "-c", f"core.hooksPath={self.temp / 'sin-hooks'}", "-c", "core.fsmonitor=false",
             "-c", "core.autocrlf=false", "-C", project, *args],
            self.temp, f"git {' '.join(str(arg) for arg in args)}",
        ).stdout

    def change(self, action, *args, expected=0):
        return self.forja("change", action, self.name, "--root", self.project, *args, expected=expected)

    def mission(self, action, *args, expected=0):
        return self.forja("mission", action, self.name, *args, expected=expected)

    def states(self):
        with closing(sqlite3.connect(self.db.as_uri() + "?mode=ro", uri=True)) as conn:
            return dict(conn.execute("SELECT id, state FROM task ORDER BY seq"))

    def mission_status(self):
        result = json.loads(self.mission("status", "--json").stdout)
        require({task["id"]: task["state"] for task in result["tasks"]} == self.states(),
                "mission status difiere de SQLite")
        return result

    def setup(self):
        pin = read_json(self.root / "forja/change/vendor/package-lock.json")["packages"][
            f"node_modules/{PACKAGE}"]["version"]
        if self.use_global:
            npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
            require(npm is not None, "npm no está en PATH")
            result = self.command([npm, "root", "-g"], self.temp, "npm root -g")
            package = Path(result.stdout.strip()) / PACKAGE
            version = read_json(package / "package.json")["version"]
            require(version == pin and (package / "bin/openspec.js").is_file(),
                    f"OpenSpec global {version}, se requiere {pin} con bin/openspec.js")
            self.env["FORJA_OPENSPEC"] = str(package)
            source = "FORJA_OPENSPEC"
            detail = "Instalación real omitida por --openspec-from-global."
        else:
            before = json.loads(self.forja("setup", "--check", "--json", expected=None).stdout)
            installed = json.loads(self.forja("setup", "--json", timeout=340).stdout)
            source = "managed"
            require(installed["version"] == pin and installed["installation"]["source"] == source,
                    "setup no seleccionó la instalación gestionada fijada")
            was_managed = (before.get("installation") or {}).get("source") == source
            require(installed["installed"] != was_managed, "El primer setup no actuó según el estado previo")
            managed = Path(installed["managed_path"])
            inventory = snapshot(managed)
            again = json.loads(self.forja("setup", "--json", timeout=340).stdout)
            require(inventory and not again["installed"] and snapshot(managed) == inventory,
                    "La segunda instalación cambió el runtime gestionado")
            detail = "Segunda instalación sin cambios en hashes."
        checked = json.loads(self.forja("setup", "--check", "--json").stdout)
        require(checked["version"] == pin and checked["installation"]["source"] == source
                and not checked["installed"] and not checked["errors"], "Diagnóstico de runtime inesperado")
        return f"OpenSpec {pin}, Node {checked['node']['version']}, origen {source}. {detail}"

    def commit(self, project, message):
        self.git(project, "add", "-A")
        self.git(project, "-c", "user.name=FORJA E2E", "-c", "user.email=forja-e2e@example.invalid",
                 "commit", "-m", message)
        return self.git(project, "rev-parse", "HEAD").strip()

    def fixture(self, project, *, existing=False, old=False):
        project.mkdir()
        self.git(project, "init", "--initial-branch=main")
        write(project / "README.md", "# Proyecto sintético de FORJA\n")
        write(project / ".gitattributes", "* -text\n")
        if existing:
            self.openspec_fixture(project, "init", "--tools", "claude,codex", "--language", "es",
                                  "--scope", "project", "--profile", "core", "--no-animation", project)
            requirement_body = DELTA.split("## ADDED Requirements\n\n", 1)[1]
            write(project / "openspec/specs/anterior/spec.md", "# Capacidad previa\r\n\r\n## Purpose\r\n"
                  "Conservar una capacidad previa.\r\n\r\n## Requirements\r\n" + requirement_body)
            write(project / "openspec/changes/ajuste-previo/proposal.md",
                  "# Ajuste previo\r\n\r\n## Why\r\n\r\nValidar una migración de OpenSpec.\r\n\r\n"
                  "## What Changes\r\n\r\n- Añadir una capacidad de comprobación.\r\n")
            write(project / "openspec/changes/ajuste-previo/tasks.md", "## 1. Ajuste\n\n- [ ] 1.1 Revisar\n")
            write(project / "openspec/changes/ajuste-previo/specs/previa/spec.md", DELTA)
            write(project / "openspec/changes/archive/2026-01-01-anterior/proposal.md", "# Histórico\r\n")
            require(skills(project), "OpenSpec no generó skills para la migración")
        if old:
            write(project / "docs/FORJA.md", "# FORJA\r\n\r\n<!-- forja:start version -->\r\n"
                  f"Versión de FORJA: v0.3.0\r\nCommit de FORJA: {'a' * 40}\r\n"
                  "<!-- forja:end version -->\r\n\r\n## Historial\r\n\r\n"
                  "| Fecha | Versión de FORJA | Agente | Acción | Rama |\r\n"
                  "| --- | --- | --- | --- | --- |\r\n"
                  "| 01/01/2026 | v0.3.0 | manual | Adopción anterior | main |\r\n")
            write(project / "docs/HANDOFF.md", "<!-- forja:start mision-activa -->\r\n"
                  "## Misión activa\r\nReserva sintética vigente.\r\n"
                  "<!-- forja:end mision-activa -->\r\n")
        base = self.commit(project, "Estado previo")
        self.git(project, "switch", "-c", "chore/forja-adoption")
        return base

    def adopt(self, project, *args, expected=0):
        result = self.forja("adopt", project, "--json", *args, expected=expected)
        payload = json.loads(result.stdout)
        require(payload["codigo"] == result.returncode, "El código JSON de adopt difiere del proceso")
        return payload

    def new_adoption(self):
        project = self.project
        self.fixture(project)
        before = snapshot(project)
        diagnostic = self.adopt(project, expected=1)
        require(diagnostic["modo_detectado"] == "nuevo" and snapshot(project) == before
                and not self.git(project, "status", "--porcelain"),
                "El diagnóstico no detectó un proyecto nuevo o escribió en el árbol")
        first = self.adopt(project, "--apply")
        require(first["aplicado"] and (project / "openspec/config.yaml").is_file()
                and (project / "docs/FORJA.md").is_file(), "Primera adopción incompleta")
        require(not skills(project) and all(
            (project / directory / "forja/SKILL.md").is_file() for directory in SKILL_ROOTS),
            "Skills instaladas distintas de las esperadas")
        after = snapshot(project)
        status = self.git(project, "status", "--porcelain")
        second = self.adopt(project, "--apply", expected=None)
        require(snapshot(project) == after and self.git(project, "status", "--porcelain") == status,
                "La segunda aplicación alteró el árbol")
        self.commit(project, "Adopción FORJA")
        clean = self.adopt(project, "--apply")
        require(clean["modo"] == "al-dia" and not clean["acciones"]
                and snapshot(project) == after and not self.git(project, "status", "--porcelain"),
                "La repetición sobre el árbol confirmado introdujo cambios")
        require(second["codigo"] == 0,
                f"Segunda aplicación inmediata devolvió {second['codigo']} en vez de 0. "
                f"{second['error'] or second['resultado']}. Hashes intactos y tras el commit devolvió 0.")
        return "Diagnóstico sin escrituras, dos aplicaciones, hashes intactos y solo la skill forja."

    def migration(self, project, old, *, protected=False, real=False):
        prior_specs = specs(project)
        prior_skills = skills(project)
        active = active_blocks(project) if old else {}
        record_path = project / "docs/FORJA.md"
        record = record_path.read_text(encoding="utf-8-sig") if old else ""
        version = recorded_version(record)
        mode = "actualizacion" if old else "openspec" if (project / "openspec").is_dir() else "nuevo"
        flags = ("--allow-protected",) if protected else ()
        result = self.adopt(project, "--apply", *flags, expected=None)
        require(specs(project) == prior_specs, "Cambió algún archivo en openspec/specs o openspec/changes")
        remaining = skills(project)
        retired = {action["ruta"].rstrip("/") for action in result["acciones"] if action["tipo"] == "retirar"}
        conflicts = result["conflictos"]
        allowed = (result["codigo"] == 0 or result["codigo"] == 2 and real and conflicts
                   and all(not conflict["bloqueante"] for conflict in conflicts))
        require(allowed, f"adopt no completó la migración ({result['codigo']}): "
                f"{result['error'] or json.dumps(conflicts, ensure_ascii=False)[:450]}")
        require(result["modo_detectado"] == mode, f"Modo de adopción distinto de {mode}")
        require(not (remaining & retired), "Quedó alguna skill que adopt declaró retirada")
        if not real:
            require(result["aplicado"] and not remaining and prior_skills <= retired and all(prior_specs),
                    "El caso sintético no migró todas las skills o carece de specs y cambios")
        detail = f"{sum(map(len, prior_specs))} archivos de specs y cambios intactos, {len(prior_skills - remaining)} skills retiradas"
        if old:
            after = record_path.read_text(encoding="utf-8-sig")
            target = result["forja"]["version"]
            require(recorded_version(after) == target and VERSION.search(after), "Falta el bloque version vigente")
            expected = int(version != target)
            if expected:
                require(f"Commit de FORJA: {result['forja']['sha']}" in VERSION.search(after)[1],
                        "El SHA del bloque version no coincide con el de la CLI")
            before_rows, after_rows = history_rows(record), history_rows(after)
            require(len(after_rows) == len(before_rows) + expected and after_rows[:len(before_rows)] == before_rows
                    and (not expected or f"| {target} |" in after_rows[-1]),
                    f"Se esperaban {expected} filas nuevas de historial para {target}")
            require(active_blocks(project) == active, "Cambió algún bloque mision-activa")
            block_count = sum(map(len, active.values()))
            detail += f". Bloque version {target}. Filas nuevas de historial: {expected}. Bloques mision-activa intactos: {block_count}"
        if conflicts:
            detail += f". {len(conflicts)} conflictos no bloqueantes declarados por adopt"
        return detail + "."

    def synthetic_migration(self, name, old):
        project = self.temp / name
        self.fixture(project, existing=True, old=old)
        return self.migration(project, old)

    def original_state(self, original):
        return (self.git(original, "status", "--porcelain"), self.git(original, "rev-parse", "HEAD").strip())

    def real_projects(self, projects):
        for index, (label, original) in enumerate(projects, 1):
            number, title = f"2/3.{index}", f"Clon de {label}"
            self.commands = []
            try:
                project = self.temp / f"clon-{index}"
                baseline = self.original_state(original)
                try:
                    top = Path(self.git(original, "rev-parse", "--show-toplevel").strip()).resolve()
                    require(top == original, "La ruta real debe ser la raíz de un repositorio Git")
                    self.git(self.temp, "clone", "--no-hardlinks", "--no-checkout", "--", original, project)
                    self.git(project, "switch", "-c", "chore/forja-e2e", baseline[1])
                    require(self.git(project, "rev-parse", "HEAD").strip() == baseline[1]
                            and not self.git(project, "status", "--porcelain"), "El clon no coincide con HEAD o está sucio")
                    old = (project / "docs/FORJA.md").is_file()
                    number = f"{3 if old else 2}.{index}"
                    title = f"{'Actualización' if old else 'Adopción'} en clon de {label}"
                    protected = any(token in f"{label} {original}".lower() for token in PROTECTED)
                    detail = self.migration(project, old, protected=protected, real=True)
                finally:
                    require(self.original_state(original) == baseline, "Cambió status --porcelain o HEAD del original")
                    self.commands.append("original: status y HEAD idénticos")
            except (CheckError, OSError, ValueError, LookupError, TypeError) as exc:
                self.row(number, "FALLO", str(exc), self.commands, title)
            else:
                self.row(number, "OK", detail, self.commands, title)

    def rollback(self):
        project = self.temp / "rollback"
        base = self.fixture(project, existing=True)
        before = snapshot(project)
        status = self.git(project, "status", "--porcelain")
        applied = self.adopt(project, "--apply")
        require(applied["aplicado"] and snapshot(project) != before, "La migración de rollback no cambió el árbol")
        self.git(project, "checkout", "--", ".")
        self.git(project, "clean", "-fd")
        self.check_rollback(project, before, status, base)
        self.adopt(project, "--apply")
        require(self.commit(project, "Migración FORJA descartable") != base, "Falta el commit de la migración")
        self.git(project, "switch", "main")
        self.git(project, "branch", "-D", "chore/forja-adoption")
        self.check_rollback(project, before, status, base)
        require(not self.git(project, "branch", "--list", "chore/forja-adoption").strip(),
                "Todavía existe la rama de adopción")
        return f"Ambos rollbacks restauraron hashes, status y HEAD {base[:12]}. Rama de adopción borrada."

    def check_rollback(self, project, before, status, base):
        require(snapshot(project) == before and self.git(project, "status", "--porcelain") == status
                and self.git(project, "rev-parse", "HEAD").strip() == base,
                "El rollback no recuperó hashes, estado y HEAD")

    def create_change(self):
        require((self.project / "openspec/config.yaml").is_file(), "Falta la adopción para crear el cambio")
        self.change("new", "--description", "Comprobantes locales sintéticos")
        require(self.change_dir.is_dir(), "change new no creó el directorio")
        write(self.change_dir / "proposal.md", "# Comprobantes locales\n\n## Why\n\n"
              "El proyecto requiere una evidencia reproducible para comprobar su ejecución.\n\n"
              "## What Changes\n\n- Se genera un comprobante comprobable.\n\n"
              "## Capabilities\n\n### New Capabilities\n\n- `comprobantes`: comprobación local.\n\n"
              "### Modified Capabilities\n\nNinguna.\n\n## Impact\n\n"
              "Archivos locales de un proyecto sintético.\n")
        write(self.change_dir / "specs/comprobantes/spec.md", DELTA)
        write(self.tasks, TASKS)
        checked = json.loads(self.change("validate", "--json").stdout)
        require(any(item["id"] == self.name and item["valid"] for item in checked["items"]),
                "La validación estricta JSON no acreditó el cambio")
        return "Propuesta, delta y tres tareas escritos. OpenSpec validó el cambio."

    def prepare_mission(self):
        base = self.commit(self.project, "Cambio propuesto")
        batch_file = self.temp / "lote.json"
        self.change("plan", "--base-sha", base, "--write", "--output", batch_file)
        batch = read_json(batch_file)
        linked = self.tasks.read_bytes()
        require(tuple(task["id"] for task in batch) == IDS and
                [box[1].decode() for box in BOX.findall(linked)] == list(IDS),
                "El lote y las casillas no enlazan las tres tareas previstas")
        require(json.loads(self.change("plan", "--base-sha", base, "--write").stdout) == []
                and self.tasks.read_bytes() == linked, "plan duplicó tareas o cambió las casillas")
        (self.project / "evidence").mkdir()
        for index, (task, relative, content) in enumerate(zip(batch, OUTPUTS, CONTENTS)):
            task["config"] = {"outputs": [{"path": relative, "kind": "resultado"}]}
            task["depends_on"] = [IDS[index - 1]] if index else []
            if index != 1:
                task.update(agent="shell", executor="shell")
                task["config"].update(
                    cwd=".", write_root=".", timeout=30,
                    argv=[sys.executable, "-X", "utf8", "-B", "-c",
                          f"from pathlib import Path; Path({relative!r}).write_bytes({content.encode()!r})"],
                )
        manifest = self.temp / "mision.json"
        write_json(manifest, {"project_root": str(self.project), "scope_root": ".",
                              "handoff_path": "docs/HANDOFF.md", "base_sha": base})
        write_json(batch_file, batch)
        self.mission("init", "--manifest", manifest)
        self.mission("add", "--file", batch_file)
        status = self.mission_status()
        require(tuple(self.states()) == IDS
                and [task["executor"] for task in status["tasks"]] == ["shell", "manual", "shell"],
                "La cola no contiene los ejecutores previstos o el lote completo")
        return "Tres enlaces, plan repetido vacío, dos tareas shell y una revisión manual dependiente."

    def run_first(self):
        if self.in_attempt:
            raise Omitted("FORJA_MISSION_ATTEMPT está presente. Los ciclos requieren un operador fuera del intento.")
        run = self.mission("run", expected=None)
        status = self.mission_status()
        if run.returncode != 3:
            blockers = [f"{task['id']}={task['block_reason']}" for task in status["tasks"] if task["block_reason"]]
            raise CheckError(f"El ciclo devolvió {run.returncode}, se esperaba 3. "
                             f"{run.stderr.strip() or ', '.join(blockers) or run.stdout.strip()}")
        require(self.states()[IDS[0]] == "completed" and status["tasks"][1]["waiting"] == "manual"
                and (self.project / OUTPUTS[0]).read_bytes() == CONTENTS[0].encode()
                and not (self.project / OUTPUTS[2]).exists(), "El ciclo no quedó en la espera manual prevista")
        return "La primera tarea shell produjo su salida y la cola espera la revisión manual."

    def tracking(self):
        states = self.states()
        status = json.loads(self.change("status", "--json").stdout)["forja"]
        complete = sum(state == "completed" for state in states.values())
        drift = status["tasks"]["drift"]
        require(status["queue"] == dict(Counter(states.values())) and status["mission_id"] == self.name
                and status["tasks"]["linked"] == len(IDS) and len(drift["pending"]) == complete
                and not drift["conflicts"] and not drift["error"],
                "change status no refleja la misión, SQLite o las casillas por proyectar")
        self.change("sync", expected=int(bool(complete)))
        return f"SQLite y change status coinciden. Tareas completadas: {complete}. Misma deriva en sync."

    def synchronization(self):
        before = self.tasks.read_bytes()
        first_done = self.states()[IDS[0]] == "completed"
        self.change("sync", expected=int(first_done))
        require(self.tasks.read_bytes() == before, "sync informativo escribió en tasks.md")
        self.change("sync", "--write")
        projected = before.replace(b"- [ ]", b"- [x]", 1) if first_done else before
        require(self.tasks.read_bytes() == projected, "sync modificó bytes fuera de la primera casilla")
        require(self.states()[IDS[1]] != "completed", "La tarea que debe provocar el conflicto ya está cerrada")
        # Restaura la casilla pendiente para comprobar que el conflicto impide incluso una escritura parcial.
        conflict = before.replace(b"- [ ] 1.2", b"- [x] 1.2", 1)
        require(conflict != before, "No se pudo provocar el conflicto")
        write(self.tasks, conflict)
        try:
            result = self.change("sync", "--write", expected=2)
            require("Conflictos" in result.stderr and self.tasks.read_bytes() == conflict,
                    "sync no detectó la casilla manual o escribió ante el conflicto")
        finally:
            write(self.tasks, projected)
        if not first_done:
            raise Omitted("Conflicto 2 sin escritura verificado. La proyección 1 → 0 requiere una tarea completada.")
        return "1 sin escritura, 0 marcando únicamente la primera casilla, y conflicto 2 sin escribir."

    def reject_archive(self):
        before = self.tasks.read_bytes()
        prior_specs = snapshot(self.project / "openspec/specs")
        result = self.change("archive", expected=2)
        require("Tareas enlazadas sin completar" in result.stderr and self.tasks.read_bytes() == before
                and snapshot(self.project / "openspec/specs") == prior_specs,
                "El archivo no rechazó las tareas abiertas sin alterar el cambio y las specs")
        return "La puerta rechazó la cola abierta (2)."

    def recover(self):
        before = self.states()
        require(any(state != "completed" for state in before.values()), "La pausa requiere trabajo pendiente")
        self.mission("pause", "--reason", "Interrupción sintética")
        require(self.mission_status()["paused"] and self.states() == before,
                "La pausa no persistió al consultar en otro proceso")
        if self.in_attempt:
            self.mission("resume", "--reason", "Reapertura de la prueba")
            require(not self.mission_status()["paused"], "La reapertura no persistió en SQLite")
            raise Omitted("Pausa y reapertura persistieron en procesos nuevos. Los ciclos requieren un operador externo.")
        require(before[IDS[0]] == "completed", "La primera tarea no terminó antes de la recuperación")
        write(self.project / OUTPUTS[1], CONTENTS[1])
        self.mission("start", IDS[1])
        self.mission("complete", IDS[1], "--evidence", OUTPUTS[1])
        self.mission("run", expected=3)
        require(self.mission_status()["paused"] and self.states()[IDS[2]] != "completed"
                and not (self.project / OUTPUTS[2]).exists(), "Se ejecutó trabajo nuevo durante la pausa")
        self.mission("resume", "--reason", "Reanudar la admisión")
        require(not self.mission_status()["paused"], "El estado de reapertura no persistió")
        self.mission("run")
        require(set(self.states().values()) == {"completed"}
                and (self.project / OUTPUTS[2]).read_bytes() == CONTENTS[2].encode(),
                "La reapertura no completó la tarea pendiente y su salida")
        return "La pausa persistió. El ciclo pausado no admitió la última tarea y resume + run cerraron las tres."

    def evidence(self):
        hashes = {path: digest(self.project / path) for path in OUTPUTS}
        for producer, consumer, path in zip(IDS, IDS[1:], OUTPUTS):
            handoff = json.loads(self.mission("handoff", consumer).stdout)
            refs = handoff["references"]
            require(not handoff["missing_outputs"] and len(refs) == 1,
                    f"Faltan referencias en el handoff de {consumer}")
            ref = refs[0]
            require(ref["task_id"] == producer and ref["path"] == path and ref["status"] == "current"
                    and ref["issue"] is None and ref["sha256"] == hashes[path],
                    f"La referencia {path} no coincide con su SHA-256 vigente")
        self.check_report(hashes)
        return "Dos referencias de entrada en handoff y tres salidas en report con SHA-256 recalculados y vigentes."

    def check_report(self, hashes):
        report = html.unescape(self.mission("report").stdout)
        evidence_lines = [line for line in report.splitlines() if "Evidencia #" in line]
        require(self.name in report and len(evidence_lines) == len(hashes) and all(
            any(path in line and f"SHA-256 {value}" in line and "vigente al consultar" in line
                for line in evidence_lines) for path, value in hashes.items()
        ), "El informe no registra las tres evidencias vigentes con sus SHA-256")
        return report

    def archive(self):
        self.change("archive")
        archived = list((self.project / "openspec/changes/archive").glob(f"*-{self.name}"))
        require(not self.change_dir.exists() and len(archived) == 1, "El cambio no se movió a un archivo fechado")
        updated = (self.project / "openspec/specs/comprobantes/spec.md").read_text(encoding="utf-8")
        require(all(part in updated for part in (PURPOSE, REQUIREMENT, SCENARIO)),
                "El propósito, requisito o escenario del delta no llegó a la spec vigente")
        self.archived = archived[0]
        self.forja("change", "validate", "--all", "--root", self.project)
        return "La puerta rechazó la cola abierta (2). Al terminar, archivo 0, delta incorporado y validación total 0."

    def history(self):
        report = self.check_report({path: digest(self.project / path) for path in OUTPUTS})
        require(all(f"### {task} · completed" in report for task in IDS), "El report histórico perdió tareas")
        self.commit(self.project, "Resultados y archivo del cambio")
        base = self.mission_status()["base_sha"]
        previous = (self.change_dir / "proposal.md").relative_to(self.project).as_posix()
        archived = (self.archived / "proposal.md").relative_to(self.project).as_posix()
        self.git(self.project, "merge-base", "--is-ancestor", base, "HEAD")
        self.git(self.project, "cat-file", "-e", f"{base}:{previous}")
        self.git(self.project, "cat-file", "-e", f"HEAD:{archived}")
        require(not self.git(self.project, "status", "--porcelain"), "Árbol sucio tras confirmar el archivo")
        return "Cambio archivado, informe histórico legible y ambos caminos trazables en Git."

    def authority(self):
        tasks = self.archived / "tasks.md"
        content = tasks.read_bytes()
        pairs = [(marked == b"x", [task.strip() for task in ids.decode().split(",")])
                 for marked, ids in BOX.findall(content)]
        states = self.states()
        require(len(pairs) == len(re.findall(rb"^- \[[ x]\]", content, re.M)) == len(IDS)
                and Counter(task for _, group in pairs for task in group) == Counter(states.keys())
                and all(marked == all(states[task] == "completed" for task in group) for marked, group in pairs),
                "Una casilla archivada difiere del estado de sus tareas en SQLite")
        require(not skills(self.project), "Quedan skills openspec* o .openspec-target")
        inventory = snapshot(self.project)
        other_state = [path for path in inventory if path != tasks.relative_to(self.project).as_posix()
                       and Path(path).suffix == ".md"
                       and re.search(rb"(?m)^\s*[-*+] \[[ xX]\]", (self.project / path).read_bytes())]
        require(not other_state and list(self.db.parent.glob("*.sqlite3")) == [self.db]
                and not any(Path(path).suffix in {".sqlite", ".sqlite3", ".db"} for path in inventory),
                f"Hay otro registro de estado en el escenario: {other_state}")
        direct = re.compile(r"\bopenspec\s+(?:new|init|update|archive|validate|status|instructions|config)\b"
                            r"|/opsx(?::|\s)|\bopenspec-(?:propose|apply|archive)\b", re.I)
        for relative in ("AGENTS.md", "CLAUDE.md", "openspec/config.yaml",
                         *(f"{root}/forja/SKILL.md" for root in SKILL_ROOTS)):
            guide = (self.project / relative).read_text(encoding="utf-8")
            if relative.endswith(".yaml"):
                guide = "\n".join(line for line in guide.splitlines() if not line.lstrip().startswith("#"))
            require("forja change" in guide, f"{relative} no remite a forja change")
            for section in re.split(r"^#{2,6} +", guide, flags=re.M):
                if section.startswith("Prohibido\n"):
                    continue
                for sentence in re.split(r"(?<=[.!?])\s+|\n\s*\n", section):
                    if direct.search(sentence):
                        require(re.search(r"\b(?:no|nadie|nunca|ni)\b", sentence, re.I),
                                f"{relative} prescribe un flujo OpenSpec directo: {sentence.strip()[:160]}")
        return "Proyección cotejada con SQLite, una sola base, sin lista paralela ni instrucciones directas en las guías comprobadas."

    def omit(self, numbers, reason):
        for number in numbers:
            self.row(number, "OMITIDO", reason)

    def suite(self, projects):
        setup = self.step("0", self.setup)
        self.omit(("6a",), "La acreditación de Claude y Codex corresponde al informe final de ingenieria-unificada. "
                  "Este recorrido usa shell y un cierre manual.")
        if setup != "OK":
            self.omit((number for number in TITLES if number not in ("0", "6a")),
                      "No se verificó la instalación requerida de OpenSpec.")
            for index, (label, _) in enumerate(projects, 1):
                self.row(f"2/3.{index}", "OMITIDO", "OpenSpec no disponible.", title=f"Clon de {label}")
            return
        self.step("1", self.new_adoption)
        self.step("2", lambda: self.synthetic_migration("con-openspec", False))
        self.step("3", lambda: self.synthetic_migration("forja-anterior", True))
        self.real_projects(projects)
        self.step("14", self.rollback)
        if self.step("4", self.create_change) != "OK":
            self.omit(("5", "6", "7", "8", "9", "10", "11", "12", "13"), "El cambio no quedó validado.")
            return
        if self.step("5", self.prepare_mission) != "OK":
            self.omit(("6", "7", "8", "9", "10", "11", "12", "13"), "La misión de prueba no quedó registrada.")
            return

        self.step("6", self.run_first)
        self.step("7", self.tracking)
        self.step("10", self.synchronization)
        self.commands = []
        archive_error = None
        try:
            self.reject_archive()
        except (CheckError, OSError, ValueError) as exc:
            archive_error = str(exc)
        archive_commands = self.commands

        finished = self.step("8", self.recover) == "OK"
        if finished:
            self.step("9", self.evidence)
        else:
            self.omit(("9",), "La cola no completó las evidencias del recorrido.")

        def finish_archive():
            if archive_error:
                raise CheckError(archive_error)
            if not finished:
                raise Omitted("Archivo con tareas abiertas rechazado (2). Falta terminar la cola para archivar y cotejar el delta.")
            return self.archive()

        if self.step("11", finish_archive, prior=archive_commands) == "OK":
            self.step("12", self.history)
            self.step("13", self.authority)
        else:
            self.omit(("12", "13"), "Falta completar y archivar el cambio de prueba.")


def report(kit, keep, real_count):
    def cell(value):
        return html.escape(value, quote=False).replace("|", "&#124;").replace("\n", " ")

    counts = Counter(row[2] for row in kit.rows)
    lines = [
        "# Recorridos integrales de FORJA v0.6.0", "",
        f"- Candidata: {kit.root} · SHA {_candidate_sha(kit.root)}",
        f"- Proyectos reales solicitados: {real_count}.",
        f"- Temporales: {kit.temp if keep else 'limpieza al salir'}.",
        f"- Totales: {counts['OK']} OK, {counts['FALLO']} FALLO, {counts['OMITIDO']} OMITIDO.", "",
        "| Nº | Recorrido | Resultado | Evidencia |",
        "| --- | --- | --- | --- |",
    ]
    for number, title, result, detail, commands in sorted(
        kit.rows, key=lambda row: (int(re.match(r"\d+", row[0])[0]), row[0])
    ):
        evidence = "<br>".join([cell(detail), *(cell(command) for command in commands)])
        lines.append(f"| {number} | {cell(title)} | {result} | {evidence} |")
    return "\n".join(lines) + "\n"


def _candidate_sha(root):
    """SHA de la candidata ejecutada y si el árbol tenía cambios sin confirmar (REV3-2)."""
    run = lambda *a: subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True).stdout.strip()
    dirty = run("status", "--porcelain", "--untracked-files=no")
    return f"{run('rev-parse', 'HEAD')}{' (con cambios sin confirmar en archivos versionados)' if dirty else ''}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forja-root", required=True, type=Path, help="raíz de la candidata")
    parser.add_argument("--out", required=True, type=Path, help="ruta del informe Markdown")
    parser.add_argument("--forja-home", type=Path, help="FORJA_HOME explícito, por defecto un temporal")
    parser.add_argument("--openspec-from-global", action="store_true", help="usar OpenSpec npm global de la versión fijada")
    parser.add_argument("--real-project", action="append", default=[], metavar="NOMBRE=RUTA",
                        help="clonar y migrar un proyecto local, repetible")
    parser.add_argument("--keep", action="store_true", help="conservar el directorio temporal de la ejecución")
    args = parser.parse_args()
    root = args.forja_root.resolve()
    out = args.out.resolve()
    home = args.forja_home.resolve() if args.forja_home is not None else None
    if not (root / "forja/__main__.py").is_file():
        parser.error("--forja-root debe contener el paquete de la candidata")

    projects = []
    for value in args.real_project:
        label, separator, path = value.partition("=")
        if not separator or not label.strip() or not path.strip():
            parser.error("--real-project requiere NOMBRE=RUTA")
        projects.append((label.strip(), Path(path).resolve()))
    originals = [original for _, original in projects]
    if any(out.is_relative_to(original) or (home is not None and home.is_relative_to(original))
           for original in originals):
        parser.error("--out y --forja-home deben estar fuera de los proyectos originales")
    if home is not None and home.is_relative_to(root):
        parser.error("--forja-home debe estar fuera de la candidata")
    temp_base = Path(tempfile.gettempdir()).resolve()
    if any(temp_base.is_relative_to(project) for project in [root, *originals]):
        parser.error("El directorio temporal del sistema debe estar fuera de los repositorios")
    if ".git" in {part.lower() for part in out.parts}:
        parser.error("--out no puede apuntar a metadatos Git")

    temporary = Path(tempfile.mkdtemp(prefix="forja-v060-")).resolve()
    try:
        kit = Kit(root, temporary, home or temporary / "forja-home", args.openspec_from_global)
        kit.suite(projects)
        write(out, report(kit, args.keep, len(projects)))
        print(out)
        return int(any(row[2] == "FALLO" for row in kit.rows))
    finally:
        if not args.keep:
            clear_temporary(temporary)


if __name__ == "__main__":
    sys.exit(main())
