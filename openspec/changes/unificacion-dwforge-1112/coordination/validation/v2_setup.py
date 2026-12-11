"""Prepara la prueba aislada V.2. El operador abre cada ciclo de FORJA."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tests.fixtures import mission_validation as case


MISSION = "validacion-v2"
FORJA = [case.EXECUTABLE, "-B", "-X", "utf8", str(ROOT / "bin" / "forja.py")]


def new_out(target):
    lexical = Path(target).absolute()
    out = lexical.resolve()
    if lexical != out:
        raise ValueError("--out requiere una ruta sin enlaces ni segmentos '..'")
    if not out.parent.is_dir():
        raise ValueError("El padre de --out debe existir")
    for parent in out.parents:
        if os.path.lexists(parent / ".git") or (
            (parent / "HEAD").is_file() and (parent / "objects").is_dir() and (parent / "refs").is_dir()
        ):
            raise ValueError("--out debe quedar fuera de cualquier repositorio existente")
    out.mkdir(mode=0o700)
    return out


def native_codex(argument):
    path = Path(argument)
    if not path.is_absolute():
        raise ValueError("--codex debe ser una ruta absoluta")
    path = path.resolve(strict=True)
    if not path.is_file() or (os.name == "nt" and path.suffix.lower() != ".exe"):
        raise ValueError("--codex debe apuntar al ejecutable nativo")
    return str(path)


def mission_args(out):
    return [*FORJA, "mission", "--db", str(out / "mission.sqlite3")]


def mission_call(out, mission, command, *args):
    return subprocess.run([*mission_args(out), command, mission, *args], check=True)


def register(out, mission, manifest, tasks):
    mission_call(out, mission, "init", "--manifest", case.json_file(out / "mission.json", manifest))
    mission_call(out, mission, "add", "--file", case.json_file(out / "tasks.json", tasks))


def powershell(args):
    return "& " + " ".join("'" + str(arg).replace("'", "''") + "'" for arg in args)


def setup(args):
    candidate = args.codex or shutil.which("codex.exe") or shutil.which("codex")
    if not args.shell_only and candidate is None:
        raise ValueError("Indica --codex con la ruta absoluta del binario autorizado")
    executable = case.EXECUTABLE if args.shell_only else native_codex(candidate)
    out = new_out(args.out)
    project = out / "proyecto"
    project.mkdir()
    base = case.freeze_corpus(project)
    worker = out / "fixture.py"
    shutil.copyfile(case.__file__, worker)
    tasks = case.plan(base, executable, worker, smoke=args.shell_only, idempotent=not args.non_idempotent)
    register(out, MISSION, case.manifest(project, base, 1 if args.serial else 2), tasks)
    commands = {
        "status": ("status", "--json"),
        "run sin concesiones": ("run",),
        "pause": ("pause", "--reason", "Validar pausa con T activo"),
        "resume": ("resume", "--reason", "Validar reanudación"),
        "handoff M": ("handoff", "M"),
        "complete M": ("complete", "M", "--evidence", case.OUTPUTS["M"]),
        "handoff C": ("handoff", "C"),
        "report": ("report", "--output", "V2.md"),
    }
    if not args.shell_only:
        commands["run con concesiones"] = ("run", "--allow-codex", "all")
    for name, (command, *options) in commands.items():
        print(f"{name}\n{powershell([*mission_args(out), command, MISSION, *options])}")
    print("Comprobar antecedentes y generar decisión de la prueba local")
    print(powershell([case.EXECUTABLE, "-B", "-X", "utf8", worker, "conciliar", project]))
    print(f"SHA del Git sintético {base}\nÁrea de la misión {project}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="directorio privado nuevo, fuera de Git")
    parser.add_argument("--codex", help="ruta absoluta al binario nativo autorizado")
    parser.add_argument("--shell-only", action="store_true", help="sustituye Codex por shell en una base de ensayo")
    parser.add_argument("--non-idempotent", action="store_true", help="control de interrupción con R no idempotente")
    parser.add_argument("--serial", action="store_true", help="control con un solo slot")
    args = parser.parse_args()
    try:
        setup(args)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(2, f"v2_setup: {error}\n")


if __name__ == "__main__":
    main()
