"""Retira del perfil las entradas de proyecto confirmadas durante la retirada."""

import ctypes
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import re
import tempfile
import tomllib
import sys


def target(name):
    return Path(name).as_posix().lower() == "d:/dev/central-agentes-lab"


def project(data):
    keys = [key for key in data.get("projects", {}) if target(key)]
    if len(keys) != 1:
        raise ValueError("Se esperaba exactamente una entrada de DW Forge")
    return keys[0]


def remove_claude(text, key):
    header = re.compile(r"(?m)^[ \t]*" + re.escape(json.dumps(key)) + r"\s*:\s*")
    matches = list(header.finditer(text))
    if len(matches) != 1:
        raise ValueError("La entrada de Claude no tiene el formato revisado")
    entry = matches[0]
    _, end = json.JSONDecoder().raw_decode(text, entry.end())
    suffix = re.match(r"[ \t]*,[ \t]*(?:\r?\n)?", text[end:])
    if suffix:
        return text[:entry.start()] + text[end + suffix.end():]
    preceding = text[:entry.start()].rstrip()
    if preceding.endswith(","):
        start = len(preceding) - 1
        return text[:start] + text[end:]
    return text[:entry.start()] + text[end:].lstrip("\r\n")


def remove_codex(text, key):
    sections = list(re.finditer(r"(?m)^\[(?!\[)[^\r\n]+\][ \t]*(?:#.*)?\r?$", text))
    for index, match in enumerate(sections):
        parsed = tomllib.loads(match.group().strip() + "\n")
        if key in parsed.get("projects", {}):
            end = sections[index + 1].start() if index + 1 < len(sections) else len(text)
            return text[:match.start()] + text[end:]
    raise ValueError("No se encontró la tabla Codex revisada")


def decode(raw):
    encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    return raw.decode(encoding), encoding


def update_locked(path, before, revised):
    create = ctypes.WinDLL("kernel32", use_last_error=True).CreateFileW
    create.argtypes = [ctypes.c_wchar_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p,
                       ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]
    create.restype = ctypes.c_void_p
    # OPEN_EXISTING con acceso exclusivo. Se conserva el descriptor del archivo original.
    handle = create(str(path), 0xC0000000, 0, None, 3, 0, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    with os.fdopen(msvcrt.open_osfhandle(handle, os.O_RDWR | os.O_BINARY), "r+b") as stream:
        if stream.read() != before:
            raise ValueError(f"El perfil cambió durante la operación: {path.name}")
        try:
            stream.seek(0)
            stream.write(revised)
            stream.truncate()
            stream.flush()
            os.fsync(stream.fileno())
        except OSError:
            stream.seek(0)
            stream.write(before)
            stream.truncate()
            stream.flush()
            os.fsync(stream.fileno())
            raise


def run(archive):
    if not (archive.parent / "verificado.json").is_file():
        raise ValueError("Falta la restauración verificada de los datos de DW Forge")
    home = Path.home()
    configs = (
        (home / ".claude.json", json.loads, remove_claude),
        (home / ".codex" / "config.toml", tomllib.loads, remove_codex),
    )
    archive.mkdir(exist_ok=True)
    pending, evidence = [], {}
    for path, loads, remove in configs:
        before = path.read_bytes()
        text, encoding = decode(before)
        expected = loads(text)
        backup = archive / (path.name + ".original")
        original = backup.read_bytes() if backup.exists() else before
        original_text, _ = decode(original)
        key = project(loads(original_text))
        if key not in expected.get("projects", {}):
            if not backup.is_file() or not backup.stat().st_file_attributes & 0x4000:
                raise ValueError(f"Falta la copia cifrada de la entrada ya retirada: {path.name}")
            evidence[path.name] = {"before": hashlib.sha256(original).hexdigest(),
                                   "after": hashlib.sha256(before).hexdigest()}
            continue
        if original != before:
            raise ValueError(f"El perfil difiere de la copia revisada: {path.name}")
        revised = remove(text, key)
        actual = loads(revised)
        del expected["projects"][key]
        if not expected["projects"] and "projects" not in actual:
            del expected["projects"]
        if actual != expected:
            raise ValueError(f"Cambio fuera de la entrada de DW Forge: {path.name}")
        pending.append((path, before, revised.encode(encoding)))

    replace = ctypes.WinDLL("kernel32", use_last_error=True).ReplaceFileW
    replace.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_wchar_p,
                        ctypes.c_ulong, ctypes.c_void_p, ctypes.c_void_p]
    replace.restype = ctypes.c_int
    for path, before, revised in pending:
        backup = archive / (path.name + ".original")
        if not backup.exists():
            with backup.open("xb") as stream:
                stream.write(before)
        if backup.read_bytes() != before or not backup.stat().st_file_attributes & 0x4000:
            raise ValueError(f"Copia privada incompleta: {path.name}")
        evidence[path.name] = {"before": hashlib.sha256(before).hexdigest(),
                               "after": hashlib.sha256(revised).hexdigest()}
    for path, before, revised in pending:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temp = Path(stream.name)
            stream.write(revised)
        try:
            if path.read_bytes() != before:
                raise ValueError(f"El perfil cambió durante la operación: {path.name}")
            if not replace(str(path), str(temp), None, 0, None, None):
                error = ctypes.get_last_error()
                if error not in (32, 1175):
                    raise ctypes.WinError(error)
                update_locked(path, before, revised)
            if path.read_bytes() != revised:
                raise ValueError(f"El perfil final difiere de lo comprobado: {path.name}")
        finally:
            temp.unlink(missing_ok=True)
    (archive / "sha256.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    print("Dos registros de proyecto retirados. Configuraciones y huellas custodiadas.")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
