"""A1 · retira las ACE Deny de un SID en un árbol, sin tocar nada más (requiere administrador).

Motivo: con el token elevado del mismo usuario, la ACE Deny (control total) le niega WRITE_DAC
sobre archivos de otro propietario, e `icacls /remove:d` no puede reescribirlos. Este script
habilita SeBackupPrivilege y SeRestorePrivilege, abre cada objeto con semántica de copia de
seguridad y elimina únicamente las ACE ACCESS_DENIED cuyo SID es el indicado. Conserva el
propietario, el resto de ACE y el estado de protección. No sigue puntos de reanálisis.

Uso (elevado): python -X utf8 a1_acl_repair.py SID REGISTRO RAÍZ [RAÍZ…] [--dry-run]
"""

import ctypes
from ctypes import wintypes as wt
import json
import os
import sys

advapi = ctypes.WinDLL("advapi32", use_last_error=True)
kernel = ctypes.WinDLL("kernel32", use_last_error=True)

SE_FILE_OBJECT, DACL_INFO = 1, 0x4
ACCESS_DENIED_ACE_TYPE = 1
READ_CONTROL, WRITE_DAC = 0x00020000, 0x00040000
SHARE_ALL, OPEN_EXISTING = 0x7, 3
BACKUP_SEMANTICS, OPEN_REPARSE = 0x02000000, 0x00200000
INVALID = wt.HANDLE(-1).value


class LUID(ctypes.Structure):
    _fields_ = [("LowPart", wt.DWORD), ("HighPart", wt.LONG)]


class LUID_AND_ATTRIBUTES(ctypes.Structure):
    _fields_ = [("Luid", LUID), ("Attributes", wt.DWORD)]


class TOKEN_PRIVILEGES(ctypes.Structure):
    _fields_ = [("PrivilegeCount", wt.DWORD), ("Privileges", LUID_AND_ATTRIBUTES * 1)]


class ACL_SIZE_INFORMATION(ctypes.Structure):
    _fields_ = [("AceCount", wt.DWORD), ("AclBytesInUse", wt.DWORD), ("AclBytesFree", wt.DWORD)]


class ACE_HEADER(ctypes.Structure):
    _fields_ = [("AceType", ctypes.c_ubyte), ("AceFlags", ctypes.c_ubyte), ("AceSize", wt.WORD)]


kernel.CreateFileW.restype = wt.HANDLE
kernel.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.c_void_p, wt.DWORD, wt.DWORD, wt.HANDLE]
advapi.GetSecurityInfo.argtypes = [wt.HANDLE, ctypes.c_int, wt.DWORD, ctypes.c_void_p, ctypes.c_void_p,
                                   ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
advapi.SetSecurityInfo.argtypes = [wt.HANDLE, ctypes.c_int, wt.DWORD, ctypes.c_void_p, ctypes.c_void_p,
                                   ctypes.c_void_p, ctypes.c_void_p]
advapi.GetAce.argtypes = [ctypes.c_void_p, wt.DWORD, ctypes.POINTER(ctypes.c_void_p)]
advapi.DeleteAce.argtypes = [ctypes.c_void_p, wt.DWORD]
advapi.EqualSid.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
advapi.GetAclInformation.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wt.DWORD, ctypes.c_int]
advapi.ConvertStringSidToSidW.argtypes = [wt.LPCWSTR, ctypes.POINTER(ctypes.c_void_p)]
kernel.LocalFree.argtypes = [ctypes.c_void_p]
advapi.SetKernelObjectSecurity.argtypes = [wt.HANDLE, wt.DWORD, ctypes.c_void_p]


def enable(*names):
    token = wt.HANDLE()
    if not advapi.OpenProcessToken(kernel.GetCurrentProcess(), 0x0020 | 0x0008, ctypes.byref(token)):
        raise ctypes.WinError(ctypes.get_last_error())
    for name in names:
        tp = TOKEN_PRIVILEGES(1)
        if not advapi.LookupPrivilegeValueW(None, name, ctypes.byref(tp.Privileges[0].Luid)):
            raise ctypes.WinError(ctypes.get_last_error())
        tp.Privileges[0].Attributes = 0x2
        advapi.AdjustTokenPrivileges(token, False, ctypes.byref(tp), 0, None, None)
        if ctypes.get_last_error() != 0:
            raise OSError(f"No se pudo habilitar {name} (¿sin elevación?)")
    kernel.CloseHandle(token)


def repair(path, sid, dry_run):
    """Devuelve el número de ACE Deny del SID encontradas (y retiradas si no es simulación)."""
    handle = kernel.CreateFileW(path, READ_CONTROL | WRITE_DAC, SHARE_ALL, None, OPEN_EXISTING,
                                BACKUP_SEMANTICS | OPEN_REPARSE, None)
    if handle == INVALID or handle is None:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        dacl, descriptor = ctypes.c_void_p(), ctypes.c_void_p()
        error = advapi.GetSecurityInfo(handle, SE_FILE_OBJECT, DACL_INFO, None, None,
                                       ctypes.byref(dacl), None, ctypes.byref(descriptor))
        if error:
            raise ctypes.WinError(error)
        try:
            if not dacl.value:
                return 0
            info = ACL_SIZE_INFORMATION()
            advapi.GetAclInformation(dacl, ctypes.byref(info), ctypes.sizeof(info), 2)
            matches = []
            for index in range(info.AceCount):
                ace = ctypes.c_void_p()
                advapi.GetAce(dacl, index, ctypes.byref(ace))
                header = ACE_HEADER.from_address(ace.value)
                if header.AceType == ACCESS_DENIED_ACE_TYPE and advapi.EqualSid(ace.value + 8, sid):
                    matches.append(index)
            if matches and not dry_run:
                for index in reversed(matches):
                    if not advapi.DeleteAce(dacl, index):
                        raise ctypes.WinError(ctypes.get_last_error())
                # SetKernelObjectSecurity escribe solo este objeto: SetSecurityInfo propagaría la
                # herencia y reescribiría subárboles completos en cada directorio visitado.
                if not advapi.SetKernelObjectSecurity(handle, DACL_INFO, descriptor):
                    raise ctypes.WinError(ctypes.get_last_error())
            return len(matches)
        finally:
            kernel.LocalFree(descriptor)
    finally:
        kernel.CloseHandle(handle)


def main(argv):
    dry_run = "--dry-run" in argv
    privileged = "--no-privileges" not in argv  # solo para probar sobre objetos propios
    args = [a for a in argv if a not in ("--dry-run", "--no-privileges")]
    sid_text, log_path, roots = args[0], args[1], args[2:]
    sid = ctypes.c_void_p()
    if not advapi.ConvertStringSidToSidW(sid_text, ctypes.byref(sid)):
        raise ctypes.WinError(ctypes.get_last_error())
    if privileged:
        enable("SeBackupPrivilege", "SeRestorePrivilege")
    totals = {"objects": 0, "with_deny": 0, "aces": 0, "errors": 0, "dry_run": dry_run}
    with open(log_path, "a", encoding="utf-8") as log:
        def visit(path):
            totals["objects"] += 1
            try:
                found = repair("\\\\?\\" + os.path.abspath(path), sid, dry_run)
            except OSError as exc:
                totals["errors"] += 1
                log.write(f"ERROR\t{path}\t{exc}\n")
                return
            if found:
                totals["with_deny"] += 1
                totals["aces"] += found
                log.write(f"{'SIMULADO' if dry_run else 'RETIRADO'}\t{found}\t{path}\n")

        # Se repara cada directorio ANTES de listarlo: su ACE Deny podría impedir el listado.
        stack = list(reversed(roots))
        while stack:
            directory = stack.pop()
            visit(directory)
            try:
                entries = list(os.scandir(directory))
            except OSError as exc:
                totals["errors"] += 1
                log.write(f"ERROR-LISTADO\t{directory}\t{exc}\n")
                continue
            for entry in entries:
                if entry.is_dir(follow_symlinks=False) and not entry.is_junction():
                    stack.append(entry.path)
                else:
                    visit(entry.path)
        log.write(json.dumps(totals) + "\n")
    print(json.dumps(totals))


if __name__ == "__main__":
    main(sys.argv[1:])
