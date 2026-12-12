"""Casillas de tasks.md y proyección de la cola SQLite en solo lectura."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import os
from pathlib import Path
import re
import sqlite3
import stat
from tempfile import NamedTemporaryFile

from forja.mission.db import open_mission, read_mission, validate_id


_BOX = re.compile(
    r"^[\s\ufeff]*(?:[-*+]|[0-9]{1,9}[.)])\s*\[(?:(?P<box>\s*[^\]\s]?\s*)\](?![([])|(?P<blank>\s+)\])"
)
_HEADING = re.compile(r"^[ \t\ufeff]{0,3}#{1,6}[ \t]+(?:([0-9]+)[.)]?(?=\s|$))?")
_PARAGRAPH_BREAK = re.compile(
    r"^\s*(?:$|#{1,6}(?:\s|$)|```|~~~|>|<[!?]|(?:=+|-+)\s*$|"
    r"([-*_])(?:\s*\1){2,}\s*$|(?:[-*+]|[0-9]{1,9}[.)])(?:\s|$))"
)
_LINK = re.compile(r"\(forja:(?P<ids>[^()]*)\)")
_COMMENT_END = re.compile(r"--!?\s*>")
_LINE = re.compile(r"[^\r\n]*(?:\r\n|\n|\r)|[^\r\n]+$")


class TaskInputError(ValueError):
    """Un archivo o enlace de tareas no se puede proyectar."""


@dataclass(frozen=True)
class Checkbox:
    line: int
    section: str
    ordinal: int
    checked: bool
    ids: tuple[str, ...]
    box: tuple[int, int]
    link_at: int
    adjacent_link_syntax: bool


@dataclass(frozen=True)
class TaskFile:
    path: Path
    original: bytes
    text: str
    checkboxes: tuple[Checkbox, ...]

    @classmethod
    def read(cls, path: Path) -> TaskFile:
        _reject_symlink(path)
        original = path.read_bytes()
        text = original.decode("utf-8", errors="surrogateescape")
        return cls(path, original, text, tuple(_parse(text)))

    def write(self, edits: list[tuple[int, int, str]]) -> None:
        if not edits:
            return
        parts = []
        cursor = 0
        for start, stop, replacement in sorted(edits):
            parts.extend((self.text[cursor:start], replacement))
            cursor = stop
        parts.append(self.text[cursor:])
        atomic_write(self.path, "".join(parts).encode("utf-8", errors="surrogateescape"),
                     expected=self.original)


def _parse(text: str):
    lines = list(_LINE.finditer(text))
    headings = {i: heading.group(1) for i, line in enumerate(lines)
                if (heading := _HEADING.match(line[0]))}
    reserved = {str(int(number)) for number in headings.values() if number is not None}
    section = "1"
    next_section = 1
    ordinals: Counter[str] = Counter()
    for i, line in enumerate(lines):
        body = line[0].rstrip("\r\n")
        if i in headings:
            if headings[i] is not None:
                section = str(int(headings[i]))
            else:
                while str(next_section) in reserved or str(next_section) in ordinals:
                    next_section += 1
                section = str(next_section)
                next_section += 1
        if not (match := _BOX.match(body)):
            continue
        last = line
        link_scan_end = line.end()
        closing = _COMMENT_END.search(body, match.end())
        end = closing.start() if closing else len(body)
        for j in range(i + 1, len(lines)):
            if closing:
                break
            following = lines[j]
            if _BOX.match(following[0]) or _PARAGRAPH_BREAK.match(following[0]):
                break
            link_scan_end = following.end()
            closing = _COMMENT_END.search(following[0])
            if closing and not following[0][:closing.start()].strip():
                break
            last = following
            end = closing.start() if closing else len(following[0])
        link_at = last.start() + len(last[0][:end].rstrip())
        links = list(_LINK.finditer(text, line.start() + match.end(), link_scan_end))
        ids = ()
        if links:
            if len(links) != 1 or links[0].end() != link_at:
                raise TaskInputError(f"Enlace forja desplazado en tasks.md, línea {i + 1}: debe cerrar la casilla")
            ids = tuple(validate_id(value.strip(), f"enlace forja en tasks.md, línea {i + 1}")
                        for value in links[0]["ids"].split(","))
        start, stop = match.span("box" if match["box"] is not None else "blank")
        ordinals[section] += 1
        yield Checkbox(
            i + 1, section, ordinals[section], body[start:stop].strip().lower() == "x", ids,
            (line.start() + start, line.start() + stop), link_at,
            body[match.end():match.end() + 1] in ("(", "["),
        )


def _reject_symlink(path: Path) -> None:
    if path.is_symlink():
        raise TaskInputError(f"tasks.md no puede ser un enlace simbólico: {path}")


def atomic_write(
    path: Path, data: bytes, *, expected: bytes | None = None, replace: bool = True,
) -> None:
    """Publica el archivo en su directorio y conserva su modo si ya existía."""
    try:
        mode = stat.S_IMODE(path.stat().st_mode)
    except FileNotFoundError:
        mode = None
    out = NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False)
    temporary = Path(out.name)
    try:
        with out:
            out.write(data)
        if mode is not None:
            temporary.chmod(mode)
        if expected is not None:
            _reject_symlink(path)
            if path.read_bytes() != expected:
                raise TaskInputError(f"{path} cambió durante la operación; vuelve a ejecutar el comando")
        if replace:
            os.replace(temporary, path)
        elif os.name == "nt":
            # En Windows rename falla si el destino ya existe.
            os.rename(temporary, path)
        else:
            # Publicar el archivo ya completo sin reemplazar un destino creado en paralelo.
            os.link(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def task_states(path: Path, mission_id: str, root: Path) -> dict[str, str]:
    try:
        with open_mission(path, mission_id) as conn:
            mission = read_mission(conn)
            if root not in (Path(mission["project_root"]).resolve(), Path(mission["scope_root"]).resolve()):
                raise TaskInputError(f"La raíz {root} no coincide con el proyecto ni el worktree de la misión {mission_id}")
            return {row["id"]: row["state"] for row in conn.execute("SELECT id, state FROM task")}
    except sqlite3.Error as exc:
        raise TaskInputError(f"No se pudo leer la cola en {path}: {exc}") from exc


@dataclass(frozen=True)
class Projection:
    pending: tuple[Checkbox, ...]
    conflicts: tuple[Checkbox, ...]
    incomplete: tuple[Checkbox, ...]

    @property
    def code(self) -> int:
        if self.conflicts:
            return 2
        return int(bool(self.pending))

    def apply(self, tasks: TaskFile) -> None:
        if self.conflicts:
            raise ValueError("La proyección tiene conflictos")
        edits = []
        for box in self.pending:
            start, stop = box.box
            if box.adjacent_link_syntax:
                # Una caja marcada seguida de '(' o '[' se leería como enlace Markdown.
                edits.append((stop + 1, stop + 1, " "))
            edits.append((start, stop, "x"))
        tasks.write(edits)


def project(tasks: TaskFile, states: dict[str, str] | None) -> Projection:
    linked = [box for box in tasks.checkboxes if box.ids]
    if linked and states is None:
        raise TaskInputError("No se encontró la base de misión para las casillas enlazadas; indica --db")
    states = states or {}
    missing = {task_id for box in linked for task_id in box.ids if task_id not in states}
    if missing:
        raise TaskInputError(f"IDs de tarea inexistentes: {', '.join(sorted(missing))}")
    pending, conflicts, incomplete = [], [], []
    for box in linked:
        completed = all(states[task_id] == "completed" for task_id in box.ids)
        if completed and not box.checked:
            pending.append(box)
        elif not completed:
            incomplete.append(box)
            if box.checked:
                conflicts.append(box)
    return Projection(tuple(pending), tuple(conflicts), tuple(incomplete))


def plan(tasks: TaskFile, base_sha: str) -> tuple[list[dict[str, str]], list[tuple[int, int, str]]]:
    occupied = {task_id for box in tasks.checkboxes for task_id in box.ids}
    batch, edits = [], []
    for box in tasks.checkboxes:
        if box.ids or box.checked:
            continue
        number = box.ordinal
        task_id = f"T{box.section}-{number}"
        while task_id in occupied:
            number += 1
            task_id = f"T{box.section}-{number}"
        occupied.add(task_id)
        batch.append({"id": task_id, "block_id": f"S{box.section}", "base_sha": base_sha,
                      "agent": "manual", "executor": "manual"})
        edits.append((box.link_at, box.link_at, f" (forja: {task_id})"))
    return batch, edits
