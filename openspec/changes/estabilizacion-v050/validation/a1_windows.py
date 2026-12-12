"""Contabilidad de Job y eventos nativos del árbol propio, sin adjuntarse a otros procesos."""

import _winapi
from contextlib import contextmanager, ExitStack
import ctypes as ct
from ctypes import wintypes as wt
import subprocess
from time import monotonic

# El controlador importa estos tipos de la copia exportada de FORJA.
from forja.mission import process_windows as win


DEBUG_PROCESS = 0x1
CREATE_UNICODE_ENVIRONMENT = 0x400
SECURITY_CAPABILITIES = 0x20009
ALL_APPLICATION_PACKAGES_POLICY = 0x2000F
DBG_CONTINUE = 0x10002
DBG_EXCEPTION_NOT_HANDLED = 0x80010001
EXCEPTION, CREATE_PROCESS, EXIT_PROCESS, LOAD_DLL, RIP = 1, 3, 5, 6, 9


class SecurityCapabilities(ct.Structure):
    _fields_ = [("sid", ct.c_void_p), ("capabilities", ct.c_void_p),
                ("count", wt.DWORD), ("reserved", wt.DWORD)]


class Image(ct.Structure):
    _fields_ = [("file", wt.HANDLE), ("base", ct.c_void_p)]


class Created(ct.Structure):
    _fields_ = [("file", wt.HANDLE), ("process", wt.HANDLE), ("thread", wt.HANDLE),
                ("base", ct.c_void_p)]


class ExceptionRecord(ct.Structure):
    _fields_ = [("code", wt.DWORD), ("flags", wt.DWORD), ("record", ct.c_void_p),
                ("address", ct.c_void_p), ("parameters", wt.DWORD), ("values", ct.c_size_t * 15)]


class DebugException(ct.Structure):
    _fields_ = [("record", ExceptionRecord), ("first_chance", wt.DWORD)]


class DebugData(ct.Union):
    _fields_ = [("created", Created), ("image", Image), ("exit_code", wt.DWORD),
                ("exception", DebugException)]


class DebugEvent(ct.Structure):
    _fields_ = [("code", wt.DWORD), ("pid", wt.DWORD), ("tid", wt.DWORD), ("data", DebugData)]


wait_event = win._function("WaitForDebugEvent", wt.BOOL, ct.POINTER(DebugEvent), wt.DWORD)
continue_event = win._function("ContinueDebugEvent", wt.BOOL, wt.DWORD, wt.DWORD, wt.DWORD)
path_from_file = win._function(
    "GetFinalPathNameByHandleW", wt.DWORD, wt.HANDLE, wt.LPWSTR, wt.DWORD, wt.DWORD
)
path_from_process = win._function(
    "QueryFullProcessImageNameW", wt.BOOL, wt.HANDLE, wt.DWORD, wt.LPWSTR, ct.POINTER(wt.DWORD)
)
path_from_mapping = win._function(
    "K32GetMappedFileNameW", wt.DWORD, wt.HANDLE, ct.c_void_p, wt.LPWSTR, wt.DWORD
)
local_free = win._function("LocalFree", ct.c_void_p, ct.c_void_p)


def bind(dll, name, result, *args):
    function = getattr(dll, name)
    function.argtypes, function.restype = args, result
    return function


def check(result, operation):
    if not result:
        exc = ct.WinError(ct.get_last_error())
        exc.a1_operation = operation
        raise exc


advapi = ct.WinDLL("advapi32", use_last_error=True)
userenv = ct.WinDLL("userenv", use_last_error=True)
open_token = bind(advapi, "OpenProcessToken", wt.BOOL, wt.HANDLE, wt.DWORD, ct.POINTER(wt.HANDLE))
token_information = bind(advapi, "GetTokenInformation", wt.BOOL,
                         wt.HANDLE, ct.c_int, ct.c_void_p, wt.DWORD, ct.POINTER(wt.DWORD))
equal_sid = bind(advapi, "EqualSid", wt.BOOL, ct.c_void_p, ct.c_void_p)
sid_to_string = bind(advapi, "ConvertSidToStringSidW", wt.BOOL, ct.c_void_p, ct.POINTER(wt.LPWSTR))
free_sid = bind(advapi, "FreeSid", ct.c_void_p, ct.c_void_p)
get_container_folder = bind(userenv, "GetAppContainerFolderPath", ct.c_long,
                            wt.LPCWSTR, ct.POINTER(wt.LPWSTR))
free_container_folder = bind(ct.WinDLL("ole32"), "CoTaskMemFree", None, ct.c_void_p)


@contextmanager
def temporary_sid(name):
    derive = bind(userenv, "DeriveAppContainerSidFromAppContainerName",
                  ct.c_long, wt.LPCWSTR, ct.POINTER(ct.c_void_p))
    sid = ct.c_void_p()
    result = derive(name, ct.byref(sid))
    if result != 0:
        exc = ct.WinError(result & 0xFFFF)
        exc.a1_operation = "DeriveAppContainerSidFromAppContainerName"
        raise exc
    try:
        string = wt.LPWSTR()
        win._check(sid_to_string(sid, ct.byref(string)))
        try:
            yield sid, string.value
        finally:
            local_free(ct.cast(string, ct.c_void_p))
    finally:
        free_sid(sid)


def container_folder_status(sid_string):
    path = wt.LPWSTR()
    result = get_container_folder(sid_string, ct.byref(path))
    if path:
        free_container_folder(ct.cast(path, ct.c_void_p))
    return f"0x{result & 0xFFFFFFFF:08X}"


def has_expected_token(process, sid):
    if sid is None:
        return None
    token = wt.HANDLE()
    win._check(open_token(process, 8, ct.byref(token)))  # TOKEN_QUERY
    try:
        size = wt.DWORD()
        token_information(token, 31, None, 0, ct.byref(size))  # TokenAppContainerSid
        if not size.value:
            raise ct.WinError(ct.get_last_error())
        buffer = ct.create_string_buffer(size.value)
        win._check(token_information(token, 31, buffer, size, ct.byref(size)))
        actual = ct.cast(buffer, ct.POINTER(ct.c_void_p)).contents
        return bool(actual.value and equal_sid(actual, sid))
    finally:
        _winapi.CloseHandle(token.value)


def launch(argv, cwd, env, job, sid, lpac):
    attributes = [(win._JOB_LIST, (wt.HANDLE * 1)(job))]
    if sid is not None:
        attributes.append((SECURITY_CAPABILITIES, SecurityCapabilities(sid, None, 0, 0)))
        if lpac:
            attributes.append((ALL_APPLICATION_PACKAGES_POLICY, wt.DWORD(1)))  # OPT_OUT
    size = ct.c_size_t()
    win._init_attributes(None, len(attributes), 0, ct.byref(size))
    if not size.value:
        raise ct.WinError(ct.get_last_error())
    buffer = ct.create_string_buffer(size.value)
    check(win._init_attributes(buffer, len(attributes), 0, ct.byref(size)),
          "InitializeProcThreadAttributeList")
    try:
        for attribute, value in attributes:
            check(win._update_attribute(
                buffer, 0, attribute, ct.byref(value), ct.sizeof(value), None, None,
            ), f"UpdateProcThreadAttribute({attribute:#x})")
        startup = win._StartupInfo()
        startup.size = ct.sizeof(startup)
        startup.attributes = ct.addressof(buffer)
        info = win._ProcessInfo()
        block = ct.create_unicode_buffer("\0".join(
            f"{key}={value}" for key, value in sorted(env.items(), key=lambda pair: pair[0].upper())
        ) + "\0")
        flags = win._EXTENDED_STARTUPINFO_PRESENT | CREATE_UNICODE_ENVIRONMENT | DEBUG_PROCESS
        check(win._create_process(
            argv[0], ct.create_unicode_buffer(subprocess.list2cmdline(argv)), None, None, False,
            flags | _winapi.CREATE_NO_WINDOW, block, str(cwd), ct.byref(startup), ct.byref(info),
        ), "CreateProcessW")
        return info
    finally:
        win._delete_attributes(buffer)


def image_path(file, process, base, *, executable=False):
    buffer = ct.create_unicode_buffer(32768)
    if file:
        try:
            if 0 < path_from_file(file, buffer, len(buffer), 0) < len(buffer):
                return buffer.value
        finally:
            _winapi.CloseHandle(file)
    if executable and path_from_process(process, 0, buffer, ct.byref(wt.DWORD(len(buffer)))):
        return buffer.value
    if process and base and 0 < path_from_mapping(process, base, buffer, len(buffer)) < len(buffer):
        return buffer.value
    return None


def accounting(job):
    counts = win._Accounting()
    win._check(win._query_job(job, win._ACCOUNTING, ct.byref(counts), ct.sizeof(counts), None))
    return {"total": counts.total, "active": counts.active, "terminated": counts.terminated}


def capture(job, sid, trace, timeout):
    live = {}
    deadline = monotonic() + timeout
    seen = False
    while True:
        if monotonic() >= deadline:
            if trace["timed_out"]:
                raise TimeoutError("El Job Object no terminó tras la cancelación")
            trace["timed_out"] = True
            win._check(win._terminate_job(job, 86))
            deadline = monotonic() + 5
        event = DebugEvent()
        if not wait_event(ct.byref(event), 50):
            if ct.get_last_error() != 121:  # ERROR_SEM_TIMEOUT
                raise ct.WinError(ct.get_last_error())
            trace["job"] = accounting(job)
            if seen and not live and not trace["job"]["active"]:
                return
            continue
        code, pid, data = event.code, event.pid, event.data
        status = DBG_CONTINUE
        try:
            if code == CREATE_PROCESS:
                seen = True
                info = data.created
                path = image_path(info.file, info.process, info.base, executable=True)
                try:
                    token_ok = has_expected_token(info.process, sid)
                except OSError:
                    token_ok = False
                row = {"pid": pid, "image": path, "expected_token": token_ok,
                       "exit_code": None, "images": []}
                trace["processes"].append(row)
                live[pid] = (info.process, row)
            elif code == LOAD_DLL:
                process, row = live[pid]
                row["images"].append(image_path(data.image.file, process, data.image.base))
            elif code == EXIT_PROCESS:
                _, row = live.pop(pid)
                row["exit_code"] = data.exit_code
            elif code == EXCEPTION:
                # El breakpoint inicial del cargador debe continuarse. Otras
                # excepciones se entregan al programa para conservar su manejo.
                status = (DBG_CONTINUE if data.exception.record.code in (0x80000003, 0x4000001F)
                          else DBG_EXCEPTION_NOT_HANDLED)
            elif code == RIP:
                trace["rip_events"] += 1
        finally:
            win._check(continue_event(pid, event.tid, status))


def trace_tree(argv, cwd, env, trace, *, sid=None, lpac=False, timeout=120):
    trace.update(processes=[], timed_out=False, rip_events=0)
    with ExitStack() as cleanup:
        job = win._job(cleanup)
        info = launch(argv, cwd, env, job, sid, lpac)
        cleanup.callback(_winapi.CloseHandle, info.thread)
        cleanup.callback(_winapi.CloseHandle, info.process)
        trace["root_pid"] = info.pid
        capture(job, sid, trace, timeout)
