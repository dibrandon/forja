"""Job Objects Windows con asignación atómica y un guardián por intento."""

from __future__ import annotations

import _winapi
from base64 import b64decode, b64encode
from contextlib import ExitStack
import ctypes as ct
from ctypes import wintypes as wt
from dataclasses import asdict, replace
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from time import monotonic, sleep

from . import process


_KILL_ON_JOB_CLOSE = 0x2000
_EXTENDED_STARTUPINFO_PRESENT = 0x80000
_CREATE_SUSPENDED = 0x4
_HANDLE_LIST = 0x20002
_JOB_LIST = 0x2000D
_ACCOUNTING = 1
_EXTENDED_LIMITS = 9
_CLEANUP_SECONDS = 3
_ROOT_SIGNAL_MS = 250


class _BasicLimits(ct.Structure):
    _fields_ = [
        ("process_time", ct.c_longlong), ("job_time", ct.c_longlong), ("flags", wt.DWORD),
        ("min_working_set", ct.c_size_t), ("max_working_set", ct.c_size_t),
        ("active_limit", wt.DWORD), ("affinity", ct.c_size_t), ("priority", wt.DWORD),
        ("scheduling", wt.DWORD),
    ]


class _ExtendedLimits(ct.Structure):
    _fields_ = [
        ("basic", _BasicLimits), ("io", ct.c_ulonglong * 6),
        ("process_memory", ct.c_size_t), ("job_memory", ct.c_size_t),
        ("peak_process_memory", ct.c_size_t), ("peak_job_memory", ct.c_size_t),
    ]


class _Accounting(ct.Structure):
    _fields_ = [
        ("times", ct.c_longlong * 4), ("faults", wt.DWORD), ("total", wt.DWORD),
        ("active", wt.DWORD), ("terminated", wt.DWORD),
    ]


class _StartupInfo(ct.Structure):
    _fields_ = [
        ("size", wt.DWORD), ("reserved", wt.LPWSTR), ("desktop", wt.LPWSTR), ("title", wt.LPWSTR),
        ("layout", wt.DWORD * 8), ("show", wt.WORD), ("reserved_size", wt.WORD),
        ("reserved_data", ct.c_void_p), ("stdin", wt.HANDLE), ("stdout", wt.HANDLE),
        ("stderr", wt.HANDLE), ("attributes", ct.c_void_p),
    ]


class _ProcessInfo(ct.Structure):
    _fields_ = [
        ("process", wt.HANDLE), ("thread", wt.HANDLE), ("pid", wt.DWORD), ("tid", wt.DWORD),
    ]


_kernel = ct.WinDLL("kernel32", use_last_error=True)


def _function(name, result, *args):
    function = getattr(_kernel, name)
    function.restype = result
    function.argtypes = args
    return function


_create_job = _function("CreateJobObjectW", wt.HANDLE, ct.c_void_p, wt.LPCWSTR)
_set_job = _function("SetInformationJobObject", wt.BOOL, wt.HANDLE, ct.c_int, ct.c_void_p, wt.DWORD)
_query_job = _function(
    "QueryInformationJobObject", wt.BOOL, wt.HANDLE, ct.c_int, ct.c_void_p, wt.DWORD,
    ct.POINTER(wt.DWORD),
)
_terminate_job = _function("TerminateJobObject", wt.BOOL, wt.HANDLE, wt.UINT)
_is_in_job = _function("IsProcessInJob", wt.BOOL, wt.HANDLE, wt.HANDLE, ct.POINTER(wt.BOOL))
_resume = _function("ResumeThread", wt.DWORD, wt.HANDLE)
_init_attributes = _function(
    "InitializeProcThreadAttributeList", wt.BOOL, ct.c_void_p, wt.DWORD, wt.DWORD,
    ct.POINTER(ct.c_size_t),
)
_update_attribute = _function(
    "UpdateProcThreadAttribute", wt.BOOL, ct.c_void_p, wt.DWORD, ct.c_size_t,
    ct.c_void_p, ct.c_size_t, ct.c_void_p, ct.c_void_p,
)
_delete_attributes = _function("DeleteProcThreadAttributeList", None, ct.c_void_p)
_create_process = _function(
    "CreateProcessW", wt.BOOL, wt.LPCWSTR, wt.LPWSTR, ct.c_void_p, ct.c_void_p, wt.BOOL,
    wt.DWORD, ct.c_void_p, wt.LPCWSTR, ct.POINTER(_StartupInfo), ct.POINTER(_ProcessInfo),
)


def _check(result):
    if not result:
        raise ct.WinError(ct.get_last_error())
    return result


def version() -> str:
    windows = sys.getwindowsversion()
    return f"Windows {windows.major}.{windows.minor}.{windows.build} / Python {sys.version.split()[0]}"


def qualify(directory: Path) -> process.Qualification:
    try:
        with tempfile.TemporaryDirectory(dir=directory) as tmp:
            root = Path(tmp).resolve()
            command = process.prepare_command(
                [str(Path(sys.executable).resolve()), "-I", "-c", "print('FORJA')"],
                cwd=root, write_root=root, scope=root, timeout=5,
            )
            result = process._execute_windows(command, process.prepare_receipt(root), 64)
            passed = result.succeeded and result.stdout.strip() == b"FORJA"
            reason = "Creación atómica y árbol vacío comprobados" if passed else result.reason
    except (OSError, process.MissionError) as exc:
        passed, reason = False, str(exc)
    return process.Qualification(process.METHOD, version(), passed, reason)


def _duplicate(handle, *, access=0, options=_winapi.DUPLICATE_SAME_ACCESS):
    current = _winapi.GetCurrentProcess()
    return _winapi.DuplicateHandle(current, handle, current, access, True, options)


# Variables que enlazan con la sesión de Claude Code que abrió el runner. Un intento no
# debe heredar su canal de mensajes, su token ni su identidad de sesión.
_PARENT_SESSION = (
    "CLAUDECODE", "CLAUDE_PID", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_MESSAGING_SOCKET",
    "CLAUDE_CODE_MESSAGING_TOKEN", "CLAUDE_CODE_CHILD_SESSION", "CLAUDE_CODE_CHILD_NOTES_DIR",
    "CLAUDE_CODE_SESSION_ATTENDED", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SSE_PORT",
)


def attempt_environment(receipt: str, environ=None) -> dict:
    """Entorno del guardián y del ejecutor: marca el intento y aísla la sesión padre."""
    environ = os.environ if environ is None else environ
    child = {key: value for key, value in environ.items() if key.upper() not in _PARENT_SESSION}
    child["FORJA_MISSION_ATTEMPT"] = Path(receipt).stem
    return child


def run_worker(command: process.Command, receipt: str, limit: int) -> process.ProcessResult:
    # El guardián conserva el Job, y recibe solo un handle SYNCHRONIZE del runner.
    request = {
        "argv": command.argv, "cwd": str(command.cwd), "timeout": command.timeout,
        "stdin": b64encode(command.stdin).decode("ascii"), "receipt": receipt, "limit": limit,
    }
    try:
        with tempfile.TemporaryFile(dir=Path(receipt).parent) as payload:
            payload.write(json.dumps(request).encode("ascii"))
            payload.seek(0)
            parent = _duplicate(_winapi.GetCurrentProcess(), access=_winapi.SYNCHRONIZE, options=0)
            try:
                startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [parent]})
                worker = subprocess.Popen(
                    [sys.executable, "-E", "-s", "-X", "utf8", "-m", "forja.mission.process_windows",
                     str(parent)],
                    cwd=Path(__file__).resolve().parents[2], stdin=payload, stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL, shell=False, close_fds=True, startupinfo=startup,
                    env=attempt_environment(receipt),
                    creationflags=_winapi.CREATE_NO_WINDOW,
                )
            finally:
                _winapi.CloseHandle(parent)
    except OSError as exc:
        return process.ProcessResult("launch_failed", True, f"No se inició el guardián: {exc}")

    try:
        with worker:
            try:
                # Windows limita las esperas en milisegundos. Para tiempos largos se
                # deja que el guardián imponga el plazo con su reloj monotónico.
                budget = command.timeout + _CLEANUP_SECONDS + 10
                timeout = budget if budget < _winapi.INFINITE / 1000 else None
                output, _ = worker.communicate(timeout=timeout)
            except BaseException:
                if worker.poll() is None:
                    worker.kill()
                raise
        if worker.returncode != 0:
            raise ValueError(f"El guardián terminó con código {worker.returncode}")
        values = json.loads(output)
        for key in ("stdout", "stderr"):
            values[key] = b64decode(values[key], validate=True)
        return process.ProcessResult(**values)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        phase = process._read_receipt(receipt)
        ended = True if phase in (process._PREPARED, process._ENDED) else None
        return process.ProcessResult("error", ended, f"El guardián no entregó resultado: {exc}")


def _job(cleanup):
    job = _check(_create_job(None, None))
    cleanup.callback(_winapi.CloseHandle, job)
    limits = _ExtendedLimits()
    limits.basic.flags = _KILL_ON_JOB_CLOSE
    _check(_set_job(job, _EXTENDED_LIMITS, ct.byref(limits), ct.sizeof(limits)))
    return job


def _make_pipe(cleanup, inherited):
    read, write = os.pipe()
    cleanup.callback(os.close, read)
    try:
        child = _duplicate(msvcrt.get_osfhandle(write))
    finally:
        os.close(write)
    inherited.callback(_winapi.CloseHandle, child)
    return read, child


def _launch(argv, cwd, job, handles):
    size = ct.c_size_t()
    _init_attributes(None, 2, 0, ct.byref(size))
    if not size.value:
        raise ct.WinError(ct.get_last_error())
    attributes = ct.create_string_buffer(size.value)
    _check(_init_attributes(attributes, 2, 0, ct.byref(size)))
    try:
        job_list = (wt.HANDLE * 1)(job)
        handle_list = (wt.HANDLE * len(handles))(*handles)
        for attr, values in ((_JOB_LIST, job_list), (_HANDLE_LIST, handle_list)):
            _check(_update_attribute(
                attributes, 0, attr, values, ct.sizeof(values), None, None,
            ))
        startup = _StartupInfo()
        startup.size = ct.sizeof(startup)
        startup.stdin, startup.stdout, startup.stderr = handles
        startup.layout[7] = _winapi.STARTF_USESTDHANDLES
        startup.attributes = ct.addressof(attributes)
        info = _ProcessInfo()
        _check(_create_process(
            argv[0], ct.create_unicode_buffer(subprocess.list2cmdline(argv)), None, None, True,
            _EXTENDED_STARTUPINFO_PRESENT | _CREATE_SUSPENDED | _winapi.CREATE_NO_WINDOW, None, cwd,
            ct.byref(startup), ct.byref(info),
        ))
        return info
    finally:
        _delete_attributes(attributes)


def _active_processes(job):
    accounting = _Accounting()
    _check(_query_job(job, _ACCOUNTING, ct.byref(accounting), ct.sizeof(accounting), None))
    return accounting.active


def _finished(handle):
    return _winapi.WaitForSingleObject(handle, 0) == _winapi.WAIT_OBJECT_0


def _resume_in_job(job, info, parent):
    member = wt.BOOL()
    _check(_is_in_job(info.process, job, ct.byref(member)))
    if not member.value:
        _winapi.TerminateProcess(info.process, 1)
        raise OSError("El proceso suspendido no pertenece al Job Object")
    if not _finished(parent) and _resume(info.thread) == 0xFFFFFFFF:
        raise ct.WinError(ct.get_last_error())


class _Capture:
    def __init__(self, fd, limit):
        self.fd = fd
        self.limit = limit
        self.data = bytearray()
        self.truncated = False

    def read(self):
        try:
            available, _ = _winapi.PeekNamedPipe(msvcrt.get_osfhandle(self.fd), 0)
        except OSError as exc:
            if exc.winerror == 109:  # ERROR_BROKEN_PIPE
                return 0
            raise
        if not available:
            return 0
        chunk = os.read(self.fd, min(available, 65536))
        keep = self.limit - len(self.data)
        self.data.extend(chunk[:keep])
        self.truncated |= len(chunk) > keep
        return len(chunk)


def _wait(job, child, parent, captures, timeout):
    deadline = monotonic() + timeout
    stopped = None
    while _active_processes(job):
        now = monotonic()
        if stopped is None and (now >= deadline or _finished(parent)):
            stopped = "timed_out" if now >= deadline else "interrupted"
            _check(_terminate_job(job, 1))
            deadline = now + _CLEANUP_SECONDS
        elif stopped is not None and now >= deadline:
            return process.ProcessResult(stopped, None, "El Job Object sigue activo tras el cierre")
        if not sum(stream.read() for stream in captures):
            sleep(0.01)
    # Los únicos escritores viven dentro del Job, ya vacío. Se drena el remanente.
    while sum(stream.read() for stream in captures):
        pass
    # La contabilidad del Job acredita el cierre del árbol. La señal del proceso
    # raíz puede llegar después y solo se usa para consultar su código de salida.
    root_signaled = (_winapi.WaitForSingleObject(child, _ROOT_SIGNAL_MS) == _winapi.WAIT_OBJECT_0
                     if stopped is None else _finished(child))
    exit_code = _winapi.GetExitCodeProcess(child) if root_signaled else None
    if stopped == "timed_out":
        return process.ProcessResult(stopped, True, "Timeout y árbol cerrado", exit_code)
    if stopped == "interrupted":
        return process.ProcessResult(stopped, True, "Runner terminado y árbol cerrado", exit_code)
    if exit_code is None:
        return process.ProcessResult("error", True, "Árbol cerrado sin código de salida confirmado")
    return process.ProcessResult("exited", True, f"Proceso terminado con código {exit_code}", exit_code)


def _arm(receipt):
    if process._read_receipt(receipt) != process._PREPARED:
        return False
    with Path(receipt).open("r+b", buffering=0) as stream:
        # La reserva de un byte fuera del contenido serializa la toma del recibo.
        stream.seek(4096)
        msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        stream.seek(0)
        if stream.read(len(process._ENDED) + 1) != process._PREPARED:
            return False
        stream.write(b"armed\n")
        os.fsync(stream.fileno())
        return True


def _supervise(request, parent):
    receipt = request["receipt"]
    if not _arm(receipt):
        return process.ProcessResult("blocked", None, "El recibo ya se usó o no es accesible")
    created = False
    captures = ()
    try:
        with ExitStack() as cleanup:
            if _finished(parent):
                result = process.ProcessResult("interrupted", True, "Runner terminado antes del lanzamiento")
            else:
                job = _job(cleanup)
                stdin = cleanup.enter_context(tempfile.TemporaryFile(dir=Path(receipt).parent))
                stdin.write(b64decode(request["stdin"], validate=True))
                stdin.seek(0)
                with ExitStack() as inherited:
                    child_stdin = _duplicate(msvcrt.get_osfhandle(stdin.fileno()))
                    inherited.callback(_winapi.CloseHandle, child_stdin)
                    stdout, child_stdout = _make_pipe(cleanup, inherited)
                    stderr, child_stderr = _make_pipe(cleanup, inherited)
                    info = _launch(
                        request["argv"], request["cwd"], job, (child_stdin, child_stdout, child_stderr),
                    )
                    created = True
                    cleanup.callback(_winapi.CloseHandle, info.process)
                    cleanup.callback(_winapi.CloseHandle, info.thread)
                captures = tuple(_Capture(fd, request["limit"]) for fd in (stdout, stderr))
                _resume_in_job(job, info, parent)
                result = _wait(job, info.process, parent, captures, request["timeout"])
    except OSError as exc:
        if created:
            result = process.ProcessResult("error", None, f"Cierre del Job Object incierto: {exc}")
        else:
            result = process.ProcessResult("launch_failed", True, f"No se creó el proceso en el Job Object: {exc}")
    if result.process_ended is True:
        process._record_end(receipt)
    if captures:
        stdout, stderr = captures
        result = replace(
            result, stdout=bytes(stdout.data), stderr=bytes(stderr.data),
            stdout_truncated=stdout.truncated, stderr_truncated=stderr.truncated,
        )
    return result


def _worker(parent):
    try:
        result = _supervise(json.load(sys.stdin), parent)
    finally:
        _winapi.CloseHandle(parent)
    try:
        values = asdict(result)
        for key in ("stdout", "stderr"):
            values[key] = b64encode(values[key]).decode("ascii")
        sys.stdout.write(json.dumps(values) + "\n")
        sys.stdout.flush()
    except BrokenPipeError:
        pass  # El recibo ya registra el cierre si el runner murió.


if __name__ == "__main__":
    _worker(int(sys.argv[1]))
