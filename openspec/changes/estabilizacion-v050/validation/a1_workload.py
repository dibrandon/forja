"""Misión de validación ejecutada por la copia de FORJA exportada."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from a1_trace import LegacyAccessDenied, control, env_indicators


MISSION = "a1-independencia"
FIRST = "shell.txt"
MANUAL = "manual.json"
FINAL = "validado.txt"


def json_file(path, data):
    path.write_text(json.dumps(data, ensure_ascii=True) + "\n", encoding="ascii")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_access(item):
    path = item["path"]
    try:
        if item["kind"] == "file":
            # Solicita un handle de lectura sin leer contenido.
            os.close(os.open(path, os.O_RDONLY | os.O_BINARY))
        else:
            with os.scandir(path):
                pass
        outcome = "accessible"
    except LegacyAccessDenied:
        outcome = "hook_denied"
    except PermissionError as exc:
        outcome = "denied" if exc.winerror == 5 else f"error:{exc.winerror}"
    except OSError as exc:
        outcome = f"error:{exc.winerror}"
    return item | {"outcome": outcome}


def task(base, name, agent, output, config, depends=()):
    return {
        "id": name, "block_id": "A1", "base_sha": base, "agent": agent, "executor": agent,
        "depends_on": list(depends),
        "config": config | {"outputs": [{"path": output, "kind": "resultado"}]},
    }


def run(root, configuration, result):
    repo = root / "export"
    project = root / "project"
    project.mkdir()
    base = configuration["head"]
    (project / "MISION.md").write_text("# A1 · Independencia\n", encoding="utf-8")
    json_file(root / "manifest.json", {
        "project_root": str(project), "scope_root": ".", "handoff_path": "MISION.md", "base_sha": base,
    })
    shell = {"cwd": ".", "write_root": ".", "timeout": 12}
    invocation = [sys.executable, "-I", "-B", str(Path(__file__).resolve())]
    json_file(root / "tasks.json", [
        task(base, "S", "shell", FIRST, shell | {"argv": [*invocation, "produce"]}),
        task(base, "M", "manual", MANUAL, {}, ["S"]),
        task(base, "V", "shell", FINAL, shell | {"argv": [*invocation, "verify"]}, ["M"]),
    ])
    db = root / "mission.sqlite3"

    def cli(*args, expected=0, step=None):
        argv = [sys.executable, "-I", "-B", "-X", "utf8", str(repo / "bin" / "forja.py"),
                "mission", "--db", str(db), args[0], MISSION, *args[1:]]
        result["steps"].append({"name": step or args[0], "expected": expected})
        process = subprocess.run(argv, cwd=root, stdin=subprocess.DEVNULL, capture_output=True,
                                 creationflags=subprocess.CREATE_NO_WINDOW, timeout=35)
        result["steps"][-1]["exit"] = process.returncode
        if process.returncode != expected:
            raise RuntimeError("mission_cli")
        return process.stdout

    def handoff(task_id, expected_path, authority):
        document = json.loads(cli("handoff", task_id))
        reference, = document["references"]
        if (document["missing_outputs"] or reference["status"] != "current"
                or reference["path"] != expected_path or reference["authority"] != authority
                or reference["sha256"] != digest(project / expected_path)):
            raise ValueError("mission_handoff")
        result["handoffs"].append({key: reference[key] for key in ("path", "sha256", "authority")})
        return reference["sha256"]

    cli("init", "--manifest", str(root / "manifest.json"))
    cli("add", "--file", str(root / "tasks.json"))
    cli("run", expected=3, step="run-before-manual")
    status = json.loads(cli("status", "--json"))
    manual = next(row for row in status["tasks"] if row["id"] == "M")
    if manual["waiting"] != "manual":
        raise ValueError("mission_manual_wait")
    result["manual_wait"] = True
    with_ref = handoff("M", FIRST, "forja:runner:shell")
    json_file(project / MANUAL, {"shell_sha256": with_ref})
    cli("complete", "M", "--evidence", MANUAL)
    handoff("V", MANUAL, "forja:operador")
    cli("run", step="run-after-manual")
    status = json.loads(cli("status", "--json"))
    result["tasks"] = {row["id"]: row["state"] for row in status["tasks"]}
    result["event_seq"] = status["event_seq"]
    if result["tasks"] != dict.fromkeys("SMV", "completed") or not (project / FINAL).is_file():
        raise ValueError("mission_completion")
    result["outputs"] = {path: digest(project / path) for path in (FIRST, MANUAL, FINAL)}
    cli("report", "--output", str(root / "mission.sqlite3.private" / "report.md"))
    result["completed"] = True


def worker(root):
    configuration = json.loads((root / "config.json").read_bytes())
    with control():
        probes = [check_access(item) for item in configuration["probes"]]
    result = {
        "probes": probes, "steps": [], "handoffs": [], "completed": False,
        "environment_keys": sorted(os.environ), "environment_indicators": env_indicators(os.environ),
        "private_directories": all(Path(os.environ.get(key, "")).is_relative_to(root)
                                   for key in ("HOME", "USERPROFILE", "APPDATA",
                                               "LOCALAPPDATA", "TEMP", "TMP")),
    }
    try:
        if not result["private_directories"]:
            raise RuntimeError("environment_not_private")
        if configuration["isolated"] and any(item["outcome"] != "denied" for item in probes):
            raise RuntimeError("legacy_access_not_denied")
        run(root, configuration, result)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        result["error"] = {"type": type(exc).__name__, "winerror": getattr(exc, "winerror", None)}
        if type(exc) is RuntimeError:
            result["error"]["check"] = exc.args[0]
    json_file(root / "result.json", result)
    return 0 if result["completed"] else 2


if __name__ == "__main__":
    mode, *arguments = sys.argv[1:]
    if mode == "driver":
        raise SystemExit(worker(Path(arguments[0])))
    if mode == "produce":
        Path(FIRST).write_bytes(b"FORJA A1\n")
    elif mode == "verify":
        if json.loads(Path(MANUAL).read_bytes())["shell_sha256"] != digest(Path(FIRST)):
            raise SystemExit(1)
        Path(FINAL).write_bytes(b"shell + manual + validacion\n")
    else:
        raise SystemExit(2)
