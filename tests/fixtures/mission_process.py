"""Procesos sintéticos para ensayar el supervisor sin ejecutores externos."""

import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep


def command(mode, *args):
    return [sys.executable, "-I", str(Path(__file__).resolve()), mode, *map(str, args)]


def wait_for(path):
    deadline = monotonic() + 15
    while not path.exists():
        if monotonic() >= deadline:
            raise TimeoutError(path)
        sleep(0.01)


def stay(marker):
    marker.write_text(str(os.getpid()), encoding="ascii")
    sleep(20)


def tree(root):
    with subprocess.Popen(command("stay", root / "descendant"), close_fds=False) as child:
        (root / "child").write_text(str(os.getpid()), encoding="ascii")
        child.wait(timeout=21)


def handle_probe(handle):
    import ctypes
    from ctypes import wintypes

    query = ctypes.WinDLL("kernel32", use_last_error=True).QueryInformationJobObject
    query.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p]
    buffer = ctypes.create_string_buffer(48)
    try:
        accessible = query(handle, 1, buffer, len(buffer), None)
    except OSError as exc:
        if exc.winerror & 0xFFFFFFFF != 0xC0000008:  # STATUS_INVALID_HANDLE
            raise
        accessible = False
        ctypes.set_last_error(6)
    if accessible:
        raise RuntimeError("El descendiente conserva el handle del Job")
    if ctypes.get_last_error() not in (5, 6):
        raise ctypes.WinError(ctypes.get_last_error())
    print("handle-inaccesible")


def nested_probe(root):
    import _winapi

    from forja.mission import process, process_windows

    receipt = process.prepare_receipt(root)
    result = process_windows._supervise(
        request(root, receipt, command("stay", root / "unexpected")), _winapi.GetCurrentProcess(),
    )
    print(json.dumps([result.status, result.process_ended, result.reason]))


def request(root, receipt, argv):
    return {"argv": argv, "cwd": str(root), "timeout": 5, "receipt": receipt, "limit": 4096, "stdin": ""}


def guardian_before_create(root, receipt, parent):
    from unittest.mock import patch

    from forja.mission import process_windows

    launch = process_windows._launch

    def gated_launch(*args):
        (root / "before-create").touch()
        wait_for(root / "continue")
        return launch(*args)

    with patch.object(process_windows, "_launch", side_effect=gated_launch):
        result = process_windows._supervise(
            request(root, receipt, command("stay", root / "unexpected")), parent,
        )
    print(json.dumps([result.status, result.process_ended]))


def runner(root, receipt, db, mission_id):
    from forja.mission import process
    from forja.mission.store import MissionStore

    task = process.prepare_command(
        command("tree", root), cwd=root, write_root=root, scope=root, timeout=15,
    )
    qualification = process.qualify(root)
    with MissionStore(db, mission_id).runner() as cycle:
        attempt = cycle.claim("A", process_receipt=receipt).consume()
        process.execute(task, attempt.process_receipt, qualification, capture_limit=64)


def main(mode, *args):
    if mode == "echo":
        print(json.dumps(args, ensure_ascii=True))
    elif mode == "capture":
        data = (b"A\r\n\x1a\xff" * 64000)
        sys.stdout.buffer.write(data)
        sys.stderr.buffer.write(sys.stdin.buffer.read() + data)
    elif mode == "stay":
        stay(Path(args[0]))
    elif mode == "tree":
        tree(Path(args[0]))
    elif mode == "forward-handle":
        subprocess.run(command("handle", *args), close_fds=False, check=True)
    elif mode == "handle":
        handle_probe(int(args[0]))
    elif mode == "nested":
        nested_probe(Path(args[0]))
    elif mode == "runner":
        runner(Path(args[0]), *args[1:])
    elif mode == "guardian-before-create":
        guardian_before_create(Path(args[0]), args[1], int(args[2]))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(*sys.argv[1:])
