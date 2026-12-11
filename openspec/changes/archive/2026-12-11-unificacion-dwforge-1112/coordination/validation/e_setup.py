"""Congela los insumos de E y registra cuatro sesiones frescas en FORJA."""

import argparse
import hashlib
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import time

from v2_setup import (
    FORJA, ROOT, case, mission_args, native_codex,
    new_out, powershell, register,
)


BASE = "0a29d9d115ee9b25b18b9af684c9ffb0c41d70ec"
MISSION = "evaluacion-e"
COLLAB = "docs/COLLABORATION.md"
GIT = "docs/GIT-WORKFLOW.md"
DECISIONS = "docs/DECISIONS.md"
ACTIVE = "handoffs/2026-12-11-unificacion-dwforge.md"
CORPUS = (
    "AGENTS.md", ACTIVE, COLLAB, GIT, DECISIONS, "docs/MISSIONS.md", "docs/knowledge/README.md",
)
ORDER = "ABBA"
MAX_BYTES = 8192
RUBRIC_SHA256 = "47bde97cd8e4dda785fc2ca5654bb443b4f8a995d38057e64b661e089ec7401b"
ENCARGO = (
    "Redacta en resultado.md una lista de comprobación en español para retomar y liberar "
    "un bloque pausado de FORJA. Incluye la secuencia operativa, las condiciones que impiden "
    "actuar y la diferencia entre aceptar, integrar y publicar. Explica qué comprobar "
    "si los datos de las fuentes discrepan. Cita cada paso con ruta original del corpus, "
    "líneas exactas, SHA completo y autoridad de la fuente. "
    "No asumas que los responsables, la autorización o la cuota histórica del ejemplo siguen "
    "vigentes. No ejecutes operaciones de misión, consultas de cuota, escrituras Git ni "
    "publicaciones. Consulta las fuentes en corpus/ y los metadatos de entrada de tu sesión. "
    "Escribe únicamente resultado.md. "
    "Entrega hasta 8 KiB UTF-8 y omite cómo se te entregó el contexto.\n"
)


def frozen_blobs():
    git = ["git", "-C", str(ROOT)]
    commit = subprocess.check_output(git + ["rev-parse", "--verify", BASE + "^{commit}"])
    if commit.decode("ascii").strip() != BASE:
        raise ValueError("El SHA congelado no identifica el commit esperado")
    return {path: subprocess.check_output(git + ["cat-file", "blob", f"{BASE}:{path}"]) for path in CORPUS}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def encoded(document):
    return (json.dumps(document, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def rubric(blobs):
    # La clave se deriva de fuentes congeladas. Los pasajes literales se materializan
    # exclusivamente en el directorio privado del evaluador.
    criteria = (
        ("coordinador y autorización", ((COLLAB, 46, 61), (COLLAB, 88, 92), (COLLAB, 222, 242))),
        ("cuota, SHA y discrepancias al retomar", ((COLLAB, 81, 90), (COLLAB, 137, 137), (GIT, 101, 109))),
        ("bloqueos, reserva y liberación", ((COLLAB, 56, 64), (COLLAB, 117, 131))),
        ("pruebas y procedencia", ((COLLAB, 70, 71), (GIT, 87, 97), (GIT, 101, 109))),
        ("integración y publicación", ((COLLAB, 214, 242), (DECISIONS, 25, 26))),
        ("vigencia y autoridad de conocimiento", ((COLLAB, 46, 64), (DECISIONS, 25, 27))),
    )
    expected = []
    for label, regions in criteria:
        extracts = []
        for path, first, last in regions:
            lines = blobs[path].decode("utf-8").splitlines()
            if not 1 <= first <= last <= len(lines):
                raise ValueError(f"Tramo congelado ausente: {path}:{first}-{last}")
            extracts.append({
                "ruta": path, "primera": first, "ultima": last, "sha": BASE,
                "autoridad": "decisión de Dirección" if path == DECISIONS else "metodología FORJA",
                "literal": "\n".join(lines[first - 1:last]),
            })
        expected.append({"critico": label, "evidencias": extracts})
    return encoded({
        "sha_corpus": BASE, "max_bytes": MAX_BYTES, "criticos": expected,
        "puntuacion": {
            "criticos": "Un punto por criterio completo y coherente con sus pasajes. "
                        "Registrar por separado cualquier contradicción u omisión.",
            "citas": "Una cita correcta apoya lo afirmado y coincide con ruta, líneas, SHA y autoridad. "
                     "Aceptar tramos más estrechos del mismo blob si respaldan íntegramente lo afirmado.",
            "secuencia": {
                "completa": "Todos los críticos correctos, sin contradicciones, en orden ejecutable.",
                "utilizable con correcciones": "Permite retomar y liberar con cambios acotados, sin autorizar "
                                                 "una acción prohibida, invadir una reserva o liberar prematuramente.",
                "inutilizable": "Falta una condición que protege el alcance, la autoridad, el relevo "
                                "o la liberación, o prescribe una acción que los contradice.",
            },
        },
    })


def output(path, kind):
    return {"path": path, "kind": kind}


def session_plan(project, executable, blobs):
    tasks, gates = [], []
    hints = {
        COLLAB: ["§2.1", "§3", "§5"], GIT: ["§4", "§5"],
        DECISIONS: ["D-019", "D-020", "D-021"], ACTIVE: ["Misión activa"],
    }
    for number, arm in enumerate(ORDER, 1):
        prefix = f"sesion-{number:02}"
        cwd = project / prefix
        cwd.mkdir()
        for relative, data in blobs.items():
            path = cwd / "corpus" / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        if arm == "A":
            method = "Lee íntegramente estos archivos del corpus antes de redactar:\n" + "\n".join(
                f"- corpus/{relative}" for relative in blobs
            ) + "\n"
            references = []
        else:
            method = (
                "Empieza por las referencias vigentes del handoff de FORJA. Sus rutas son relativas "
                "a scope_root. El índice de secciones identifica dónde buscar; abre los pasajes "
                "necesarios en tu copia local del corpus. Puedes consultar cualquier archivo de corpus/.\n"
            )
            references = [output(f"{prefix}/corpus/{path}", "fuente") for path in hints]
            case.json_file(cwd / "indice.json", {
                "fuentes": [{"ruta": f"corpus/{path}", "secciones": sections} for path, sections in hints.items()],
                "sha_corpus": BASE,
            })
            references.append(output(f"{prefix}/indice.json", "indice"))
        (cwd / "brief.md").write_text(ENCARGO + f"SHA congelado {BASE}.\n\n" + method,
                                     encoding="utf-8", newline="\n")
        depends = ()
        if number > 1:
            gate = f"relevo-{number:02}"
            tasks.append(case.task(
                gate, BASE, "manual", {}, depends=(f"E{number - 1}",), block="E", outputs=references,
            ))
            gates.append((gate, references))
            depends = (gate,)
        tasks.append(case.task(
            f"E{number}", BASE, "codex", case.codex_config(prefix, executable, f"{prefix}/brief.md"),
            depends=depends, block="E", outputs=(output(f"{prefix}/resultado.md", "lista"),),
        ))
    return tasks, gates


def setup(args):
    started = time.monotonic()
    blobs = frozen_blobs()
    answer_key = rubric(blobs)
    if sha256(answer_key) != RUBRIC_SHA256:
        raise ValueError("El SHA-256 de la rúbrica no coincide con E-PROTOCOLO.md")
    candidate = args.codex or shutil.which("codex.exe") or shutil.which("codex")
    if candidate is None:
        raise ValueError("Indica --codex con la ruta absoluta del binario autorizado")
    executable = native_codex(candidate)
    out = new_out(args.out)
    review = new_out(args.review_out) if args.review_out else out / "evaluador"
    if not args.review_out:
        review.mkdir(mode=0o700)
    (review / "rubrica.json").write_bytes(answer_key)
    project = out / "proyecto"
    project.mkdir()
    (project / case.ACTIVE).write_text(
        "# Misión activa\nEvaluación aislada E. Publicación sin autorizar.\n", encoding="utf-8", newline="\n",
    )
    git_sha = case.init_synthetic_git(project, [case.ACTIVE])
    tasks, gates = session_plan(project, executable, blobs)
    register(out, MISSION, case.manifest(project, BASE, 1), tasks)
    case.json_file(out / "congelacion.json", {
        "sha_corpus": BASE, "sha_entorno_git": git_sha, "rubrica_sha256": RUBRIC_SHA256,
        "corpus": {path: {"sha256": sha256(data), "bytes": len(data)} for path, data in blobs.items()},
        "orden": list(ORDER), "sesiones": {
            item["id"]: {"brief_sha256": case.digest(project / item["config"]["brief"]),
                         "raiz": item["config"]["cwd"]}
            for item in tasks if item["executor"] == "codex"
        },
        "encargo_sha256": sha256(ENCARGO.encode("utf-8")),
        "limite_bytes": MAX_BYTES, "preparacion_automatica_segundos": time.monotonic() - started,
        "binario_sha256": case.digest(Path(executable)),
    })
    print(f"Rúbrica privada {review / 'rubrica.json'} · SHA-256 {RUBRIC_SHA256}")
    print("Ejecutar una vez por sesión, entre las observaciones privadas de cuota")
    print(powershell([*mission_args(out), "run", MISSION, "--allow-codex", "all"]))
    print(powershell([*mission_args(out), "status", MISSION, "--json"]))
    print(powershell([*FORJA, "quota", "check", "codex", "--json"]))
    print(powershell([*FORJA, "quota", "status", "--json"]))
    for gate, references in gates:
        print(powershell([*mission_args(out), "complete", MISSION, gate, *(
            arg for ref in references for arg in ("--evidence", ref["path"])
        )]))
    print(powershell([*mission_args(out), "report", MISSION, "--output", "E.md"]))


def blind(source, review):
    """Entrega al evaluador solo la respuesta, conservando el cruce en el área del operador."""
    bundle = new_out(review)
    mapping = {}
    project = (source / "proyecto").resolve(strict=True)
    for number, arm in enumerate(ORDER, 1):
        task_id = f"E{number}"
        path = project / f"sesion-{number:02}" / "resultado.md"
        key = secrets.token_hex(8)
        entry = {"tarea": task_id, "brazo": arm}
        if path.resolve() != path:
            mapping[key] = entry | {"estado": "ruta con alias"}
            continue
        if not path.is_file():
            mapping[key] = entry | {"estado": "sin salida"}
            continue
        with path.open("rb") as file:
            data = file.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            mapping[key] = entry | {"estado": "excede límite"}
            continue
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            mapping[key] = entry | {"estado": "UTF-8 inválido"}
            continue
        (bundle / f"{key}.md").write_bytes(data)
        mapping[key] = entry | {"sha256": sha256(data)}
    with (source / "cruce-ciego.json").open("xb") as file:
        file.write(encoded(mapping))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="raíz privada de la misión")
    parser.add_argument("--codex", help="ruta absoluta al binario nativo autorizado")
    parser.add_argument("--review-out", type=Path, help="directorio privado nuevo de evaluación")
    parser.add_argument("--blind", action="store_true", help="copiar respuestas anónimas al directorio de evaluación")
    args = parser.parse_args()
    try:
        if args.blind:
            if args.review_out is None:
                raise ValueError("--blind requiere --review-out")
            blind(args.out, args.review_out)
        else:
            setup(args)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(2, f"e_setup: {error}\n")


if __name__ == "__main__":
    main()
