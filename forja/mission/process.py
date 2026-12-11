"""Comando acotado y prueba de cierre persistente para la recuperación de C2."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from sys import float_info
from time import monotonic, sleep
from uuid import uuid4

from . import MissionError
from .db import local_path


CAPTURE_LIMIT = 1024 * 1024  # por flujo, en bytes
METHOD = "windows-job-atomic-v1"
_PREPARED = (METHOD + "\n").encode("ascii")
_ARMED = _PREPARED + b"armed\n"
_ENDED = _ARMED + b"ended\n"


@dataclass(frozen=True)
class Command:
    argv: tuple[str, ...]
    cwd: Path
    write_root: Path
    scope: Path
    timeout: float
    stdin: bytes = b""


@dataclass(frozen=True)
class ProcessResult:
    status: str
    process_ended: bool | None
    reason: str
    exit_code: int | None = None
    stdout: bytes = b""
    stderr: bytes = b""
    stdout_truncated: bool = False
    stderr_truncated: bool = False

    @property
    def succeeded(self) -> bool:
        return self.status == "exited" and self.exit_code == 0 and self.process_ended is True


@dataclass(frozen=True)
class Qualification:
    method: str
    version: str
    qualified: bool
    reason: str


def prepare_command(argv, *, cwd, write_root, scope, timeout, stdin=b"") -> Command:
    """Revalida rutas y argumentos del plan antes de admitir un proceso."""
    if not isinstance(argv, (list, tuple)) or not argv or any(
        not isinstance(arg, str) or "\0" in arg for arg in argv
    ):
        raise MissionError("argv debe contener un ejecutable y argumentos de texto")
    declared = Path(argv[0])
    if not declared.is_absolute():
        raise MissionError("El ejecutable debe tener una ruta absoluta")
    if os.name == "nt" and declared.suffix.lower() not in (".exe", ".com"):
        raise MissionError("Se requiere un ejecutable nativo de Windows sin shim de shell")
    executable = local_path(declared)
    if executable != declared or not executable.is_file():
        raise MissionError("El ejecutable cambió de ruta o no es un archivo")
    if os.name != "nt" and not os.access(executable, os.X_OK):
        raise MissionError("El archivo carece de permiso de ejecución")
    if not isinstance(stdin, bytes):
        raise MissionError("stdin debe proporcionarse como bytes")
    if type(timeout) not in (int, float) or not 0 < timeout <= float_info.max:
        raise MissionError("timeout debe ser un número de segundos positivo y finito")
    scope = local_path(scope)
    root = local_path(write_root, root=scope)
    directory = local_path(cwd, root=root)
    if not root.is_dir() or not directory.is_dir():
        raise MissionError("cwd y write_root deben ser directorios existentes")
    if root != Path(write_root) or directory != Path(cwd):
        raise MissionError("El cwd o la raíz de escritura cambió de ruta")
    return Command((str(executable), *argv[1:]), directory, root, scope, float(timeout), stdin)


def prepare_receipt(directory: Path) -> str:
    """Crea el recibo privado que C6 debe persistir antes de consumir el permiso."""
    path = local_path(directory) / (uuid4().hex + ".forja-job")
    with path.open("xb") as stream:
        stream.write(_PREPARED)
        stream.flush()
        os.fsync(stream.fileno())
    return str(path)


def _read_receipt(receipt: str | None) -> bytes | None:
    if not receipt or not Path(receipt).is_absolute() or Path(receipt).suffix != ".forja-job":
        return None
    try:
        if Path(receipt).resolve(strict=True) != Path(receipt):
            return None
        with Path(receipt).open("rb") as stream:
            return stream.read(len(_ENDED) + 1)
    except (OSError, RuntimeError, ValueError):
        return None


def _record_end(receipt: str) -> None:
    with Path(receipt).open("r+b", buffering=0) as stream:
        if stream.read(len(_ENDED) + 1) != _ARMED:
            raise OSError("El recibo del Job Object cambió durante la ejecución")
        stream.write(b"ended\n")
        os.fsync(stream.fileno())


def prove_end(attempt) -> bool | None:
    """Callback de C2, consultado con el dueño anterior excluido o el intento cerrado."""
    deadline = monotonic() + 3
    while True:
        phase = _read_receipt(attempt.process_receipt)
        if phase in (_PREPARED, _ENDED):
            # El guardián solo lanza tras persistir armed y comprobar que el runner vive.
            return True
        if phase != _ARMED or monotonic() >= deadline:
            return None
        sleep(0.02)


def qualify(directory: Path) -> Qualification:
    """Prueba la creación y cierre de un job en el entorno de ejecución actual."""
    if os.name != "nt":
        return Qualification(METHOD, os.name, False, "Plataforma sin supervisor cualificado")
    from . import process_windows

    return process_windows.qualify(directory)


def execute(command: Command, receipt: str, qualification: Qualification, *,
            capture_limit: int = CAPTURE_LIMIT) -> ProcessResult:
    """Ejecuta una sola vez con el recibo del intento persistido por el llamador."""
    if os.name != "nt" or not qualification.qualified or qualification.method != METHOD:
        return ProcessResult("blocked", True, qualification.reason or "Supervisor no cualificado")
    from . import process_windows

    if qualification.version != process_windows.version():
        return ProcessResult("blocked", True, "Cambió la versión del supervisor cualificado")
    return _execute_windows(command, receipt, capture_limit)


def _execute_windows(command: Command, receipt: str, capture_limit: int) -> ProcessResult:
    from . import process_windows

    if type(capture_limit) is not int or not 0 <= capture_limit <= CAPTURE_LIMIT:
        raise MissionError(f"Límite de captura inválido (0–{CAPTURE_LIMIT} bytes por flujo)")
    try:
        current = prepare_command(
            command.argv, cwd=command.cwd, write_root=command.write_root, scope=command.scope,
            timeout=command.timeout, stdin=command.stdin,
        )
    except (MissionError, OSError, RuntimeError) as exc:
        return ProcessResult("launch_failed", True, str(exc))
    if _read_receipt(receipt) != _PREPARED:
        return ProcessResult("blocked", None, "El recibo no acredita un lanzamiento nuevo")
    return process_windows.run_worker(current, receipt, capture_limit)
