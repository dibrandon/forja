"""Traza de auditoría de la copia privada de CPython."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import sys
from threading import local
from urllib.parse import unquote, urlsplit


MARKERS = {
    name: re.compile(pattern, re.I) for name, pattern in {
        "central-agentes-lab": r"(?<![\w-])central[-_]agentes[-_]lab(?![\w-])",
        "DW Forge": r"(?<![\w-])dw[-_ ]?forge(?!\w)",
        "forge": r"(?<![A-Za-z0-9])forge(?![A-Za-z0-9])",
        ".runtime": r"(?<![\w.])\.runtime(?![\w-])",
    }.items()
}
LEGACY = {"central-agentes-lab", "DW Forge"}
SECRET = re.compile(
    r"(?:^|[\\/])(?:\.env[^\\/]*|auth\.json|\.credentials[^\\/]*|tokens?\.json|privado)(?:[\\/]|$)",
    re.I,
)
PATH_EVENTS = {
    "open": (0,), "sqlite3.connect": (0,), "ctypes.dlopen": (0,),
    "os.chdir": (0,), "os.listdir": (0,), "os.scandir": (0,),
    "os.mkdir": (0,), "os.remove": (0,), "os.rmdir": (0,), "os.chmod": (0,),
    "os.utime": (0,), "os.truncate": (0,), "os.rename": (0, 1),
    "os.link": (0, 1), "os.symlink": (0, 1), "os.startfile": (0,),
    "os.startfile/2": (0,), "os.add_dll_directory": (0,),
    "shutil.copyfile": (0, 1), "shutil.copymode": (0, 1),
    "shutil.copystat": (0, 1), "shutil.rmtree": (0,),
    "subprocess.Popen": (0, 2), "_winapi.CreateProcess": (0, 2),
}
WRITES = {
    "os.mkdir": (0,), "os.remove": (0,), "os.rmdir": (0,), "os.chmod": (0,),
    "os.utime": (0,), "os.truncate": (0,), "os.rename": (0, 1), "os.link": (0, 1),
    "os.symlink": (0, 1), "shutil.copyfile": (1,), "shutil.copymode": (1,),
    "shutil.copystat": (1,), "shutil.rmtree": (0,),
}
_LOCAL = local()
_ERROR = 86


class LegacyAccessDenied(PermissionError):
    """Denegación atribuible al hook de A1."""


def markers(value):
    return [name for name, pattern in MARKERS.items() if pattern.search(value)]


def display(value):
    return "<ruta reservada>" if SECRET.search(value) else value


def env_key(value):
    return bool(re.search(r"(?:^|_)(?:DW|FORGE)(?:_|$)", value, re.I) or markers(value))


def env_indicators(mapping):
    """Examina nombres y valores de variables de rutas con significado conocido."""
    path_keys = {"PATH", "PYTHONPATH", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
                 "FORJA_HOME", "CODEX_HOME", "CLAUDE_CONFIG_DIR", "TEMP", "TMP",
                 "A1_TRACE_DIR", "A1_WRITE_ROOT"}
    found = []
    for key in sorted(mapping):
        labels = markers(key)
        if key.upper() in path_keys:
            labels = sorted(set(labels + markers(mapping[key])))
        if env_key(key) or labels:
            found.append({"key": key, "markers": labels})
    return found


def text(value):
    return os.fsdecode(value) if isinstance(value, (str, bytes)) else None


def normalized(value):
    if value.startswith("file:"):
        uri = urlsplit(value)
        name = unquote(uri.path)
        if uri.netloc and uri.netloc.lower() != "localhost":
            name = "//" + uri.netloc + name
        if os.name == "nt" and re.match(r"^/[A-Za-z]:", name):
            name = name[1:]
        value = name
    if os.name == "nt":
        if value.lower().startswith("\\\\?\\unc\\"):
            value = "\\\\" + value[8:]
        elif value.startswith(("\\\\?\\", "\\??\\")):
            value = value[4:]
    return os.path.abspath(value)


def targets(event, args):
    if event == "import":
        module, filename = args[:2]
        return [("module", module)] + ([("path", filename)] if isinstance(filename, str) else [])
    if event in ("os.putenv", "os.unsetenv"):
        return [("env", text(args[0]))]
    if event.startswith("winreg."):
        # Los nombres de claves y de valores son metadatos. El valor escrito
        # en SetValue y SetValueEx se omite incluso para detectar indicadores.
        return [("registry", value) for arg in args[1:2] if (value := text(arg)) is not None]
    return [
        ("path", normalized(value) if value not in (":memory:", "") else value)
        for index in PATH_EVENTS.get(event, ())
        if index < len(args) and (value := text(args[index])) is not None
    ]


def command_markers(event, args):
    if event not in ("subprocess.Popen", "_winapi.CreateProcess", "os.system"):
        return []
    position = 0 if event == "os.system" else 1
    raw = args[position]
    values = raw if isinstance(raw, (tuple, list)) else (raw,)
    return sorted({label for item in values if (value := text(item)) for label in markers(value)})


def write_targets(event, args):
    if event == "open" and args[2] & (
        os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC | getattr(os, "O_TEMPORARY", 0)
    ):
        return (0,)
    if event == "sqlite3.connect" and text(args[0]) not in ("", ":memory:"):
        return (0,)
    return WRITES.get(event, ())


class Audit:
    def __init__(self, stream, root, *, deny_legacy_controls=False):
        self.stream = stream
        self.root = Path(root)
        self.deny_legacy_controls = deny_legacy_controls

    def record(self, event, **data):
        row = {"pid": os.getpid(), "phase": getattr(_LOCAL, "phase", "mission"),
               "event": event, **data}
        try:
            self.stream.write(json.dumps(row, ensure_ascii=True) + "\n")
        except (OSError, ValueError):
            # Un disco lleno o un stream roto invalidan la cobertura.
            os._exit(_ERROR)

    def __call__(self, event, args):
        if event == "a1.ready":
            self.record(event, parent=os.getppid(), executable=sys.executable)
            return
        if event not in PATH_EVENTS and event not in (
            "import", "os.putenv", "os.unsetenv", "os.system",
        ) and not event.startswith("winreg."):
            return
        if getattr(_LOCAL, "busy", False):
            return
        _LOCAL.busy = True
        try:
            self.observe(event, args)
        finally:
            _LOCAL.busy = False

    def observe(self, event, args):
        fields = targets(event, args)
        labels = command_markers(event, args)
        references = []
        for kind, value in fields:
            matches = markers(value)
            if kind == "env" and len(args) > 1:
                matches = sorted(set(matches + markers(text(args[1]) or "")))
            references.append({"kind": kind, "value": display(value), "markers": matches})
        denied = None
        in_mission = getattr(_LOCAL, "phase", "mission") == "mission"
        if in_mission or self.deny_legacy_controls:
            if LEGACY.intersection(labels) or any(LEGACY.intersection(item["markers"]) for item in references):
                denied = "legacy_target"
        if in_mission and denied is None and any(kind == "path" and SECRET.search(value) for kind, value in fields):
            denied = "reserved_target"
        if event in ("winreg.CreateKey", "winreg.DeleteKey", "winreg.DeleteValue",
                     "winreg.SetValue", "winreg.SaveKey", "winreg.LoadKey"):
            denied = denied or "external_registry_write"
        for index in write_targets(event, args):
            raw = text(args[index])
            if raw is not None and not (event == "open" and raw.upper() == "NUL"):
                if not raw or not Path(normalized(raw)).resolve().is_relative_to(self.root):
                    denied = denied or "external_write"
        self.record(event, targets=references, argument_markers=labels, denied=denied)
        if denied == "legacy_target":
            raise LegacyAccessDenied("A1 bloqueó la operación auditada (legacy_target)")
        if denied:
            raise PermissionError(f"A1 bloqueó la operación auditada ({denied})")


@contextmanager
def control():
    previous = getattr(_LOCAL, "phase", "mission")
    _LOCAL.phase = "control"
    try:
        yield
    finally:
        _LOCAL.phase = previous


def install():
    try:
        directory = Path(os.environ["A1_TRACE_DIR"])
        root = Path(os.environ["A1_WRITE_ROOT"])
        # Un archivo por PID y por arranque, incluso si Windows reutiliza un PID.
        from tempfile import NamedTemporaryFile

        stream = NamedTemporaryFile(
            dir=directory, prefix=f"{os.getpid()}-", suffix=".jsonl",
            mode="w", encoding="ascii", buffering=1, delete=False,
        )
        sys.addaudithook(Audit(stream, root, deny_legacy_controls=os.environ.get("A1_DENY_LEGACY") == "1"))
        sys.audit("a1.ready")
    except Exception:
        os._exit(_ERROR)
