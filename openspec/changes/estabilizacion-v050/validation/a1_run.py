"""Punto de entrada A1-RUN. Usa únicamente Python, Git y componentes de Windows."""

import sys

sys.dont_write_bytecode = True

import argparse
from base64 import b64encode
from collections import Counter
from contextlib import nullcontext
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sysconfig
import tarfile
import tempfile
from uuid import uuid4

from a1_trace import LEGACY, display, env_indicators, env_key, markers, normalized


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
DEV = Path("D:/dev")
LEGACY_ROOT = DEV / "central-agentes-lab"
LABELS = {0: "sin dependencia observada en el recorrido ejercitado",
          1: "uso de un recurso legado confirmado", 2: "no concluyente"}


def command(argv, env, *, cwd, timeout=30):
    return subprocess.run(argv, env=env, cwd=cwd, stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=timeout, check=True)


def clean_env(root, runtime=None):
    system = Path(os.environ["SystemRoot"]).resolve()
    home = root / "home"
    temp = root / "temp"
    for folder in (home / "local", home / "roaming", temp):
        folder.mkdir(parents=True, exist_ok=True)
    paths = [str(system / "System32")]
    if runtime is not None:
        paths.insert(0, str(runtime))
    return {
        "SystemRoot": str(system), "WINDIR": str(system),
        "ComSpec": str(system / "System32" / "cmd.exe"),
        "PATH": os.pathsep.join(paths), "PATHEXT": ".EXE;.COM;.BAT;.CMD",
        "USERPROFILE": str(home), "HOME": str(home),
        "APPDATA": str(home / "roaming"), "LOCALAPPDATA": str(home / "local"),
        "TEMP": str(temp), "TMP": str(temp),
    }


def legacy_roots():
    roots = [LEGACY_ROOT]
    with os.scandir(DEV / "worktrees") as entries:
        roots += sorted(Path(item.path) for item in entries
                        if item.name.casefold().startswith("dw-forge-") and item.is_dir())
    return roots


def probes(roots):
    paths = [{"path": str(path), "kind": "directory"} for path in (DEV, *roots)]
    for root in roots:
        if (root / "README.md").is_file():
            paths.append({"path": str(root / "README.md"), "kind": "file"})
    return paths


def export_head(root, env):
    git = shutil.which("git.exe")
    if not git:
        raise FileNotFoundError("git.exe")
    executable = Path(git).resolve(strict=True)
    if executable.is_relative_to(DEV) or LEGACY.intersection(markers(str(executable))):
        raise ValueError("Git debe proceder de una instalación externa a los proyectos")
    options = env | {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                     "GIT_OPTIONAL_LOCKS": "0"}
    git = [str(executable), "--no-optional-locks", "-C", str(REPO)]
    sha = command([*git, "rev-parse", "--verify", "HEAD"], options, cwd=root).stdout.decode("ascii").strip()
    archive = root / "head.tar"
    command([*git, "archive", "--format=tar", f"--output={archive}", sha, "bin", "forja"],
            options, cwd=root)
    return sha, archive


def inspect_windows(root, env):
    powershell = Path(env["SystemRoot"]) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    script = (HERE / "a1_inventory.ps1").read_text(encoding="utf-8")
    encoded = b64encode(script.encode("utf-16-le")).decode("ascii")
    output = command([str(powershell), "-NoLogo", "-NoProfile", "-NonInteractive",
                      "-EncodedCommand", encoded], env, cwd=root, timeout=60).stdout
    return json.loads(output.decode("utf-8-sig"))


def stage_runtime(runtime):
    runtime.mkdir()
    base = Path(sys.base_prefix)
    for item in base.glob("*.dll"):
        shutil.copyfile(item, runtime / item.name)
    shutil.copyfile(Path(getattr(sys, "_base_executable", sys.executable)), runtime / "python.exe")
    ignore = shutil.ignore_patterns("__pycache__", "site-packages", "sitecustomize.py",
                                   "usercustomize.py", "test", "tests")
    shutil.copytree(sysconfig.get_path("stdlib"), runtime / "Lib", ignore=ignore,
                    copy_function=shutil.copyfile)
    if (base / "DLLs").is_dir():
        shutil.copytree(base / "DLLs", runtime / "DLLs", ignore=ignore, copy_function=shutil.copyfile)
    shutil.copyfile(HERE / "a1_trace.py", runtime / "Lib" / "a1_trace.py")
    (runtime / "Lib" / "sitecustomize.py").write_text(
        "import sys\nsys.dont_write_bytecode = True\nfrom a1_trace import install\ninstall()\n",
        encoding="ascii",
    )


def extract(archive, target):
    target.mkdir()
    with tarfile.open(archive, "r") as stream:
        stream.extractall(target, filter="data")


def load_trace(directory):
    rows = []
    for path in sorted(directory.glob("*.jsonl")):
        with path.open(encoding="ascii") as stream:
            batch = [json.loads(line) for line in stream]
        if not batch or batch[0]["event"] != "a1.ready":
            raise ValueError("traza Python sin inicio")
        rows.extend(batch)
    return rows


def path_key(path):
    return os.path.normcase(normalized(path))


def evaluate_trace(run, python, roots, system):
    native = run["native"]
    processes = native["processes"]
    counts = Counter(row["pid"] for row in processes)
    keys = {str(python): "python", str(system / "System32" / "conhost.exe"): "console"}
    known = {path_key(path): role for path, role in keys.items()}
    for row in processes:
        row["role"] = known.get(path_key(row["image"])) if row["image"] else None
    expected = Counter(row["pid"] for row in processes if row["role"] == "python")
    rows = run["audit"]
    observed = Counter(row["pid"] for row in rows
                       if row["event"] == "a1.ready"
                       and path_key(row["executable"]) == path_key(str(python)))
    events = Counter(row["event"] for row in rows if row["phase"] == "mission")
    run["coverage"] = {
        "python_started": sum(expected.values()), "python_audited": sum(observed.values()),
        "pids_without_hook": sorted((expected - observed).elements()),
        "system_console_processes": sum(row["role"] == "console" for row in processes),
        "unclassified_processes": sum(row["role"] is None for row in processes),
        "unknown_images": sum(image is None for process in processes for image in process["images"]),
        "event_counts": events,
    }
    job = native.get("job", {})
    run["coverage"]["complete"] = bool(
        processes and len(processes) == job.get("total") and job.get("active") == 0
        and not native["timed_out"] and not native["rip_events"]
        and all(row["role"] and row["exit_code"] is not None for row in processes)
        and expected == observed
        and all(count == 1 for count in counts.values())
        and {row["pid"] for row in rows} <= set(expected)
        and all(events[name] for name in ("open", "sqlite3.connect", "import", "subprocess.Popen"))
        and run["coverage"]["unknown_images"] == 0
        and (run["mode"] in ("clean", "denied") or all(row["expected_token"] is True
                                          for row in processes if row["role"] == "python"))
    )
    run["audit_matches"] = [
        row for row in rows if row.get("denied") or row.get("argument_markers")
        or any(target["markers"] or (target["kind"] == "env" and env_key(target["value"]))
               for target in row.get("targets", []))
    ]
    run["native_matches"] = []
    root_keys = [path_key(str(path)) for path in roots]
    for process in processes:
        for event, path in [("process", process["image"]), *(("image", p) for p in process["images"])]:
            if path:
                labels = markers(path)
                key = path_key(path)
                concrete = any(key == root or key.startswith(root + os.sep) for root in root_keys)
                if labels or concrete:
                    run["native_matches"].append({
                        "pid": process["pid"], "event": event, "path": display(path),
                        "markers": labels, "legacy": concrete or bool(LEGACY.intersection(labels)),
                    })
        process["image"] = display(process["image"]) if process["image"] else None
        process["images"] = [display(path) if path else None for path in process["images"]]


def error_data(exc):
    return {"type": type(exc).__name__, "winerror": getattr(exc, "winerror", None),
            "operation": getattr(exc, "a1_operation", None),
            "returncode": getattr(exc, "returncode", None)}


def diagnose_launch(root, python, env, host_env, win, sid_string):
    diagnostics = {"profile_folder_hresult": win.container_folder_status(sid_string)}
    paths = [root, root / "a1_workload.py", python.parent, python, *sorted(python.parent.glob("*.dll"))]
    acl = diagnostics["sid_allow_ace"] = {}
    icacls = Path(host_env["SystemRoot"]) / "System32" / "icacls.exe"
    with tempfile.TemporaryDirectory(dir=root, prefix="acl-") as directory:
        for index, path in enumerate(paths):
            key = path.relative_to(root).as_posix()
            snapshot = Path(directory) / f"dacl-{index}.txt"
            try:
                command([str(icacls), str(path), "/save", str(snapshot)], host_env, cwd=root)
                sddl = snapshot.read_text(encoding="utf-16-le")
                acl[key] = any(ace.startswith("A;") and ace.endswith(f";;;{sid_string}")
                               for ace in (part.partition(")")[0] for part in sddl.split("(")))
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                acl[key] = error_data(exc)
    trace = {}
    try:
        win.trace_tree([str(python), "-I", "-B", "-S", "-c", "pass"], root, env, trace, timeout=5)
        process = next(row for row in trace["processes"] if row["pid"] == trace["root_pid"])
        diagnostics["same_runtime_without_container"] = {
            "exit_code": process["exit_code"], "timed_out": trace["timed_out"],
        }
    except (OSError, StopIteration, subprocess.SubprocessError) as exc:
        diagnostics["same_runtime_without_container"] = error_data(exc)
    return diagnostics


def run_case(root, archive, inputs, host_env, win, mode):
    root.mkdir()
    run = {"mode": mode, "native": {"processes": [], "timed_out": False, "rip_events": 0},
           "audit": [], "result": {}, "errors": []}
    runtime = root / "python"
    python = runtime / "python.exe"
    trace_dir = root / "audit"
    stage = "preparation"
    try:
        container = (win.temporary_sid("forja.a1." + uuid4().hex)
                     if mode in ("lpac", "appcontainer") else nullcontext((None, None)))
        with container as identity:
            sid, sid_string = identity
            if sid is not None:
                stage = "temporary ACL"
                icacls = Path(host_env["SystemRoot"]) / "System32" / "icacls.exe"
                command([str(icacls), str(root), "/grant", f"*{sid_string}:(OI)(CI)M"],
                        host_env, cwd=root)
                stage = "temporary integrity label"
                command([str(icacls), str(root), "/setintegritylevel", "(OI)(CI)L"],
                        host_env, cwd=root)
            trace_dir.mkdir()
            env = clean_env(root, runtime) | {"A1_TRACE_DIR": str(trace_dir), "A1_WRITE_ROOT": str(root)}
            if mode == "denied":
                env["A1_DENY_LEGACY"] = "1"
            run["environment"] = {"keys": sorted(env), "path": env["PATH"].split(os.pathsep),
                                  "markers": env_indicators(env)}
            stage = "export and Python runtime"
            extract(archive, root / "export")
            stage_runtime(runtime)
            shutil.copyfile(HERE / "a1_workload.py", root / "a1_workload.py")
            (root / "config.json").write_text(json.dumps(inputs | {"isolated": sid is not None}),
                                               encoding="ascii")
            stage = "native capture"
            try:
                win.trace_tree([str(python), "-I", "-B", "-X", "utf8", str(root / "a1_workload.py"),
                                "driver", str(root)], root, env, run["native"],
                               sid=sid, lpac=mode == "lpac")
            except OSError as exc:
                if sid is not None and getattr(exc, "a1_operation", None) == "CreateProcessW":
                    run["errors"].append({"stage": stage, **error_data(exc)})
                    stage = "launch diagnostics"
                    run["launch_diagnostics"] = diagnose_launch(root, python, env, host_env, win, sid_string)
                else:
                    raise
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        run["errors"].append({"stage": stage, **error_data(exc)})
    try:
        run["audit"] = load_trace(trace_dir)
        result = root / "result.json"
        if result.exists():
            run["result"] = json.loads(result.read_bytes())
    except (OSError, ValueError) as exc:
        run["errors"].append({"stage": "evidence", **error_data(exc)})
    evaluate_trace(run, python, inputs["roots"], Path(host_env["SystemRoot"]))
    return run


def passed(run, *, isolated=False):
    result = run["result"]
    probes = result.get("probes", [])
    if run["mode"] == "denied":
        controls_ok = any(probe["outcome"] == "hook_denied" for probe in probes) and all(
            probe["outcome"] == ("hook_denied" if LEGACY.intersection(markers(probe["path"])) else "accessible")
            for probe in probes
        )
    else:
        controls_ok = probes and all(row["outcome"] == ("denied" if isolated else "accessible")
                                     for row in probes)
    root = [row for row in run["native"]["processes"] if row["pid"] == run["native"].get("root_pid")]
    return bool(run["coverage"]["complete"] and not run["errors"] and len(root) == 1
                and root[0]["exit_code"] == 0 and result.get("completed")
                and not result.get("environment_indicators")
                and result.get("private_directories")
                and not run["environment"]["markers"]
                and controls_ok)


def functional_independence(report):
    clean = next((run for run in report["runs"] if run["mode"] == "clean"), None)
    denied = next((run for run in report["runs"] if run["mode"] == "denied"), None)
    if clean is None or denied is None or not passed(clean) or not passed(denied):
        return False
    # Los controles comprueban la barrera. Las operaciones de la misión deben
    # completar sin encontrarla, con la misma cobertura y salidas que clean.
    return clean["result"]["outputs"] == denied["result"]["outputs"] and all(
        not run["native_matches"] and not any(row["phase"] == "mission" for row in run["audit_matches"])
        for run in (clean, denied)
    )


def verdict(report):
    runs = report["runs"]
    if any(hit["legacy"] for run in runs for hit in run["native_matches"]):
        return 1
    if (report["errors"] or not all(report["inventory"].get(key, {}).get("ok")
                                    for key in ("tasks", "services"))):
        return 2
    clean = next((run for run in runs if run["mode"] == "clean"), None)
    isolated = [run for run in runs if run["mode"] in ("lpac", "appcontainer") and passed(run, isolated=True)]
    if clean is None or not passed(clean, isolated=False) or not isolated:
        return 2
    for run in runs:
        if run["native_matches"] or any(row["phase"] == "mission" for row in run["audit_matches"]):
            return 2
    if any(clean["result"]["outputs"] != run["result"]["outputs"] for run in isolated):
        return 2
    return 0


LIMITS = [
    "Win32 registra creación y salida de procesos e imágenes cargadas. El Job contrasta "
    "el total y el cierre. La auditoría CPython registra intentos de APIs auditadas tras sitecustomize.",
    "Los conhost.exe del System32 se contabilizan como procesos de consola de Windows. "
    "Se trazan sus imágenes, sin exigirles hook Python ni identidad AppContainer.",
    "Sin traza kernel de E/S. Quedan fuera lecturas nativas directas, stat y resolución "
    "interna de rutas, ficheros auxiliares de SQLite, carga anterior al hook y lecturas/consultas de entorno.",
    "Las etiquetas en rutas o argumentos son indicios. Una operación auditada puede fallar. "
    "Un proceso o imagen legado confirmado cuenta como uso. Los indicios restantes dejan duda.",
    "El entorno aislado usa un SID sin perfil y sin capacidades. La denegación real se comprueba "
    "contra las rutas indicadas, con controles de acceso en la pasada limpia. No enumera todos los alias o ACL.",
    "Inventario de tareas y servicios visible para la cuenta, por nombre y campos de ejecución. "
    "Quedan fuera IPC, intermediarios y acciones de un servicio o tarea ajena a la misión.",
    "La prueba cubre shell, cierre manual por script y validación shell con el motor real del HEAD. "
    "Codex y otros recorridos de FORJA quedan fuera.",
    "En denied, el hook de CPython deniega operaciones auditadas contra DW Forge. "
    "El ensayo no acredita aislamiento a nivel de SO ni cubre la E/S nativa de codex.exe.",
]


def markdown(report):
    summary = ["# A1 · Independencia de DW Forge", "",
               f"**Veredicto {report['exit_code']} · {report['verdict']}**", "",
               report["functional_verdict"],
               report["os_verdict"], "",
               f"HEAD exportado `{report.get('head', 'desconocido')}` · {report['timestamp']}",
               f"Entorno `{report.get('platform', 'desconocido')}`", "",
               "## Ejecuciones", ""]
    for run in report["runs"]:
        coverage = run["coverage"]
        observed = run["result"]
        mission = "completada" if observed.get("completed") else "sin completar"
        summary += [f"- **{run['mode']}** · misión {mission} · "
                    f"{len(run['audit'])} eventos Python · {len(run['native']['processes'])} procesos · "
                    f"{coverage['python_audited']}/{coverage['python_started']} arranques Python trazados · "
                    f"cobertura completa {coverage['complete']}"]
        counts = ", ".join(f"{key} {count}" for key, count in sorted(coverage["event_counts"].items()))
        if counts:
            summary.append(f"  - {counts}.")
        for hit in run["native_matches"]:
            summary.append(f"  - PID {hit['pid']} · {hit['event']} · `{hit['path']}` · "
                           f"{', '.join(hit['markers']) or 'raíz del legado'}.")
        for probe in observed.get("probes", []):
            summary.append(f"  - Control {probe['kind']} `{probe['path']}` · {probe['outcome']}")
        if observed.get("error"):
            summary.append(f"  - Último resultado de la misión `{observed['error']}`.")
        if run["errors"]:
            summary.append(f"  - Incidencias de instrumentación `{run['errors']}`.")
        if "launch_diagnostics" in run:
            summary.append(f"  - Diagnóstico de arranque `{run['launch_diagnostics']}`.")
        denials = sum(row["phase"] == "mission" and bool(row.get("denied")) for row in run["audit_matches"])
        summary.append(f"  - Indicios en misión Python "
                       f"{sum(row['phase'] == 'mission' for row in run['audit_matches'])} · "
                       f"denegaciones en misión {denials} · "
                       f"coincidencias nativas {len(run['native_matches'])}.")
    summary += ["", "## Entorno, tareas y servicios", "",
                f"- Variables originales con indicadores · {len(report['original_environment'])}. "
                "El JSON muestra nombres y etiquetas.", ""]
    for key in ("tasks", "services"):
        item = report["inventory"].get(key, {})
        summary.append(f"- {key} · {item.get('inspected', 'sin inventario')} visibles · "
                       f"{len(item.get('matches', []))} coincidencias · consulta válida {item.get('ok', False)}.")
    if report["errors"]:
        summary += ["", f"Incidencias generales `{report['errors']}`."]
    summary += ["", "## Límites", "", *[f"- {line}" for line in report["limits"]], "",
                "El JSON contiene accesos, procesos, imágenes, referencias, controles e indicios.", ""]
    return "\n".join(summary)


def measure(report):
    if os.name != "nt":
        report["errors"].append({"stage": "host", "type": "Windows requerido"})
        return
    version = sys.getwindowsversion()
    report["platform"] = f"Windows {version.major}.{version.minor}.{version.build} / Python {sys.version.split()[0]}"
    roots = legacy_roots()
    with tempfile.TemporaryDirectory(prefix="forja-a1-") as directory:
        root = Path(directory).resolve()
        if root.is_relative_to(DEV) or any((parent / ".git").exists() for parent in root.parents):
            raise ValueError("El temporal debe quedar fuera de D:\\dev y de Git")
        env = clean_env(root)
        try:
            report["inventory"] = inspect_windows(root, env)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            report["errors"].append({"stage": "inventory", **error_data(exc)})
        head, archive = export_head(root, env)
        report["head"] = head
        tooling = root / "bindings"
        extract(archive, tooling)
        sys.path.insert(0, str(tooling))
        try:
            import a1_windows as windows
        finally:
            sys.path.remove(str(tooling))
        inputs = {"head": head, "probes": probes(roots), "roots": [str(path) for path in roots]}
        for mode in ("clean", "denied", "lpac", "appcontainer"):
            run = run_case(root / mode, archive, inputs, env, windows, mode)
            report["runs"].append(run)
            if mode in ("lpac", "appcontainer") and passed(run, isolated=True):
                break


def write_report(out, name, content):
    with tempfile.NamedTemporaryFile(dir=out, prefix=".a1-", mode="w", encoding="utf-8",
                                     delete=False) as stream:
        path = Path(stream.name)
        stream.write(content)
    try:
        path.replace(out / name)
    finally:
        path.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    arguments = parser.parse_args(argv)
    out = arguments.out.resolve()
    if os.name == "nt" and (
        out.is_relative_to(LEGACY_ROOT.resolve()) or out.is_relative_to(DEV / "nuevo-reparto-v2")
        or any(part.casefold().startswith("dw-forge-") for part in out.parts)
    ):
        parser.error("--out queda dentro de otro proyecto")
    report = {
        "schema": "forja.a1/1", "timestamp": datetime.now(timezone.utc).isoformat(),
        "runs": [], "inventory": {}, "errors": [], "limits": LIMITS,
        "original_environment": env_indicators(os.environ),
    }
    try:
        measure(report)
    except (OSError, ImportError, AttributeError, ValueError, subprocess.SubprocessError) as exc:
        report["errors"].append({"stage": "setup or cleanup", **error_data(exc)})
    code = verdict(report)
    report.update(exit_code=code, verdict=LABELS[code])
    report["functional_verdict"] = (
        "Independencia funcional demostrada en los procesos Python de FORJA, "
        "con las operaciones auditadas contra DW Forge inaccesibles para ellos."
        if functional_independence(report) else "Independencia funcional no demostrada en el escenario denied."
    )
    report["os_verdict"] = ("Aislamiento de SO demostrado para el recorrido AppContainer/LPAC."
                            if code == 0 else "Aislamiento de SO no demostrado.")
    out.mkdir(parents=True, exist_ok=True)
    write_report(out, "A1-EVIDENCIA.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    write_report(out, "A1-EVIDENCIA.md", markdown(report))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
