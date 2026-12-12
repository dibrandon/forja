"""A0 · Inventario determinista de OpenSpec y FORJA para la auditoría de v0.6.0.

Uso: python -X utf8 a0_inventario.py REPO SALIDA_DIR

Solo lectura sobre REPO. Genera skills de OpenSpec en un directorio temporal para
compararlas byte a byte con las del repositorio. Escribe A0-INVENTARIO.json y
A0-INVENTARIO.md en SALIDA_DIR. Sin red: no consulta actualizaciones.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def npm_root() -> Path:
    appdata = os.environ.get("APPDATA")
    candidates = [Path(appdata) / "npm" / "node_modules"] if appdata else []
    for root in candidates:
        if (root / "@fission-ai" / "openspec").is_dir():
            return root
    raise SystemExit("No se encontró @fission-ai/openspec en el npm global")


def node() -> str:
    found = shutil.which("node")
    if not found:
        raise SystemExit("node no está en el PATH")
    return found


PKG = npm_root() / "@fission-ai" / "openspec"
OPENSPEC = [node(), str(PKG / "bin" / "openspec.js")]
ENV = {**os.environ, "NO_COLOR": "1", "OPENSPEC_TELEMETRY": "0", "DO_NOT_TRACK": "1"}


def run(args: list[str], cwd: Path) -> dict:
    proc = subprocess.run(
        [*OPENSPEC, *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
        errors="replace", env=ENV, stdin=subprocess.DEVNULL, timeout=120,
    )
    return {"args": args, "code": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}


def tree_hashes(root: Path) -> dict[str, str]:
    if not root.is_dir():
        return {}
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob("*")) if p.is_file()}


def main() -> int:
    repo, out = (Path(a).resolve() for a in sys.argv[1:3])
    out.mkdir(parents=True, exist_ok=True)
    pkg = json.loads((PKG / "package.json").read_text(encoding="utf-8"))
    inv: dict = {
        "openspec": {
            "package": pkg.get("name"), "version": pkg.get("version"), "license": pkg.get("license"),
            "license_head": (PKG / "LICENSE").read_text(encoding="utf-8").splitlines()[:3],
            "dependencies": pkg.get("dependencies", {}), "engines": pkg.get("engines", {}),
            "bin": pkg.get("bin"), "install_path": str(PKG),
            "node": subprocess.run([node(), "--version"], capture_output=True, text=True).stdout.strip(),
        },
        "commands": {},
        "repo_state": {},
        "skills": {},
        "templates": tree_hashes(repo / "templates"),
        "specs": sorted(p.name for p in (repo / "openspec" / "specs").iterdir() if p.is_dir()),
        "archived_changes": sorted(p.name for p in (repo / "openspec" / "changes" / "archive").iterdir()),
    }
    for cmd in ("", "init", "update", "change", "archive", "spec", "validate", "show", "status",
                "instructions", "new change", "list", "schema", "schemas", "templates", "context",
                "doctor", "store", "workset", "config", "install"):
        inv["commands"][cmd or "(raíz)"] = run([*cmd.split(), "--help"], repo)["stdout"]
    for label, args in {
        "list_changes": ["list", "--json"], "list_specs": ["list", "--specs", "--json"],
        "status_all": ["status", "--all", "--json"], "validate_all": ["validate", "--all", "--strict", "--json"],
        "schemas": ["schemas", "--json"], "instructions_tasks": ["instructions", "tasks", "--change", "ingenieria-unificada", "--json"],
        "instructions_apply": ["instructions", "apply", "--change", "ingenieria-unificada", "--json"],
    }.items():
        inv["repo_state"][label] = run(args, repo)

    for tool_dir in (".claude/skills", ".agents/skills"):
        inv["skills"][tool_dir] = tree_hashes(repo / tool_dir)
    with tempfile.TemporaryDirectory(prefix="forja-a0-") as tmp:
        gen, none = Path(tmp) / "gen", Path(tmp) / "none"
        gen.mkdir(); none.mkdir()
        inv["generated_init_claude_codex"] = run(
            ["init", "--tools", "claude,codex", "--language", "es", "--scope", "project", "--no-animation", str(gen)], gen)
        inv["generated_init_none"] = run(
            ["init", "--tools", "none", "--language", "es", "--scope", "project", "--no-animation", str(none)], none)
        inv["generated_files_claude_codex"] = tree_hashes(gen)
        inv["generated_files_none"] = tree_hashes(none)
    comparison = {}
    for tool_dir in (".claude/skills", ".agents/skills"):
        for rel, digest in inv["skills"][tool_dir].items():
            fresh = inv["generated_files_claude_codex"].get(f"{tool_dir}/{rel}")
            comparison[f"{tool_dir}/{rel}"] = "idéntico" if fresh == digest else ("distinto" if fresh else "no generado")
    inv["skills_vs_generated"] = comparison

    (out / "A0-INVENTARIO.json").write_text(json.dumps(inv, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = [
        "# A0 · Inventario determinista (OpenSpec y FORJA)", "",
        f"- OpenSpec {inv['openspec']['version']} · licencia {inv['openspec']['license']} · Node {inv['openspec']['node']}",
        f"- Dependencias de OpenSpec: {', '.join(sorted(inv['openspec']['dependencies']))}",
        f"- Specs vigentes: {', '.join(inv['specs'])}",
        f"- Cambios archivados: {len(inv['archived_changes'])}",
        f"- `validate --all --strict`: código {inv['repo_state']['validate_all']['code']}",
        f"- Archivos de `init --tools none`: {', '.join(inv['generated_files_none']) or '(ninguno)'}",
        "", "## Skills del repositorio frente a las generadas por OpenSpec", "",
        "| Archivo | Comparación |", "| --- | --- |",
        *(f"| `{k}` | {v} |" for k, v in sorted(comparison.items())),
        "", "El detalle (ayudas de comandos, salidas JSON y hashes) está en `A0-INVENTARIO.json`.",
    ]
    (out / "A0-INVENTARIO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
