"""Registro y verificación de archivos de evidencia dentro de su ámbito."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import stat

from . import MissionError
from .db import local_path, validate_sha
from .state import Evidence, required_text


MAX_EVIDENCE_BYTES = 16 * 1024 * 1024


class EvidenceError(MissionError):
    def __init__(self, path, reason):
        self.reason = reason
        super().__init__(f"Evidencia {path}: {reason}")


def _file_signature(info):
    # En Windows, lstat y fstat pueden dar significados distintos a ctime.
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def _check_file(info, relative):
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise EvidenceError(relative, "tipo_de_archivo")
    if info.st_size > MAX_EVIDENCE_BYTES:
        raise EvidenceError(relative, "limite_de_tamano")


def _read_artifact(mission, task, relative):
    scope = Path(mission["scope_root"])
    config = json.loads(task["config_json"])
    root = Path(config.get("write_root", scope))
    try:
        path = local_path(relative, root=scope)
        root_current = local_path(root, root=scope) == root
    except (OSError, RuntimeError, MissionError) as exc:
        raise EvidenceError(relative, "fuera_de_alcance") from exc
    if Path(relative).anchor or not root_current or not path.is_relative_to(root):
        raise EvidenceError(relative, "fuera_de_alcance")

    try:
        expected = path.lstat()
        _check_file(expected, relative)
        flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
        flags |= getattr(os, "O_BINARY", 0)
        with os.fdopen(os.open(path, flags), "rb") as stream:
            opened = os.fstat(stream.fileno())
            _check_file(opened, relative)
            signature = _file_signature(expected)
            if _file_signature(opened) != signature:
                raise EvidenceError(relative, "archivo_inestable")
            data = stream.read(MAX_EVIDENCE_BYTES + 1)
            final = os.fstat(stream.fileno())
        _check_file(final, relative)
        if len(data) > MAX_EVIDENCE_BYTES:
            raise EvidenceError(relative, "limite_de_tamano")
        if (local_path(root, root=scope) != root or local_path(relative, root=scope) != path
                or len(data) != expected.st_size
                or _file_signature(final) != signature or _file_signature(path.lstat()) != signature):
            raise EvidenceError(relative, "archivo_inestable")
    except FileNotFoundError as exc:
        raise EvidenceError(relative, "ausente") from exc
    except (OSError, RuntimeError) as exc:
        raise EvidenceError(relative, "inaccesible") from exc
    except MissionError as exc:
        if isinstance(exc, EvidenceError):
            raise
        raise EvidenceError(relative, "fuera_de_alcance") from exc
    return data


def declared_outputs(task):
    """Devuelve la relación ruta relativa → tipo que se aprobó en el plan."""
    return {entry["path"]: entry["kind"] for entry in json.loads(task["config_json"])["outputs"]}


def collect_outputs(mission, task, *, authority, paths=None):
    """Prepara metadatos Evidence para el cierre transaccional de C2."""
    required_text(authority, "autoridad")
    base = validate_sha(task["base_sha"])
    outputs = declared_outputs(task)
    if paths is not None:
        scope = Path(mission["scope_root"])
        supplied = []
        for value in paths:
            local_path(value, root=scope)
            path = Path(value)
            supplied.append((path if path.is_absolute() else scope / path).relative_to(scope).as_posix())
        if set(supplied) != outputs.keys() or len(supplied) != len(outputs):
            raise MissionError("Las rutas aportadas deben coincidir con las salidas declaradas")
    return tuple(
        Evidence(kind, path, hashlib.sha256(_read_artifact(mission, task, path)).hexdigest(), base, authority)
        for path, kind in outputs.items()
    )


def read_verified(mission, task, reference, *, declared_only=True):
    """Lee bytes comprobados. El consumidor decide cómo tratarlos como datos."""
    path = reference["path"]
    if declared_only and declared_outputs(task).get(path) != reference["kind"]:
        raise EvidenceError(path, "tipo_no_declarado")
    if reference["base_sha"] != task["base_sha"]:
        raise EvidenceError(path, "base_incompatible")
    if not isinstance(reference["authority"], str) or not reference["authority"].strip():
        raise EvidenceError(path, "autoridad_invalida")
    digest = reference["sha256"]
    if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise EvidenceError(path, "digest_invalido")
    data = _read_artifact(mission, task, path)
    if hashlib.sha256(data).hexdigest() != digest:
        raise EvidenceError(path, "digest_distinto")
    return data


def evidence_issue(mission, task, reference, *, declared_only=True):
    """Devuelve el motivo de obsolescencia o None si se acaba de verificar."""
    try:
        read_verified(mission, task, reference, declared_only=declared_only)
    except EvidenceError as exc:
        return exc.reason
    return None
