"""forja adopt: adopción, actualización y migración deterministas de un proyecto (D5).

Sin ``--apply`` es un diagnóstico sin escrituras. Con ``--apply`` y acciones pendientes exige un
repositorio Git con el árbol limpio y escribe solo dentro del proyecto, en rutas no ignoradas, de
modo que Git basta para deshacerlo. Antes de cada escritura o eliminación comprueba que el archivo
conserva los bytes leídos al planificar. Nunca toca ``openspec/specs``, ``openspec/changes`` ni los
bloques ``mision-activa``. Fuera del proyecto solo escribe el directorio temporal donde se genera la
referencia de las skills de OpenSpec, que se borra al terminar, y el área aislada de OpenSpec bajo
el directorio de FORJA (configuración y datos globales del CLI).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from datetime import date
import hashlib
import inspect
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
from typing import Callable, Protocol

from forja import __version__
from forja.change.openspec import OpenSpecError, read_pin, resolve_openspec


FORJA_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = FORJA_ROOT / "templates"

EXIT_OK, EXIT_PENDING, EXIT_CONFLICT, EXIT_PRECONDITION = 0, 1, 2, 3
RESULTS = {EXIT_OK: "al día", EXIT_PENDING: "cambios pendientes",
           EXIT_CONFLICT: "conflictos que exigen decisión", EXIT_PRECONDITION: "precondición incumplida"}

PROTECTED = ("nensgo", "brunomath", "callejero")
SKILL_ROOTS = (".claude/skills", ".agents/skills")
SKILL_TARGETS = (".claude/skills/forja/SKILL.md", ".agents/skills/forja/SKILL.md")
OPENSPEC_TARGET = ".agents/skills/.openspec-target"
FORBIDDEN = ("openspec/specs", "openspec/changes")
KNOWN_BLOCK_IDS = frozenset({"discovery", "agents", "claude", "mision-activa", "version"})
PRESERVED_HEADING = "## Bloques anteriores preservados por forja adopt"
INIT_ARGS = ["init", "--tools", "none", "--language", "es", "--scope", "project", "--no-animation"]
REFERENCE_ARGS = ["init", "--tools", "claude,codex", "--language", "es", "--scope", "project", "--no-animation"]
# Archivos que deja ``init --tools none`` en la versión fijada (A0). Se prevalidan antes de ejecutarlo.
INIT_OUTPUTS = ("openspec/config.yaml", "openspec/specs/.gitkeep", "openspec/changes/archive/.gitkeep")
RECOVERY = "Recupera el árbol con git restore y git clean."

# SHA-256 (finales de línea LF) de versiones publicadas anteriores de la skill forja. Una skill
# instalada que coincide con una de ellas se sustituye sin conflicto. v0.6.0 es la primera.
KNOWN_SKILL_SHA256: frozenset[str] = frozenset()

_MARK = re.compile(r"^\s*<!--\s*forja:(start|end)(?=\s|-->|$)(.*)$")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_PLACEHOLDER = re.compile(r"\{\{(.+?)\}\}")
_VERSION_IN_TEXT = re.compile(r"v?\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.\-]+)?")


class OpenSpecRunner(Protocol):
    def run(self, args: list[str], *, cwd: Path) -> subprocess.CompletedProcess[str]: ...


class AdoptError(Exception):
    """Precondición incumplida o fallo que impide continuar (código 3)."""


@dataclass(frozen=True)
class ForjaInfo:
    version: str
    sha: str
    date: str
    dirty: bool = False


@dataclass
class Action:
    tipo: str
    ruta: str
    detalle: str

    def as_dict(self) -> dict:
        return {"tipo": self.tipo, "ruta": self.ruta, "detalle": self.detalle}


@dataclass
class Conflict:
    tipo: str
    ruta: str
    detalle: str
    bloqueante: bool

    def as_dict(self) -> dict:
        return {"tipo": self.tipo, "ruta": self.ruta, "detalle": self.detalle,
                "bloqueante": self.bloqueante}


@dataclass
class Plan:
    root: Path
    mode: str
    forja: ForjaInfo
    openspec_version: str | None
    run_init: bool = False
    writes: dict[str, bytes] = field(default_factory=dict)
    deletes: list[str] = field(default_factory=list)
    # Bytes en disco de cada ruta de writes/deletes al planificar (None si no existía).
    originals: dict[str, bytes | None] = field(default_factory=dict)
    actions: list[Action] = field(default_factory=list)
    conflicts: list[Conflict] = field(default_factory=list)
    pending: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def blocking(self) -> bool:
        return any(c.bloqueante for c in self.conflicts)


# ---------------------------------------------------------------------------------------------
# Utilidades de texto


def _lf(data: bytes | str) -> str:
    text = data.decode("utf-8") if isinstance(data, bytes) else data
    return text.replace("\r\n", "\n")


def _newline(text: str) -> str:
    crlf = text.count("\r\n")
    return "\r\n" if crlf and crlf * 2 >= text.count("\n") else "\n"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Block:
    ident: str
    start: int
    end: int


def scan_blocks(text: str) -> tuple[list[Block], list[str]]:
    """Bloques ``forja:start``/``forja:end`` fuera de bloques de código y problemas de marcas."""
    blocks: list[Block] = []
    problems: list[str] = []
    fence: tuple[str, int] | None = None
    open_block: tuple[str, int] | None = None
    for index, line in enumerate(text.splitlines()):
        if fence_match := _FENCE.match(line):
            marker = fence_match.group(1)
            if fence is None:
                fence = (marker[0], len(marker))
            elif marker[0] == fence[0] and len(marker) >= fence[1] and not fence_match.group(2).strip():
                fence = None
            continue
        if fence is not None:
            continue
        match = _MARK.match(line)
        if not match:
            continue
        kind, rest = match.group(1), match.group(2).strip()
        number = index + 1
        if not rest.endswith("-->"):
            problems.append(f"línea {number}: marca forja:{kind} sin cierre de comentario «-->»")
            continue
        tokens = rest[:-3].split()
        ident = tokens[0] if tokens else ""
        if not ident:
            problems.append(f"línea {number}: marca forja:{kind} sin identificador")
            continue
        if ident not in KNOWN_BLOCK_IDS:
            problems.append(f"línea {number}: identificador desconocido «{ident}»")
            continue
        if kind == "start":
            if open_block is not None:
                problems.append(f"línea {number}: inicio de «{ident}» dentro del bloque «{open_block[0]}» "
                                f"abierto en la línea {open_block[1] + 1}")
                continue
            open_block = (ident, index)
        elif open_block is None:
            problems.append(f"línea {number}: cierre de «{ident}» sin inicio")
        elif open_block[0] != ident:
            problems.append(f"línea {number}: el bloque «{open_block[0]}» se cierra con otro identificador "
                            f"(«{ident}»)")
            open_block = None
        else:
            blocks.append(Block(ident, open_block[1], index))
            open_block = None
    if open_block is not None:
        problems.append(f"línea {open_block[1] + 1}: bloque «{open_block[0]}» sin cierre")
    seen: dict[str, int] = {}
    for block in blocks:
        seen[block.ident] = seen.get(block.ident, 0) + 1
    problems.extend(f"bloque «{ident}» duplicado ({count} veces)" for ident, count in seen.items() if count > 1)
    return blocks, problems


def _find(blocks: list[Block], ident: str) -> Block | None:
    return next((b for b in blocks if b.ident == ident), None)


def _block_text(template_lf: str, ident: str) -> str:
    blocks, problems = scan_blocks(template_lf)
    block = _find(blocks, ident)
    if problems or block is None:
        raise AdoptError(f"La plantilla no tiene un bloque «{ident}» válido: {problems}")
    lines = template_lf.splitlines(keepends=True)
    text = "".join(lines[block.start:block.end + 1])
    return text if text.endswith("\n") else text + "\n"


def _render(template_lf: str, values: dict[str, str]) -> str:
    def replace(match: re.Match) -> str:
        key = match.group(1)
        return values[key] if key in values else f"PENDIENTE: {key}"
    return _PLACEHOLDER.sub(replace, template_lf)


def _outside_blocks(text: str) -> str:
    blocks, _ = scan_blocks(text)
    lines = text.splitlines(keepends=True)
    inside = {i for b in blocks for i in range(b.start, b.end + 1)}
    return "".join(line for i, line in enumerate(lines) if i not in inside)


def _heading(lines: list[str], matches: Callable[[str], bool]) -> int | None:
    """Índice de la primera línea fuera de bloques de código y de bloques FORJA que cumple ``matches``.

    ``lines`` procede de ``splitlines(keepends=True)``, con la misma numeración que ``scan_blocks``.
    """
    blocks, _ = scan_blocks("".join(lines))
    inside = {i for b in blocks for i in range(b.start, b.end + 1)}
    fence = None
    for index, raw in enumerate(lines):
        line = raw.rstrip("\r\n")
        if match := _FENCE.match(line):
            marker = match.group(1)
            if fence is None:
                fence = (marker[0], len(marker))
            elif marker[0] == fence[0] and len(marker) >= fence[1] and not match.group(2).strip():
                fence = None
            continue
        if fence is None and index not in inside and matches(line):
            return index
    return None


def _mision_blocks(data: bytes | None) -> list[bytes]:
    """Bytes literales de cada bloque ``mision-activa`` de ``data``, en orden."""
    if data is None:
        return []
    text = data.decode("utf-8", errors="surrogateescape")
    blocks, _ = scan_blocks(text)
    lines = text.splitlines(keepends=True)
    return ["".join(lines[b.start:b.end + 1]).encode("utf-8", errors="surrogateescape")
            for b in blocks if b.ident == "mision-activa"]


# ---------------------------------------------------------------------------------------------
# Git y proyecto


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, encoding="utf-8",
                              errors="replace", stdin=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise AdoptError(f"No se pudo ejecutar git: {exc}") from exc


def current_forja_info() -> ForjaInfo:
    head = _git(FORJA_ROOT, "rev-parse", "HEAD")
    sha = head.stdout.strip() if head.returncode == 0 and head.stdout.strip() else "desconocido"
    status = _git(FORJA_ROOT, "status", "--porcelain")
    dirty = status.returncode == 0 and bool(status.stdout.strip())
    return ForjaInfo(f"v{__version__}", sha, date.today().strftime("%d/%m/%Y"), dirty)


class Project:
    """Vista del proyecto con escrituras planificadas superpuestas al disco."""

    def __init__(self, root: Path):
        self.root = root
        listed = _git(root, "ls-files", "-z")
        self.tracked = {p for p in listed.stdout.split("\0") if p}
        visible = _git(root, "ls-files", "-z", "-co", "--exclude-standard")
        self.visible = sorted({p for p in visible.stdout.split("\0") if p})
        self.overlay: dict[str, bytes | None] = {}
        # Primera lectura de cada ruta en disco: la base que autoriza escribirla o eliminarla.
        self.disk: dict[str, bytes | None] = {}

    def path(self, rel: str) -> Path:
        return self.root.joinpath(*PurePosixPath(rel).parts)

    def disk_bytes(self, rel: str) -> bytes | None:
        if rel not in self.disk:
            path = self.path(rel)
            self.disk[rel] = path.read_bytes() if path.is_file() else None
        return self.disk[rel]

    def read(self, rel: str) -> bytes | None:
        if rel in self.overlay:
            return self.overlay[rel]
        return self.disk_bytes(rel)

    def ignored(self, rel: str) -> bool:
        return _git(self.root, "check-ignore", "-q", "--", rel).returncode == 0


def _protected_hits(root: Path) -> list[str]:
    names = {root.name}
    common = _git(root, "rev-parse", "--git-common-dir")
    if common.returncode == 0 and common.stdout.strip():
        common_dir = Path(common.stdout.strip())
        common_dir = common_dir if common_dir.is_absolute() else (root / common_dir)
        common_dir = common_dir.resolve()
        names.add(common_dir.parent.name if common_dir.name.lower() == ".git" else common_dir.name)
    hits = [f"carpeta «{name}»" for name in sorted(names) if any(p in name.lower() for p in PROTECTED)]
    remotes = _git(root, "config", "--get-regexp", r"^remote\..*\.url$")
    for line in remotes.stdout.splitlines():
        key, _, url = line.partition(" ")
        if any(p in url.lower() for p in PROTECTED):
            hits.append(f"remoto «{key.split('.')[1] if key.count('.') >= 2 else key}»")
    return hits


def check_preconditions(path: Path, *, allow_protected: bool) -> Path:
    """Raíz de un repositorio Git no protegido. El árbol limpio se exige después, si hay acciones."""
    if not path.is_dir():
        raise AdoptError(f"La ruta no existe o no es una carpeta: {path}")
    top = _git(path, "rev-parse", "--show-toplevel")
    if top.returncode != 0 or not top.stdout.strip():
        raise AdoptError(f"{path} no es un repositorio Git con árbol de trabajo")
    root = Path(top.stdout.strip()).resolve()
    if not os.path.samefile(root, path):
        raise AdoptError(f"RUTA debe ser la raíz del repositorio ({root}), no una subcarpeta")
    hits = _protected_hits(root)
    if hits and not allow_protected:
        raise AdoptError(f"Proyecto protegido ({', '.join(hits)}): solo se adopta por orden expresa de "
                         "Dirección, con --allow-protected")
    return root


def check_clean(root: Path) -> None:
    status = _git(root, "status", "--porcelain", "--untracked-files=all")
    if status.returncode != 0:
        raise AdoptError(f"git status falló: {status.stderr.strip()}")
    if status.stdout.strip():
        count = len(status.stdout.strip().splitlines())
        raise AdoptError(f"El árbol tiene {count} cambios sin confirmar: --apply exige el árbol limpio "
                         "cuando hay acciones que aplicar")


# ---------------------------------------------------------------------------------------------
# Plantillas


@dataclass(frozen=True)
class Templates:
    skill: str
    agents_file: str
    claude_file: str
    forja_file: str
    handoff_file: str
    brief_file: str
    review_file: str
    config_file: str

    @classmethod
    def load(cls, base: Path = TEMPLATES) -> "Templates":
        def read(*parts: str) -> str:
            return _lf(base.joinpath(*parts).read_bytes())
        return cls(
            read("skills", "forja", "SKILL.md"), read("project", "AGENTS.md"), read("project", "CLAUDE.md"),
            read("project", "docs", "FORJA.md"), read("project", "docs", "HANDOFF.md"),
            read("project", "coordination", "BRIEF.md"), read("project", "coordination", "REVIEW.md"),
            read("project", "openspec", "config.yaml"),
        )

    @property
    def agents_block(self) -> str:
        return _block_text(self.agents_file, "agents")

    @property
    def claude_block(self) -> str:
        return _block_text(self.claude_file, "claude")

    def version_block(self, info: ForjaInfo) -> str:
        return _render(_block_text(self.forja_file, "version"),
                       {"VERSION": info.version, "SHA": info.sha, "FECHA": info.date})


# ---------------------------------------------------------------------------------------------
# Planificación


class Planner:
    def __init__(self, root: Path, *, templates: Templates, forja: ForjaInfo,
                 openspec: Callable[[], OpenSpecRunner], known_skill_hashes: frozenset[str]):
        self.project = Project(root)
        self.root = root
        self.t = templates
        self.forja = forja
        self._openspec_factory = openspec
        self._openspec: OpenSpecRunner | None = None
        self.known_skill_hashes = known_skill_hashes
        try:
            pin = read_pin().version
        except OpenSpecError:
            pin = None
        has_forja = (root / "docs" / "FORJA.md").is_file()
        has_openspec = (root / "openspec").exists()
        mode = "actualizacion" if has_forja else "openspec" if has_openspec else "nuevo"
        self.plan = Plan(root, mode, forja, pin)
        self.changed: dict[str, list[str]] = {}
        self.preserved: list[tuple[str, str]] = []
        self.created_handoff = False
        self.created_coordination = False

    # -- infraestructura -------------------------------------------------------------------

    def runner(self) -> OpenSpecRunner:
        if self._openspec is None:
            try:
                self._openspec = self._openspec_factory()
            except OpenSpecError as exc:
                raise AdoptError(f"OpenSpec fijado no disponible: {exc}") from exc
        return self._openspec

    def conflict(self, tipo: str, ruta: str, detalle: str, *, bloqueante: bool) -> None:
        self.plan.conflicts.append(Conflict(tipo, ruta, detalle, bloqueante))

    def ignored_target(self, rel: str, why: str) -> bool:
        """Registra como bloqueante un destino ignorado por Git. Devuelve si lo está."""
        if not self.project.ignored(rel):
            return False
        if not any(c.tipo == "ruta-ignorada" and c.ruta == rel for c in self.plan.conflicts):
            self.conflict("ruta-ignorada", rel, f"Ruta ignorada por Git que adopt tendría que {why}: Git no "
                          "podría versionarla ni deshacer el cambio. Quita la regla de ignorado o resuélvelo a "
                          "mano. No se escribe nada hasta resolverlo", bloqueante=True)
        return True

    def write(self, rel: str, text: str, tipo: str, detalle: str) -> None:
        data = text.encode("utf-8")
        if rel not in self.plan.writes:
            exists = self.project.read(rel) is not None
            if self.ignored_target(rel, "modificar" if exists else "crear"):
                return
        self.project.overlay[rel] = data
        self.plan.writes[rel] = data
        if rel not in self.changed:
            self.plan.actions.append(Action(tipo, rel, detalle))
            self.changed[rel] = [detalle]
        else:
            self.changed[rel].append(detalle)
            action = next(a for a in self.plan.actions if a.ruta == rel)
            action.detalle = "; ".join(self.changed[rel])

    def text(self, rel: str) -> str | None:
        data = self.project.read(rel)
        if data is None:
            return None
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError:
            self.conflict("codificacion", rel, "No es UTF-8 válido: adopt no lo modifica", bloqueante=True)
            return None

    # -- pasos -------------------------------------------------------------------------------

    def build(self) -> Plan:
        openspec_dir = self.root / "openspec"
        if openspec_dir.exists() and not openspec_dir.is_dir():
            self.conflict("openspec", "openspec", "Existe un archivo openspec que no es una carpeta",
                          bloqueante=True)
        elif not openspec_dir.exists():
            self.plan.run_init = True
            self.runner()  # el diagnóstico anticipa si --apply podrá inicializar
            for rel in INIT_OUTPUTS:
                self.ignored_target(rel, "crear con openspec init")
            self.plan.actions.append(Action(
                "openspec-init", "openspec/",
                f"openspec init {' '.join(INIT_ARGS[1:])} (OpenSpec {self.plan.openspec_version or '?'})"))
            self.changed["openspec/"] = []
            self.write("openspec/config.yaml", self.t.config_file, "crear",
                       "configuración curada de FORJA (sustituye a la generada por init)")
        self.install_skill()
        self.retire_openspec_skills()
        self.blocks()
        self.handoff_and_coordination()
        self.forja_record()
        self.check_preserved()
        self.pendings()
        for rel in [*self.plan.writes, *self.plan.deletes]:
            self.plan.originals[rel] = self.project.disk_bytes(rel)
        self.check_mision_activa()
        return self.plan

    def check_preserved(self) -> None:
        """Una sustitución de bloque solo se aplica si su copia queda en la sección de preservados."""
        if not self.preserved:
            return
        data = self.project.read("docs/FORJA.md")
        try:
            final = _lf(data) if data is not None else ""
        except UnicodeDecodeError:
            final = ""
        section = final.split(PRESERVED_HEADING, 1)[1] if PRESERVED_HEADING in final else None
        for rel, inner in self.preserved:
            if section is None or inner not in section:
                self.conflict("preservacion", rel, "No se puede guardar en docs/FORJA.md la copia del bloque "
                              "anterior: el bloque no se sustituye y no se escribe nada hasta resolverlo",
                              bloqueante=True)

    def check_mision_activa(self) -> None:
        """Detiene la adopción si el plan alterase algún bloque mision-activa existente."""
        for rel, before in self.plan.originals.items():
            if before is None:
                continue
            after = self.plan.writes.get(rel)
            if _mision_blocks(before) != _mision_blocks(after):
                raise AdoptError(f"El plan alteraría un bloque mision-activa de {rel}: adopt se detiene sin "
                                 "escribir nada")

    def install_skill(self) -> None:
        template = self.t.skill
        for rel in SKILL_TARGETS:
            data = self.project.read(rel)
            if data is None:
                self.write(rel, template, "crear", "skill forja")
                continue
            try:
                current = _lf(data)
            except UnicodeDecodeError:
                current = None
            if current == template:
                continue
            if current is not None and _sha(current) in self.known_skill_hashes:
                self.write(rel, template, "sustituir", "skill forja de una versión anterior conocida")
            else:
                self.conflict("skill-forja", rel, "La skill forja instalada difiere de la plantilla y de las "
                              "versiones anteriores conocidas: se conserva", bloqueante=False)

    def _skill_dirs(self) -> list[str]:
        found = []
        for base in SKILL_ROOTS:
            directory = self.project.path(base)
            if directory.is_dir():
                found.extend(f"{base}/{entry.name}" for entry in sorted(directory.iterdir(), key=lambda e: e.name)
                             if entry.name.startswith("openspec") and (entry.is_dir() or entry.is_symlink()))
        return found

    def _reference(self) -> dict[str, bytes]:
        with tempfile.TemporaryDirectory(prefix="forja-adopt-ref-") as temp:
            target = Path(temp).resolve() / "referencia"
            target.mkdir()
            runner = self.runner()
            kwargs = {}
            if "state_dir" in inspect.signature(runner.run).parameters:
                # Estado global descartable: el diagnóstico no deja registros persistentes (REV2, 2).
                kwargs["state_dir"] = Path(temp).resolve() / "estado"
            try:
                result = runner.run([*REFERENCE_ARGS, str(target)], cwd=target, **kwargs)
            except OpenSpecError as exc:
                raise AdoptError(f"No se pudo generar la referencia de las skills de OpenSpec: {exc}") from exc
            if result.returncode != 0:
                detail = (result.stderr or result.stdout or "").strip()[:400]
                raise AdoptError(f"openspec init de referencia devolvió {result.returncode}: {detail}")
            reference = {}
            for base in SKILL_ROOTS:
                for path in sorted(target.joinpath(*base.split("/")).rglob("*")):
                    if path.is_file():
                        reference[path.relative_to(target).as_posix()] = path.read_bytes()
            return reference

    def retire_openspec_skills(self) -> None:
        dirs = self._skill_dirs()
        target_file = self.project.path(OPENSPEC_TARGET)
        if not dirs and not target_file.is_file():
            return
        reference = self._reference()
        version = self.plan.openspec_version or "fijada"
        for rel_dir in dirs:
            directory = self.project.path(rel_dir)
            if directory.is_symlink():
                self.conflict("skill-openspec", rel_dir, "Es un enlace simbólico: se conserva", bloqueante=False)
                continue
            files: dict[str, bytes] = {}
            links = False
            for current, subdirs, names in os.walk(directory):
                for name in subdirs + names:
                    links = links or Path(current, name).is_symlink()
                for name in names:
                    rel = Path(current, name).relative_to(self.root).as_posix()
                    files[rel] = self.project.disk_bytes(rel) or b""
            expected = {k: v for k, v in reference.items() if k.startswith(rel_dir + "/")}
            problem = None
            if links:
                problem = "contiene enlaces simbólicos"
            elif not expected:
                problem = f"no la genera OpenSpec {version}"
            elif set(files) != set(expected):
                extra = sorted(set(files) - set(expected))
                missing = sorted(set(expected) - set(files))
                problem = "; ".join(filter(None, [
                    f"archivos propios: {', '.join(extra)}" if extra else "",
                    f"faltan: {', '.join(missing)}" if missing else ""]))
            else:
                differ = sorted(k for k in files if files[k] != expected[k])
                if differ:
                    crlf_only = all(files[k].replace(b"\r\n", b"\n") == expected[k].replace(b"\r\n", b"\n")
                                    for k in differ)
                    problem = f"difieren de la generada: {', '.join(differ)}" + (
                        " (solo en finales de línea)" if crlf_only else "")
            if problem:
                self.conflict("skill-openspec", rel_dir, f"Skill de OpenSpec personalizada ({problem}): se "
                              "conserva; decide qué hacer con lo que tenga de propio", bloqueante=False)
                continue
            untracked = sorted(k for k in files if k not in self.project.tracked)
            if untracked:
                self.plan.notes.append(f"{rel_dir} es idéntica a la generada pero no está versionada: no se "
                                       "retira porque Git no podría restaurarla")
                continue
            for rel in sorted(files):
                self.project.overlay[rel] = None
                self.plan.deletes.append(rel)
            self.plan.actions.append(Action("retirar", rel_dir + "/",
                                            f"idéntica a la generada por OpenSpec {version}"))
        if target_file.is_file():
            if self.project.disk_bytes(OPENSPEC_TARGET) != reference.get(OPENSPEC_TARGET):
                self.conflict("skill-openspec", OPENSPEC_TARGET, "Difiere del generado por OpenSpec "
                              f"{version}: se conserva", bloqueante=False)
            elif OPENSPEC_TARGET not in self.project.tracked:
                self.plan.notes.append(f"{OPENSPEC_TARGET} no está versionado: no se retira")
            else:
                self.project.overlay[OPENSPEC_TARGET] = None
                self.plan.deletes.append(OPENSPEC_TARGET)
                self.plan.actions.append(Action("retirar", OPENSPEC_TARGET,
                                                f"idéntico al generado por OpenSpec {version}"))

    def _block(self, rel: str, ident: str, block_lf: str, whole_file_lf: str) -> None:
        text = self.text(rel)
        if text is None:
            if self.project.read(rel) is None:
                self.write(rel, whole_file_lf, "crear", f"desde la plantilla, con el bloque {ident}")
            return
        blocks, problems = scan_blocks(text)
        if problems:
            self.conflict("marcas", rel, "Marcas de FORJA mal formadas: " + "; ".join(problems) +
                          ". No se escribe nada hasta resolverlo", bloqueante=True)
            return
        nl = _newline(text)
        replacement = block_lf.replace("\n", nl)
        current = _find(blocks, ident)
        if current is None:
            new = text
            if new and not new.endswith("\n"):
                new += nl
            if new.strip():
                new += nl
            self.write(rel, new + replacement, "insertar-bloque", f"bloque {ident} al final")
            return
        lines = text.splitlines(keepends=True)
        old_block = "".join(lines[current.start:current.end + 1])
        if _lf(old_block).rstrip("\n") == block_lf.rstrip("\n"):
            return
        old_inner = _lf("".join(lines[current.start + 1:current.end]))
        new_inner = "".join(block_lf.splitlines(keepends=True)[1:-1])
        detail = f"bloque {ident} sustituido por el de la plantilla"
        if old_inner != new_inner:
            self.preserved.append((rel, old_inner))
            detail += " (contenido anterior preservado en docs/FORJA.md)"
        if not lines[current.end].endswith("\n"):
            replacement = replacement[:-len(nl)]
        self.write(rel, "".join(lines[:current.start]) + replacement + "".join(lines[current.end + 1:]),
                   "sustituir-bloque", detail)

    def blocks(self) -> None:
        self._block("AGENTS.md", "agents", self.t.agents_block, self.t.agents_file)
        self._block("CLAUDE.md", "claude", self.t.claude_block, self.t.claude_file)

    def _mision_activa_files(self) -> list[str]:
        found = []
        for rel in self.project.visible:
            if not rel.lower().endswith(".md"):
                continue
            path = self.project.path(rel)
            try:
                if path.stat().st_size > 2_000_000:
                    continue
                text = path.read_bytes().decode("utf-8", errors="replace")
            except OSError:
                continue
            if "mision-activa" in text:
                blocks, problems = scan_blocks(text)
                if _find(blocks, "mision-activa") or any("mision-activa" in p for p in problems):
                    found.append(rel)
        return found

    def _coordination_dirs(self) -> list[str]:
        dirs = set()
        for rel in self.project.visible:
            parts = rel.split("/")[:-1]
            for index, part in enumerate(parts):
                if part.lower() == "coordination":
                    dirs.add("/".join(parts[:index + 1]) + "/")
                    break
        if self.project.path("docs/coordination").is_dir():
            dirs.add("docs/coordination/")
        return sorted(dirs)

    def handoff_and_coordination(self) -> None:
        self.mision_files = self._mision_activa_files()
        self.coordination = self._coordination_dirs()
        if self.mision_files or self.coordination:
            return
        if self.project.read("docs/HANDOFF.md") is None:
            self.write("docs/HANDOFF.md", self.t.handoff_file, "crear", "handoff con «Misión activa» de plantilla")
            self.created_handoff = True
        else:
            self.plan.pending.append("docs/HANDOFF.md existe sin bloque mision-activa: añade «Misión activa» "
                                     "según la plantilla de FORJA")
        for name, content in (("BRIEF.md", self.t.brief_file), ("REVIEW.md", self.t.review_file)):
            rel = f"docs/coordination/{name}"
            if self.project.read(rel) is None:
                self.write(rel, content, "crear", "plantilla de coordinación")
                self.created_coordination = True

    def _registered_version(self, text: str | None) -> str:
        if text is None:
            return "sin registro"
        blocks, _ = scan_blocks(text)
        lines = text.splitlines()
        if block := _find(blocks, "version"):
            for line in lines[block.start + 1:block.end]:
                if match := re.search(r"Versión de FORJA:\s*(\S+)", line):
                    return match.group(1)
            return "desconocida"
        for line in lines:
            if line.lstrip().startswith("|") and "Versión de FORJA" in line:
                cells = line.split("|")
                value = "|".join(cells[2:]) if len(cells) > 2 else line
                if match := _VERSION_IN_TEXT.search(value):
                    found = match.group(0)
                    return found if found.startswith("v") else f"v{found}"
        return "desconocida"

    @staticmethod
    def _registered_sha(text: str, block: Block) -> str | None:
        for line in text.splitlines()[block.start + 1:block.end]:
            if match := re.search(r"Commit de FORJA:\s*(\S+)", line):
                return match.group(1)
        return None

    def _branch(self) -> str:
        result = _git(self.root, "symbolic-ref", "--short", "-q", "HEAD")
        return result.stdout.strip() if result.returncode == 0 and result.stdout.strip() else "PENDIENTE: rama"

    def _preserved_section(self, text: str, nl: str, registered: str) -> tuple[str, int]:
        lf_text = _lf(text)
        section = lf_text.split(PRESERVED_HEADING, 1)[1] if PRESERVED_HEADING in lf_text else ""
        added = 0
        for rel, inner in self.preserved:
            if inner and inner in section:
                continue
            if not added and PRESERVED_HEADING not in lf_text:
                if text and not text.endswith("\n"):
                    text += nl
                text += nl + PRESERVED_HEADING + nl + nl + (
                    "<!-- Copia literal de bloques agents o claude anteriores que forja adopt sustituyó. "
                    "Traslada sus datos" + nl + "     del proyecto a este archivo y borra esta sección "
                    "cuando estén trasladados. -->" + nl)
            elif text and not text.endswith("\n"):
                text += nl
            longest = max((len(m) for m in re.findall(r"`+", inner)), default=0)
            fence = "`" * max(3, longest + 1)
            body = inner if inner.endswith("\n") or not inner else inner + "\n"
            text += (nl + f"### {self.forja.date} · {rel} · versión registrada {registered}" + nl + nl +
                     fence + "text" + nl + body.replace("\n", nl) + fence + nl)
            added += 1
        return text, added

    def forja_record(self) -> None:
        rel = "docs/FORJA.md"
        data = self.project.read(rel)
        text = self.text(rel) if data is not None else None
        if data is not None and text is None:
            return
        registered = self._registered_version(text)
        if text is None:
            values = {
                "PROYECTO": self.root.name, "VERSION": self.forja.version, "SHA": self.forja.sha,
                "FECHA": self.forja.date, "RAMA": self._branch(),
                "OPENSPEC": (f"{self.plan.openspec_version or 'PENDIENTE: versión'} (fijada por FORJA) · "
                             + ("inicializado por forja adopt" if self.plan.run_init else "ya existía")),
                "HANDOFF": ("docs/HANDOFF.md" if self.created_handoff else
                            f"{self.mision_files[0]} (detectado por forja adopt)" if len(self.mision_files) == 1
                            else "PENDIENTE: archivo del handoff con «Misión activa»"),
                "COORDINACION": ("docs/coordination/" if self.created_coordination else
                                 f"{self.coordination[0]} (detectada por forja adopt)" if len(self.coordination) == 1
                                 else "PENDIENTE: carpeta de briefs y revisiones"),
                "ACCION": f"Adopción con forja adopt (modo {self.plan.mode})",
            }
            new, added = self._preserved_section(_render(self.t.forja_file, values), "\n", registered)
            detail = f"registro de FORJA {self.forja.version} con datos PENDIENTE"
            if added:
                detail += f"; {added} bloque(s) anterior(es) preservado(s)"
            self.write(rel, new, "crear", detail)
            return
        blocks, problems = scan_blocks(text)
        if problems:
            self.conflict("marcas", rel, "Marcas de FORJA mal formadas: " + "; ".join(problems) +
                          ". No se escribe nada hasta resolverlo", bloqueante=True)
            return
        nl = _newline(text)
        new = text
        details = []
        version_changed = registered != self.forja.version
        block = _find(blocks, "version")
        block_text = self.t.version_block(self.forja).replace("\n", nl)
        refresh = block is None or version_changed or (
            bool(self.plan.actions) and self._registered_sha(text, block) != self.forja.sha)
        if refresh:
            lines = new.splitlines(keepends=True)
            if block is not None:
                if not lines[block.end].endswith("\n"):
                    block_text = block_text[:-len(nl)]
                new = "".join(lines[:block.start]) + block_text + "".join(lines[block.end + 1:])
                details.append(f"bloque version ({registered} → {self.forja.version}, {self.forja.sha[:12]})")
            else:
                heading = _heading(lines, lambda line: line.startswith("# "))
                if heading is None:
                    new = block_text + nl + new
                else:
                    after = lines[heading + 1:]
                    gap = "" if after and not after[0].strip() else nl
                    head = "".join(lines[:heading + 1])
                    if not head.endswith("\n"):
                        head += nl
                    new = head + nl + block_text + gap + "".join(after)
                details.append(f"bloque version añadido ({self.forja.version}, {self.forja.sha[:12]})")
        if version_changed:
            new = self._history_row(new, nl, registered)
            details.append("fila de historial")
        new, added = self._preserved_section(new, nl, registered)
        if added:
            details.append(f"{added} bloque(s) anterior(es) preservado(s)")
        if new != text:
            self.write(rel, new, "actualizar", "; ".join(details))

    def _history_row(self, text: str, nl: str, registered: str) -> str:
        origin = (f"Actualización desde {registered}" if registered not in ("desconocida", "sin registro")
                  else "Actualización (versión anterior desconocida)")
        row = (f"| {self.forja.date} | {self.forja.version} | PENDIENTE: agente | {origin} con forja adopt | "
               f"{self._branch()} |" + nl)
        lines = text.splitlines(keepends=True)
        heading = _heading(lines, lambda line: line.strip() == "## Historial")
        if heading is None:
            if text and not text.endswith("\n"):
                text += nl
            return (text + nl + "## Historial" + nl + nl + "| Fecha | Versión de FORJA | Agente | Acción | Rama |"
                    + nl + "| --- | --- | --- | --- | --- |" + nl + row)
        index = heading + 1
        while index < len(lines) and not lines[index].strip():
            index += 1
        if index < len(lines) and lines[index].lstrip().startswith("|"):
            while index < len(lines) and lines[index].lstrip().startswith("|"):
                index += 1
            if not lines[index - 1].endswith("\n"):
                lines[index - 1] += nl
            lines.insert(index, row)
            return "".join(lines)
        table = (nl + "| Fecha | Versión de FORJA | Agente | Acción | Rama |" + nl + "| --- | --- | --- | --- | --- |"
                 + nl + row)
        lines.insert(heading + 1, table)
        return "".join(lines)

    def pendings(self) -> None:
        pending = self.plan.pending

        def final(rel: str) -> str | None:
            data = self.project.read(rel)
            try:
                return data.decode("utf-8") if data is not None else None
            except UnicodeDecodeError:
                return None

        for rel in ("AGENTS.md", "CLAUDE.md"):
            if (text := final(rel)) and (count := _outside_blocks(text).count("{{")):
                pending.append(f"{rel}: completar {count} marcador(es) {{{{…}}}} fuera del bloque de FORJA")
        for rel in ("openspec/config.yaml", "docs/HANDOFF.md"):
            if (text := final(rel)) and (count := text.count("{{")):
                pending.append(f"{rel}: completar {count} marcador(es) {{{{…}}}}")
        if (text := final("docs/FORJA.md")) is not None:
            if count := text.count("PENDIENTE:"):
                pending.append(f"docs/FORJA.md: completar {count} dato(s) «PENDIENTE: …» (lo que no se pueda "
                               "saber queda como PENDIENTE)")
            if PRESERVED_HEADING in text:
                pending.append("Trasladar los datos del proyecto del bloque anterior a FORJA.md: docs/FORJA.md "
                               f"conserva la sección «{PRESERVED_HEADING[3:]}»; bórrala cuando estén trasladados")
        if self.plan.mode == "openspec" and not self.plan.run_init and final("openspec/config.yaml") is not None:
            pending.append("openspec/config.yaml propio: incorpora solo las reglas de la plantilla de FORJA que "
                           "falten y no contradigan las suyas")
        if self.forja.dirty:
            self.plan.notes.append(f"FORJA tiene cambios sin confirmar: las plantillas aplicadas pueden no "
                                   f"corresponder al commit {self.forja.sha[:12]}")
        branch = self._branch()
        if branch in ("main", "master") and self.plan.actions:
            self.plan.notes.append(f"La rama actual es {branch}: el protocolo aplica la adopción en "
                                   "chore/forja-adoption o chore/forja-update")


# ---------------------------------------------------------------------------------------------
# Aplicación


def _safe_path(root: Path, rel: str) -> Path:
    posix = PurePosixPath(rel)
    if posix.is_absolute() or ".." in posix.parts or not posix.parts:
        raise AdoptError(f"Ruta no permitida: {rel}")
    if any(rel == f or rel.startswith(f + "/") for f in FORBIDDEN):
        raise AdoptError(f"adopt nunca escribe en {rel}")
    target = root.joinpath(*posix.parts)
    parent = target.parent
    while not parent.exists():
        parent = parent.parent
    if not parent.resolve().is_relative_to(root) or (target.is_symlink()):
        raise AdoptError(f"La ruta sale del proyecto o es un enlace simbólico: {rel}")
    return target


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(dir=path.parent, prefix=".forja-adopt-", delete=False)
    try:
        with handle:
            handle.write(data)
        os.replace(handle.name, path)
    except BaseException:
        Path(handle.name).unlink(missing_ok=True)
        raise


class ConcurrentChange(AdoptError):
    """Un archivo del plan cambió entre la planificación y su escritura o eliminación."""


def _current_bytes(path: Path) -> bytes | None:
    return path.read_bytes() if path.is_file() else None


def _revalidate(root: Path, rel: str, expected: bytes | None, done: list[str]) -> Path:
    """Ruta segura de ``rel`` si conserva ``expected``; si no, detiene la aplicación."""
    path = _safe_path(root, rel)
    if path.is_symlink() or (path.exists() and not path.is_file()) or _current_bytes(path) != expected:
        already = f" Ya se habían aplicado: {', '.join(done)}." if done else " Aún no se había escrito nada."
        raise ConcurrentChange(f"{rel} cambió después de planificar la adopción: se detiene sin seguir "
                               f"escribiendo.{already} {RECOVERY} Revisa el cambio concurrente y repite adopt.")
    return path


def execute(plan: Plan, runner: Callable[[], OpenSpecRunner]) -> None:
    root = plan.root
    expected = dict(plan.originals)
    targets = [*plan.writes, *plan.deletes]
    done: list[str] = []
    for rel in targets:
        _safe_path(root, rel)
    # Primera pasada: si algo cambió desde el diagnóstico, no se escribe nada.
    for rel in targets:
        _revalidate(root, rel, expected.get(rel), done)
    if plan.run_init:
        result = runner().run([*INIT_ARGS, str(root)], cwd=root)
        done.append("openspec init")
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "").strip()[:400]
            raise AdoptError(f"openspec init devolvió {result.returncode}: {detail}")
        status = _git(root, "status", "--porcelain", "-z", "--untracked-files=all")
        outside = [entry[3:] for entry in status.stdout.split("\0")
                   if len(entry) > 3 and not entry[3:].startswith("openspec/")]
        if status.returncode != 0 or outside:
            raise AdoptError(f"openspec init escribió fuera de openspec/: {', '.join(outside)}")
        # Lo que init acaba de generar es la nueva base de las rutas de openspec/ del plan.
        for rel in targets:
            if rel.startswith("openspec/"):
                expected[rel] = _current_bytes(_safe_path(root, rel))
    for rel, data in plan.writes.items():
        _atomic_write(_revalidate(root, rel, expected.get(rel), done), data)
        done.append(rel)
    for rel in plan.deletes:
        _revalidate(root, rel, expected.get(rel), done).unlink()
        done.append(rel)
    for rel in sorted({str(PurePosixPath(r).parent) for r in plan.deletes}, key=len, reverse=True):
        directory = root.joinpath(*PurePosixPath(rel).parts)
        while directory != root and directory.is_dir() and not any(directory.iterdir()) and not any(
            directory == root.joinpath(*PurePosixPath(base).parts) for base in SKILL_ROOTS
        ):
            directory.rmdir()
            directory = directory.parent


# ---------------------------------------------------------------------------------------------
# Punto de entrada


def run_adopt(path: Path, *, apply: bool = False, allow_protected: bool = False,
              openspec_factory: Callable[[], OpenSpecRunner] | None = None,
              forja_info: ForjaInfo | None = None, templates: Templates | None = None,
              known_skill_hashes: frozenset[str] | None = None) -> dict:
    """Diagnostica y, con ``apply``, aplica la adopción. Devuelve el informe (``codigo`` incluido)."""
    info = forja_info or current_forja_info()
    report = {"schema": "forja.adopt/1", "proyecto": str(path), "modo": None, "modo_detectado": None,
              "aplicado": False, "codigo": EXIT_PRECONDITION, "resultado": RESULTS[EXIT_PRECONDITION],
              "forja": {"version": info.version, "sha": info.sha, "fecha": info.date},
              "openspec": None, "acciones": [], "conflictos": [], "pendientes": [], "avisos": [], "error": None}
    cache: dict[str, OpenSpecRunner] = {}
    factory = openspec_factory or resolve_openspec

    def runner() -> OpenSpecRunner:
        if "runner" not in cache:
            cache["runner"] = factory()
        return cache["runner"]

    def make_plan(root: Path) -> Plan:
        try:
            loaded = templates or Templates.load()
        except OSError as exc:
            raise AdoptError(f"No se pudieron leer las plantillas de FORJA: {exc}") from exc
        return Planner(root, templates=loaded, forja=info, openspec=runner,
                       known_skill_hashes=KNOWN_SKILL_SHA256 if known_skill_hashes is None
                       else known_skill_hashes).build()

    writing = False
    try:
        root = check_preconditions(Path(path).resolve(), allow_protected=allow_protected)
        report["proyecto"] = str(root)
        plan = make_plan(root)
        report.update(modo_detectado=plan.mode, openspec=plan.openspec_version,
                      acciones=[a.as_dict() for a in plan.actions],
                      conflictos=[c.as_dict() for c in plan.conflicts],
                      pendientes=plan.pending, avisos=plan.notes)
        if apply and plan.actions:
            # Sin acciones, --apply equivale al diagnóstico aunque el árbol tenga cambios (repetición).
            check_clean(root)
        if apply and plan.actions and not plan.blocking:
            writing = True
            try:
                execute(plan, runner)
            except ConcurrentChange:
                writing = False  # el mensaje ya indica lo aplicado y la recuperación
                raise
            except (OSError, OpenSpecError) as exc:
                raise AdoptError(f"Fallo al aplicar: {exc}") from exc
            report["aplicado"] = True
            after = make_plan(root)
            if after.actions:
                raise AdoptError("Tras aplicar quedan acciones pendientes: "
                                 + ", ".join(f"{a.tipo} {a.ruta}" for a in after.actions))
            # Los pendientes del plan se calcularon sobre el estado final; se añaden los nuevos.
            report.update(conflictos=[c.as_dict() for c in after.conflicts],
                          pendientes=plan.pending + [p for p in after.pending if p not in plan.pending],
                          avisos=plan.notes + [n for n in after.notes if n not in plan.notes])
            code = EXIT_CONFLICT if after.conflicts else EXIT_OK
        else:
            code = EXIT_CONFLICT if plan.conflicts else EXIT_PENDING if plan.actions else EXIT_OK
        report["modo"] = "al-dia" if not plan.actions and not plan.conflicts else plan.mode
        report["codigo"] = code
        report["resultado"] = "aplicado" if report["aplicado"] and code == EXIT_OK else RESULTS[code]
    except AdoptError as exc:
        report["error"] = str(exc) + (" El árbol puede tener cambios parciales: recupéralo con "
                                      "git restore y git clean." if writing else "")
        report["codigo"] = EXIT_PRECONDITION
        report["resultado"] = RESULTS[EXIT_PRECONDITION]
    return report


def format_human(report: dict, *, apply: bool) -> str:
    out = []
    phase = "aplicación" if apply else "diagnóstico, sin escrituras"
    out.append(f"forja adopt · {report['proyecto']} · modo {report['modo'] or '?'} ({phase})")
    forja = report["forja"]
    out.append(f"FORJA {forja['version']} ({forja['sha'][:12]}) · OpenSpec {report['openspec'] or '?'}")
    if report["error"]:
        out.append(f"Error: {report['error']}")
    if report["acciones"]:
        verb = "Aplicadas" if report["aplicado"] else "Acciones"
        out.append(f"{verb} ({len(report['acciones'])}):")
        out.extend(f"  + {a['tipo']} {a['ruta']} — {a['detalle']}" for a in report["acciones"])
    if report["conflictos"]:
        out.append(f"Conflictos ({len(report['conflictos'])}):")
        out.extend(f"  ! {c['ruta']} — {c['detalle']}" + (" [bloqueante]" if c["bloqueante"] else "")
                   for c in report["conflictos"])
    if report["pendientes"]:
        out.append("Pendientes para el agente:")
        out.extend(f"  - {p}" for p in report["pendientes"])
    if report["avisos"]:
        out.append("Avisos:")
        out.extend(f"  * {n}" for n in report["avisos"])
    hint = {EXIT_PENDING: " Aplica con --apply en la rama de adopción, con el árbol limpio."}.get(report["codigo"], "")
    if (report["codigo"] == EXIT_CONFLICT and report["acciones"] and not report["aplicado"]
            and not any(c["bloqueante"] for c in report["conflictos"])):
        hint = " Ningún conflicto es bloqueante: --apply aplica las acciones y conserva lo que está en conflicto."
    out.append(f"Resultado: {report['resultado']} (código {report['codigo']}).{hint}")
    return "\n".join(out)


def cmd_adopt(args: argparse.Namespace) -> int:
    report = run_adopt(Path(args.path), apply=args.apply, allow_protected=args.allow_protected)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_human(report, apply=args.apply))
    return report["codigo"]


def register_adopt(subparsers) -> None:
    parser = subparsers.add_parser(
        "adopt", help="adoptar, actualizar o migrar un proyecto a FORJA",
        description="Detecta el modo (nuevo, openspec, actualizacion, al-dia) y diagnostica sin escribir. "
                    "Con --apply aplica la parte determinista. Códigos: 0 al día o aplicado, 1 cambios "
                    "pendientes, 2 conflictos que exigen decisión, 3 precondición incumplida.")
    parser.add_argument("path", nargs="?", default=".", metavar="RUTA", help="raíz del repositorio (por defecto, .)")
    parser.add_argument("--apply", action="store_true", help="aplicar (exige Git y el árbol limpio)")
    parser.add_argument("--json", action="store_true", help="informe JSON: acciones, conflictos y pendientes")
    parser.add_argument("--allow-protected", action="store_true",
                        help="permitir un proyecto protegido (solo por orden expresa de Dirección)")
    parser.set_defaults(func=cmd_adopt)
