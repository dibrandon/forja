"""Ejecuta la misión A2 y conserva las pruebas de bloqueo y recuperación."""

import argparse
from datetime import datetime, timezone
import hashlib
from html import unescape
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


REPO = Path(__file__).resolve().parents[4]
FORJA = REPO / "bin" / "forja.py"
PYTHON = str(Path(sys.executable).resolve())
MISSION = "a2-referencia-obsoleta"
OUTPUTS = {task: f"{task}.txt" for task in "PXY"}
ORIGINAL = b"A2: evidencia original\n"
ALTERED = b"A2: evidencia modificada\n"
POINTS = (
    "Detecta el cambio",
    "Identifica la referencia obsoleta",
    "Bloquea X antes de ejecutarla",
    "Mantiene Y sin ejecutar",
    "Informa del motivo del bloqueo",
    "Resuelve el bloqueo por el procedimiento autorizado",
    "Continúa hasta completar la misión",
)


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def digest(content):
    return hashlib.sha256(content).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def record(evidence, number, passed, steps, **observed):
    evidence["points"][number - 1].update(
        verdict="PASS" if passed else "FAIL", steps=list(steps), observed=observed,
    )


def run_command(evidence, name, argv, cwd, *, env=None, expected=0):
    step = {"name": name, "argv": argv, "cwd": str(cwd), "exit": None, "stdout": "", "stderr": ""}
    evidence["commands"].append(step)
    try:
        process = subprocess.run(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                 capture_output=True, timeout=60)
    except subprocess.TimeoutExpired as exc:
        step.update(stdout=(exc.stdout or b"").decode("utf-8", errors="replace"),
                    stderr=(exc.stderr or b"").decode("utf-8", errors="replace"))
        raise ValueError(f"{name}: tiempo de espera agotado") from exc
    step.update(exit=process.returncode, stdout=process.stdout.decode("utf-8", errors="replace"),
                stderr=process.stderr.decode("utf-8", errors="replace"))
    require(expected is None or step["exit"] == expected,
            f"{name}: salida {step['exit']}, se esperaba {expected}")
    return step


def prepare_git(evidence, project):
    # Las opciones y la identidad sintética solo se aplican al proceso Git del ensayo.
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    git = ["git", "--no-optional-locks"]
    engine = run_command(evidence, "SHA de FORJA", [*git, "rev-parse", "--verify", "HEAD"], REPO, env=env)
    evidence["forja_sha"] = engine["stdout"].strip()
    run_command(evidence, "Git temporal", [*git, "init", "--template=", "."], project, env=env)
    run_command(evidence, "Commit sintético", [
        *git, "-c", "user.name=FORJA A2", "-c", "user.email=a2@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", "Base sintética de A2",
    ], project, env=env)
    base = run_command(evidence, "SHA de la misión", [*git, "rev-parse", "--verify", "HEAD"], project, env=env)
    return base["stdout"].strip()


def shell_task(base, task_id, predecessor=None):
    output = OUTPUTS[task_id]
    content = repr(ORIGINAL)
    if predecessor:
        content = f"{(task_id + ':').encode()!r} + Path({OUTPUTS[predecessor]!r}).read_bytes()"
    code = f"from pathlib import Path\nPath({output!r}).write_bytes({content})"
    return {
        "id": task_id, "block_id": "A2", "base_sha": base, "agent": "shell", "executor": "shell",
        "depends_on": [predecessor] if predecessor else [],
        "config": {"cwd": ".", "write_root": ".", "timeout": 15,
                   "argv": [PYTHON, "-I", "-B", "-c", code],
                   "outputs": [{"path": output, "kind": "resultado"}]},
    }


def same_reference(before, after):
    identity = ("id", "path", "sha256", "task_id", "attempt_id", "base_sha", "kind", "authority")
    return all(key in before and key in after and before[key] == after[key] for key in identity)


def sole_reference(handoff):
    references = handoff["references"]
    return references[0] if len(references) == 1 else {}


def assess_block(evidence, before, stale, changed, cycle, tasks, report, outputs_present):
    reference = sole_reference(stale)
    changed_sha = digest(changed)
    record(evidence, 1, changed_sha != before["sha256"] and reference.get("status") == "obsolete"
           and reference.get("issue") == "digest_distinto", ("Handoff vigente", "Handoff obsoleto"),
           sha256_registrado=before["sha256"], sha256_modificado=changed_sha,
           vigencia=reference.get("status"), motivo=reference.get("issue"))
    record(evidence, 2, reference.get("status") == "obsolete" and same_reference(before, reference) and stale["task_id"] == "X"
           and stale["missing_outputs"] == [], ("Handoff vigente", "Handoff obsoleto"),
           referencia_antes=before, referencias_despues=stale["references"])

    report_lines = unescape(report).splitlines()
    report = "\n".join(report_lines)
    started = {task: any(f" · task_running · tarea {task} · " in line for line in report_lines) for task in "PXY"}
    report_steps = ("Ciclo con referencia alterada", "Estado bloqueado", "Informe bloqueado")
    x, y = tasks["X"], tasks["Y"]
    record(evidence, 3, cycle["exit"] == 2 and x["state"] == "blocked" and x["block_reason"] == "evidence"
           and started["P"] and not started["X"] and not outputs_present["X"], report_steps,
           codigo_ciclo=cycle["exit"], tarea=x, inicio_registrado=started["X"], salida_existe=outputs_present["X"])
    dependency = {"prerequisite_id": "X", "state": "blocked", "block_reason": "evidence"}
    record(evidence, 4, y["state"] == "pending" and y["waiting"] == "dependencies"
           and dependency in y["unmet_dependencies"] and started["P"] and not started["Y"]
           and not outputs_present["Y"], report_steps,
           tarea=y, inicio_registrado=started["Y"], salida_existe=outputs_present["Y"])
    reason = "- Causa del bloqueo · evidence"
    x_section = report.partition("\n### X · blocked\n")[2].partition("\n### ")[0]
    report_reference = next((line for line in report_lines if f"Evidencia #{before['id']} · {OUTPUTS['P']} · " in line
                             and "obsoleta (digest_distinto)" in line), "")
    reported_reason = reason if reason in x_section.splitlines() else None
    record(evidence, 5, x["block_reason"] == "evidence" and reported_reason is not None and bool(report_reference),
           ("Estado bloqueado", "Informe bloqueado"), causa_status=x["block_reason"],
           causa_informe=reported_reason, evidencia_informe=report_reference)


def run_scenario(root, evidence):
    evidence["run_dir"] = root.name
    project = root / "git"
    project.mkdir()
    base = prepare_git(evidence, project)
    evidence["mission_base_sha"] = base
    (project / "MISION.md").write_text("# Misión activa\n\nEnsayo local A2. Publicación sin autorizar.\n",
                                      encoding="utf-8")
    manifest = root / "manifest.json"
    manifest.write_text(json_text({"project_root": str(project), "scope_root": ".", "handoff_path": "MISION.md",
                                   "base_sha": base, "max_parallel": 1}), encoding="utf-8")

    def cli(name, *args, expected=0):
        command, *options = args
        return run_command(evidence, name, [PYTHON, "-I", "-B", "-X", "utf8", str(FORJA), "mission", "--db",
                           str(root / "mission.sqlite3"), command, MISSION, *options], root, expected=expected)

    def add(name, tasks):
        path = root / f"{tasks[0]['id']}.json"
        path.write_text(json_text(tasks), encoding="utf-8")
        cli(name, "add", "--file", str(path))

    def status(name):
        return {task["id"]: task for task in json.loads(cli(name, "status", "--json")["stdout"])["tasks"]}

    def handoff(name):
        return json.loads(cli(name, "handoff", "X")["stdout"])

    cli("Inicialización", "init", "--manifest", str(manifest))
    add("Alta de P", [shell_task(base, "P")])
    cli("Ciclo de P", "run")
    add("Alta de X e Y", [shell_task(base, "X", "P"), shell_task(base, "Y", "X")])
    current = handoff("Handoff vigente")
    before, = current["references"]
    path = project / OUTPUTS["P"]
    original = path.read_bytes()
    require(current["schema"] == "forja.mission-handoff/1" and current["task_id"] == "X"
            and current["missing_outputs"] == [] and before["status"] == "current" and before["issue"] is None
            and before["task_id"] == "P" and before["path"] == OUTPUTS["P"] and before["base_sha"] == base
            and before["authority"] == "forja:runner:shell" and before["sha256"] == digest(original)
            and original == ORIGINAL, "El handoff inicial no acredita una referencia vigente producida por P")

    path.write_bytes(ALTERED)
    changed = path.read_bytes()
    # El ciclo debe bloquear por sí mismo antes de consultar el handoff obsoleto.
    cycle = cli("Ciclo con referencia alterada", "run", expected=None)
    tasks = status("Estado bloqueado")
    stale = handoff("Handoff obsoleto")
    report = cli("Informe bloqueado", "report")["stdout"]
    outputs_present = {task: (project / OUTPUTS[task]).exists() for task in "XY"}
    assess_block(evidence, before, stale, changed, cycle, tasks, report, outputs_present)

    refused = cli("Resolve con referencia alterada", "resolve", "X", "--reason",
                  "Control A2 con la referencia todavía alterada", expected=None)
    refused_x = status("Estado tras el rechazo de resolve")["X"]
    path.write_bytes(original)
    restored_sha = digest(path.read_bytes())
    resolved = cli("Resolve tras restaurar", "resolve", "X", "--reason",
                   "A2 restauró los bytes originales de P.txt", expected=None)
    restored = sole_reference(handoff("Handoff restaurado"))
    resolved_x = status("Estado tras restaurar y resolver")["X"]
    record(evidence, 6, refused["exit"] == 2 and f"{OUTPUTS['P']} (digest_distinto)" in refused["stderr"]
           and refused_x["state"] == "blocked" and refused_x["block_reason"] == "evidence"
           and resolved["exit"] == 0 and restored_sha == before["sha256"] and same_reference(before, restored)
           and restored["status"] == "current" and restored["issue"] is None
           and resolved_x["state"] == "pending" and resolved_x["block_reason"] is None,
           ("Resolve con referencia alterada", "Estado tras el rechazo de resolve", "Resolve tras restaurar",
            "Handoff restaurado", "Estado tras restaurar y resolver"),
           sha256_restaurado=restored_sha, referencia_restaurada=restored, tarea=resolved_x)

    final = cli("Ciclo de continuación", "run", expected=None)
    states = {task: row["state"] for task, row in status("Estado final").items()}
    final_report = unescape(cli("Informe final", "report")["stdout"])
    starts = {task: final_report.count(f" · task_running · tarea {task} · ") for task in "PXY"}
    expected_outputs = {"P": ORIGINAL, "X": b"X:" + ORIGINAL, "Y": b"Y:X:" + ORIGINAL}
    actual = {}
    for task, output in OUTPUTS.items():
        artifact = project / output
        actual[task] = artifact.read_bytes() if artifact.is_file() else None
    record(evidence, 7, evidence["points"][5]["verdict"] == "PASS" and final["exit"] == 0
           and states == dict.fromkeys("PXY", "completed") and starts == dict.fromkeys("PXY", 1)
           and actual == expected_outputs, ("Ciclo de continuación", "Estado final", "Informe final"),
           estados=states, inicios=starts, sha256_salidas={task: digest(data) if data is not None else None
                                                         for task, data in actual.items()})


def markdown(evidence):
    lines = ["# A2 · Referencia obsoleta", "", f"- Veredicto global · **{evidence['verdict']}**",
             f"- UTC · {evidence['timestamp']}", f"- SHA de FORJA · {evidence.get('forja_sha', 'desconocido')}",
             f"- SHA del Git temporal · {evidence.get('mission_base_sha', 'desconocido')}",
             f"- Directorio temporal de ejecución · {evidence.get('run_dir', 'desconocido')}"]
    if evidence.get("error"):
        lines += ["", f"Error de ejecución · {evidence['error']}"]
    command_ids = {step["name"]: i for i, step in enumerate(evidence["commands"], 1)}
    for point in evidence["points"]:
        lines += ["", f"## {point['id']}. {point['title']} · {point['verdict']}", "", "```json",
                  json_text(point["observed"]).rstrip(), "```"]
        if point["steps"]:
            lines += ["", "Salidas CLI · " + ", ".join(f"[{name}](#salida-{command_ids[name]})"
                                                       for name in point["steps"])]
    lines += ["", "## Transcripción de comandos"]
    for step in evidence["commands"]:
        lines += ["", f"### Salida {command_ids[step['name']]}", "", f"{step['name']} · código {step['exit']}",
                  "", "````text", "argv " + json.dumps(step["argv"], ensure_ascii=False),
                  "stdout", step["stdout"].rstrip() or "(vacío)",
                  "stderr", step["stderr"].rstrip() or "(vacío)", "````"]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="directorio local para los informes de evidencia")
    out = parser.parse_args(argv).out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    evidence = {"schema": "forja.a2/1", "timestamp": datetime.now(timezone.utc).isoformat(),
                "mission_id": MISSION, "commands": [], "points": [
                    {"id": i, "title": title, "verdict": "FAIL", "steps": [],
                     "observed": {"motivo": "Comprobación no alcanzada"}} for i, title in enumerate(POINTS, 1)
                ]}
    try:
        # Los informes pueden quedar en el expediente Git. La base, las capturas
        # privadas y el Git sintético de la prueba usan un temporal independiente.
        with tempfile.TemporaryDirectory(prefix="forja-a2-") as directory:
            run_scenario(Path(directory).resolve(), evidence)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        evidence["error"] = f"{type(exc).__name__}: {exc}"
    count = sum(point["verdict"] == "PASS" for point in evidence["points"])
    passed = count == len(POINTS) and "error" not in evidence
    evidence["verdict"] = "PASS" if passed else "FAIL"
    (out / "A2-EVIDENCIA.json").write_text(json_text(evidence), encoding="utf-8")
    (out / "A2-EVIDENCIA.md").write_text(markdown(evidence), encoding="utf-8")
    print(f"A2 · {evidence['verdict']} · {count}/{len(POINTS)} · {out}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
