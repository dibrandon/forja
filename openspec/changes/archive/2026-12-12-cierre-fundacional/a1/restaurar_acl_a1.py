"""Reparación puntual de A1 en el host Windows. Ejecutar mediante restaurar_acl_a1.ps1."""

import ctypes as ct
from ctypes import wintypes as w
from collections import Counter
from contextlib import contextmanager
import json
import os
from pathlib import Path
import struct
import sys
import traceback


ROOTS = (
    r"D:\dev\central-agentes-lab",
    r"D:\dev\worktrees\dw-forge-integration-13",
    r"D:\dev\worktrees\dw-forge-local-worker-11",
    r"D:\dev\worktrees\dw-forge-local-worker-12",
)
READ_CONTROL, WRITE_DAC = 0x20000, 0x40000
DIRECTORY, REPARSE = 0x10, 0x400
OWNER_GROUP_DACL, DACL = 7, 4
HANDLE_INVALID = w.HANDLE(-1).value
pointer = ct.c_void_p
out_pointer = ct.POINTER(pointer)
kernel = ct.WinDLL("kernel32", use_last_error=True)
advapi = ct.WinDLL("advapi32", use_last_error=True)


def api(dll, name, result, *args):
    func = getattr(dll, name)
    func.restype, func.argtypes = result, args
    return func


create = api(kernel, "CreateFileW", w.HANDLE, w.LPCWSTR, w.DWORD, w.DWORD,
             pointer, w.DWORD, w.DWORD, w.HANDLE)
close = api(kernel, "CloseHandle", w.BOOL, w.HANDLE)
free = api(kernel, "LocalFree", pointer, pointer)
process = api(kernel, "GetCurrentProcess", w.HANDLE)
file_info = api(kernel, "GetFileInformationByHandle", w.BOOL, w.HANDLE, pointer)
dir_info = api(kernel, "GetFileInformationByHandleEx", w.BOOL, w.HANDLE, ct.c_int, pointer, w.DWORD)
open_token = api(advapi, "OpenProcessToken", w.BOOL, w.HANDLE, w.DWORD, out_pointer)
lookup = api(advapi, "LookupPrivilegeValueW", w.BOOL, w.LPCWSTR, w.LPCWSTR, pointer)
adjust = api(advapi, "AdjustTokenPrivileges", w.BOOL, w.HANDLE, w.BOOL, pointer,
             w.DWORD, pointer, pointer)
get_security = api(advapi, "GetSecurityInfo", w.DWORD, w.HANDLE, ct.c_int, w.DWORD,
                   out_pointer, out_pointer, out_pointer, pointer, out_pointer)
set_security = api(advapi, "SetKernelObjectSecurity", w.BOOL, w.HANDLE, w.DWORD, pointer)
get_control = api(advapi, "GetSecurityDescriptorControl", w.BOOL, pointer,
                  ct.POINTER(w.WORD), ct.POINTER(w.DWORD))
set_control = api(advapi, "SetSecurityDescriptorControl", w.BOOL, pointer, w.WORD, w.WORD)
get_ace = api(advapi, "GetAce", w.BOOL, pointer, w.DWORD, out_pointer)
delete_ace = api(advapi, "DeleteAce", w.BOOL, pointer, w.DWORD)
sid_length = api(advapi, "GetLengthSid", w.DWORD, pointer)
convert_sid = api(advapi, "ConvertStringSidToSidW", w.BOOL, w.LPCWSTR, out_pointer)
convert_sddl = api(advapi, "ConvertSecurityDescriptorToStringSecurityDescriptorW", w.BOOL,
                   pointer, w.DWORD, w.DWORD, out_pointer, pointer)


def checked(result):
    if not result:
        raise ct.WinError(ct.get_last_error())


def privileges(write):
    token = pointer()
    checked(open_token(process(), 0x28, ct.byref(token)))
    try:
        names = ("SeBackupPrivilege", "SeRestorePrivilege") if write else ("SeBackupPrivilege",)
        for name in names:
            data = (w.DWORD * 4)(1, 0, 0, 2)
            checked(lookup(None, name, ct.byref(data, ct.sizeof(w.DWORD))))
            ct.set_last_error(0)
            checked(adjust(token, False, data, 0, None, None))
            if ct.get_last_error():
                raise ct.WinError(ct.get_last_error())
    finally:
        close(token)


@contextmanager
def opened(path, access):
    handle = create("\\\\?\\" + path, access, 7, None, 3, 0x02200000, None)
    if handle == HANDLE_INVALID:
        raise OSError(f"{path}: {ct.WinError(ct.get_last_error())}")
    try:
        yield handle
    except OSError as error:
        raise OSError(f"{path}: {error}") from error
    finally:
        close(handle)


def identity(handle):
    # BY_HANDLE_FILE_INFORMATION: atributos, tres FILETIME, volumen, tamaño, enlaces e índice.
    fields = (w.DWORD * 13)()
    checked(file_info(handle, fields))
    return [fields[7], fields[11], fields[12]], fields[10], fields[0]


def children(handle):
    # FileFullDirectoryInfo: FILE_FULL_DIR_INFO tiene FileName en el desplazamiento 68.
    buf = (ct.c_uint64 * 8192)()
    while dir_info(handle, 14, buf, ct.sizeof(buf)):
        base = ct.addressof(buf)
        pos = 0
        while True:
            offset = w.DWORD.from_address(base + pos).value
            attrs, size = struct.unpack("<II", ct.string_at(base + pos + 56, 8))
            end = pos + 68 + size
            if not size or size % 2 or end > ct.sizeof(buf) or (
                offset and (pos + offset < end or pos + offset + 68 > ct.sizeof(buf))
            ):
                raise OSError("Respuesta de enumeración inválida")
            name = ct.wstring_at(base + pos + 68, size // 2)
            if name not in (".", ".."):
                if any(c in name for c in ("\\", "/", ":", "\x00")):
                    raise OSError(f"Nombre de directorio inesperado: {name!r}")
                yield name, attrs
            if not offset:
                break
            pos += offset
    error = ct.get_last_error()
    if error != 18:  # ERROR_NO_MORE_FILES
        raise ct.WinError(error)


@contextmanager
def security(handle):
    owner, group, acl, desc = pointer(), pointer(), pointer(), pointer()
    error = get_security(handle, 1, OWNER_GROUP_DACL, ct.byref(owner), ct.byref(group),
                         ct.byref(acl), None, ct.byref(desc))
    if error:
        raise ct.WinError(error)
    try:
        if not (owner.value and group.value and acl.value):
            raise OSError("Descriptor sin propietario, grupo o DACL")
        control, rev = w.WORD(), w.DWORD()
        checked(get_control(desc, ct.byref(control), ct.byref(rev)))
        ace_count = w.WORD.from_address(acl.value + 4).value
        aces = []
        for index in range(ace_count):
            ace = pointer()
            checked(get_ace(acl, index, ct.byref(ace)))
            size = w.WORD.from_address(ace.value + 2).value
            aces.append(ct.string_at(ace, size).hex())
        yield {"owner": ct.string_at(owner, sid_length(owner)).hex(),
               "group": ct.string_at(group, sid_length(group)).hex(),
               "control": control.value, "revision": ct.c_ubyte.from_address(acl.value).value,
               "aces": aces}, acl, desc
    finally:
        free(desc)


def sddl(desc):
    value = pointer()
    checked(convert_sddl(desc, 1, DACL, ct.byref(value), None))
    try:
        return ct.wstring_at(value)
    finally:
        free(value)


def deny_for_user(ace, user):
    raw = bytes.fromhex(ace)
    return len(raw) == 8 + len(user) and raw[0] == 1 and raw[8:] == user


def candidate(ace, attributes):
    # icacls añadió (OI)(IO)(F) en la raíz y después (F) sobre la raíz.
    # La DACL original permite comparar las raíces de forma independiente.
    raw = bytes.fromhex(ace)
    flags, mask = raw[1], int.from_bytes(raw[4:8], "little")
    if attributes & DIRECTORY:
        return flags == 0x19 and mask in (0x1F01FF, 0x10000000)
    return flags == 0x10 and mask == 0x1F01FF


def walk(roots, originals):
    for root in roots:
        stack = [(root, DIRECTORY)]
        while stack:
            path, hinted = stack.pop()
            descend = hinted & (DIRECTORY | REPARSE) == DIRECTORY
            with opened(path, READ_CONTROL | (1 if descend else 0)) as handle:
                file_id, links, attrs = identity(handle)
                if (attrs ^ hinted) & (DIRECTORY | REPARSE):
                    raise OSError(f"Cambió el tipo del objeto: {path}")
                with security(handle) as (acl, _, desc):
                    if path == root and originals and sddl(desc) != originals[root]:
                        raise OSError(f"La DACL raíz difiere del respaldo original: {root}")
                    yield {"path": path, "id": file_id, "links": links,
                           "attributes": attrs, "acl": acl}
                if descend:
                    stack.extend((os.path.join(path, name), flags) for name, flags in children(handle))


def inventory(roots, originals, output):
    snap = {}
    with output.open("x", encoding="utf-8") as file:
        for row in walk(roots, originals):
            key = row["path"]
            if key in snap:
                raise OSError(f"Objeto repetido: {key}")
            snap[key] = row
            file.write(json.dumps(row) + "\n")
        file.flush()
        os.fsync(file.fileno())
    return snap


def plan(snapshot, roots, user):
    aliases = Counter(tuple(row["id"]) for row in snapshot.values())
    changes = {}
    for path, row in snapshot.items():
        if path in roots:
            continue
        indexes = [i for i, ace in enumerate(row["acl"]["aces"])
                   if deny_for_user(ace, user)]
        if indexes:
            if not all(candidate(row["acl"]["aces"][i], row["attributes"]) for i in indexes):
                raise OSError(f"ACE Deny del usuario con firma distinta de A1: {path}")
            if row["attributes"] & REPARSE:
                raise OSError(f"ACE candidata en un punto de reanálisis: {path}")
            if not row["attributes"] & DIRECTORY and aliases[tuple(row["id"])] != row["links"]:
                raise OSError(f"Enlaces físicos fuera del inventario: {path}")
            changes[path] = indexes
    return changes


def expected(row, indexes):
    acl = row["acl"]
    return {**acl, "aces": [ace for i, ace in enumerate(acl["aces"]) if i not in indexes]}


def apply(snapshot, changes, output):
    with output.open("x", encoding="utf-8", buffering=1) as log:
        for path, indexes in changes.items():
            row = snapshot[path]
            with opened(path, READ_CONTROL | WRITE_DAC) as handle:
                if identity(handle) != (row["id"], row["links"], row["attributes"]):
                    raise OSError(f"Cambió la identidad del objeto: {path}")
                with security(handle) as (actual, acl, desc):
                    if actual == expected(row, indexes):
                        continue  # Alias de otro enlace físico ya reparado.
                    if actual != row["acl"]:
                        raise OSError(f"Cambió la DACL desde el inventario: {path}")
                    for index in reversed(indexes):
                        checked(delete_ace(acl, index))
                    # Indicar al kernel que conserve SE_DACL_AUTO_INHERITED al escribir.
                    if actual["control"] & 0x400:
                        checked(set_control(desc, 0x100, 0x100))
                    checked(set_security(handle, DACL, desc))
                with security(handle) as (actual, _, _):
                    if actual != expected(row, indexes):
                        raise OSError(f"La lectura posterior de la DACL difiere: {path}")
                log.write(json.dumps({"path": path, "entries_removed": len(indexes)}) + "\n")


def verify(before, after, changes):
    if before.keys() != after.keys():
        raise OSError("El conjunto de rutas difiere entre inventarios")
    for path, row in before.items():
        if {**row, "acl": expected(row, changes.get(path, ()))} != after[path]:
            raise OSError(f"El objeto no coincide con la restauración prevista: {path}")


def main(output, evidence, sid, mode, probe=None):
    output = Path(output)
    roots = (probe,) if probe else ROOTS
    originals = {}
    if not probe:
        for root in roots:
            tag = root.replace(":", "_").replace("\\", "_")
            lines = (Path(evidence) / f"acl-{tag}.txt").read_text(
                encoding="utf-16-le"
            ).lstrip("\ufeff").splitlines()
            if len(lines) != 2 or lines[0].lower() != os.path.basename(root).lower():
                raise OSError(f"Respaldo original inesperado: {root}")
            originals[root] = lines[1]
    token_sid = pointer()
    checked(convert_sid(sid, ct.byref(token_sid)))
    try:
        user = ct.string_at(token_sid, sid_length(token_sid))
    finally:
        free(token_sid)
    if mode != "probe":
        privileges(mode in ("repair", "probe-elevated"))
    before = inventory(roots, originals, output / "acl-antes.jsonl")
    changes = plan(before, roots, user)
    summary = {"objects": len(before), "candidates": len(changes),
               "aces": sum(map(len, changes.values())), "owners": dict(Counter(
                   before[path]["acl"]["owner"] for path in changes))}
    print(json.dumps(summary), flush=True)
    if probe and not changes:
        raise OSError("El ensayo no generó ACE de A1")
    if mode in ("repair", "probe", "probe-elevated"):
        apply(before, changes, output / "acl-reparacion.jsonl")
        after = inventory(roots, originals, output / "acl-despues.jsonl")
        verify(before, after, changes)
        if plan(after, roots, user):
            raise OSError("Quedan ACE candidatas")
        print(json.dumps({"status": "verified", "objects": len(after), "errors": 0}), flush=True)


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (OSError, ValueError):
        traceback.print_exc(file=sys.stdout)
        sys.exit(1)
