"""DEV-MODE · I04/I07 · Inventario de dependencias en SOLO LECTURA.

Recorre los repositorios indicados sin escribir en ellos: manifiestos (package.json, .nvmrc,
pyproject, requirements), lockfiles (paquetes nativos con restricción de plataforma), CI de
GitHub, configuración de Playwright y marcadores específicos de Windows en archivos
versionados (git ls-files). Añade las versiones de las herramientas instaladas en el equipo.
Solo biblioteca estándar.

Uso: python -X utf8 inventario_deps.py --salida RUTA.json REPO [REPO ...]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

MARCADORES = {
    "powershell": re.compile(r"\bpowershell(\.exe)?\b|\bpwsh\b", re.I),
    "cmd_bat": re.compile(r"\.(cmd|bat)\b|\bcmd(\.exe)?\s+/c\b", re.I),
    "ruta_absoluta_windows": re.compile(r"\b[A-Za-z]:\\\\?[A-Za-z]"),
    "localappdata_userprofile": re.compile(r"LOCALAPPDATA|USERPROFILE|APPDATA", re.I),
    "win32_api": re.compile(r"\bmsvcrt\b|\bwinreg\b|\bctypes\.windll\b|\bkernel32\b|CREATE_NO_WINDOW|"
                            r"CREATE_NEW_PROCESS_GROUP|JobObject|\btaskkill\b|\btasklist\b|"
                            r"Get-CimInstance|\bwmic\b|\bWMI\b", re.I),
    "deteccion_plataforma": re.compile(r"sys\.platform|os\.name\s*==|platform\.system\(|"
                                       r"process\.platform|\bwin32\b", re.I),
    "exe_explicito": re.compile(r"\w\.exe\b", re.I),
}
EXT_TEXTO = {".py", ".ts", ".tsx", ".js", ".mjs", ".cjs", ".json", ".ps1", ".cmd", ".bat", ".sh",
             ".yml", ".yaml", ".toml", ".md", ".cfg", ".ini", ""}


def ejecutar(argv: list[str], cwd: Path | None = None) -> str | None:
    exe = shutil.which(argv[0])
    if not exe:
        return None
    try:
        import os
        entorno = dict(os.environ, WSL_UTF8="1")  # wsl.exe emite UTF-16 sin esta variable
        r = subprocess.run([exe, *argv[1:]], cwd=cwd, capture_output=True, text=True, env=entorno,
                           encoding="utf-8", errors="replace", timeout=60, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"error: {exc}"
    return (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr).strip() else ""


def leer_json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def nativos_lock(lock: dict) -> list[dict]:
    """Paquetes del lockfile con restricción os/cpu (binarios nativos por plataforma)."""
    salida = []
    for nombre, meta in (lock.get("packages") or {}).items():
        if not nombre or not isinstance(meta, dict):
            continue
        if meta.get("os") or meta.get("cpu") or meta.get("hasInstallScript"):
            salida.append({"paquete": nombre.split("node_modules/")[-1], "version": meta.get("version"),
                           "os": meta.get("os"), "cpu": meta.get("cpu"),
                           "install_script": bool(meta.get("hasInstallScript")),
                           "opcional": bool(meta.get("optional"))})
    return salida


def marcadores(repo: Path) -> dict:
    archivos = ejecutar(["git", "ls-files"], repo)  # solo para comprobar que es repo
    if archivos is None:
        return {"error": "git no disponible"}
    r = subprocess.run(["git", "ls-files", "-z"], cwd=repo, capture_output=True)
    rutas = [x for x in r.stdout.decode("utf-8", "replace").split("\0") if x]
    res: dict[str, list] = {k: [] for k in MARCADORES}
    for rel in rutas:
        p = repo / rel
        if p.suffix.lower() not in EXT_TEXTO or "node_modules" in rel or rel.startswith("openspec/changes/archive"):
            continue
        try:
            texto = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for clave, rx in MARCADORES.items():
            n = len(rx.findall(texto))
            if n:
                res[clave].append({"archivo": rel, "n": n})
    return {"archivos_versionados": len(rutas),
            "por_marcador": {k: sorted(v, key=lambda x: -x["n"]) for k, v in res.items()},
            "scripts_windows": [x for x in rutas if x.lower().endswith((".ps1", ".cmd", ".bat"))],
            "scripts_posix": [x for x in rutas if x.lower().endswith(".sh")]}


def repo_info(repo: Path) -> dict:
    info: dict = {"ruta": str(repo), "head": ejecutar(["git", "log", "-1", "--format=%h %ad %s", "--date=short"], repo),
                  "rama": ejecutar(["git", "branch", "--show-current"], repo)}
    pkg = leer_json(repo / "package.json")
    if pkg:
        info["node"] = {"engines": pkg.get("engines"), "type": pkg.get("type"),
                        "packageManager": pkg.get("packageManager"),
                        "scripts": pkg.get("scripts"), "dependencies": pkg.get("dependencies"),
                        "devDependencies": pkg.get("devDependencies")}
    for f in (".nvmrc", ".node-version", ".python-version", ".npmrc", ".gitattributes", ".editorconfig"):
        if (repo / f).is_file():
            info.setdefault("config", {})[f] = (repo / f).read_text(encoding="utf-8", errors="replace")[:600]
    lock = leer_json(repo / "package-lock.json")
    if lock:
        info["lock"] = {"lockfileVersion": lock.get("lockfileVersion"), "nativos": nativos_lock(lock)}
    for f in ("pyproject.toml", "requirements.txt", "requirements-dev.txt", "setup.cfg"):
        if (repo / f).is_file():
            info.setdefault("python", {})[f] = (repo / f).read_text(encoding="utf-8", errors="replace")[:1500]
    wf = repo / ".github" / "workflows"
    if wf.is_dir():
        info["ci"] = {}
        for y in sorted(wf.glob("*.y*ml")):
            t = y.read_text(encoding="utf-8", errors="replace")
            info["ci"][y.name] = {"runs_on": sorted(set(re.findall(r"runs-on:\s*(.+)", t))),
                                  "uses": sorted(set(re.findall(r"uses:\s*([^\s#]+)", t)))}
    for f in ("playwright.config.ts", "playwright.config.js", "vite.config.ts", "vitest.config.ts", "vercel.json"):
        if (repo / f).is_file():
            info.setdefault("configs", {})[f] = (repo / f).read_text(encoding="utf-8", errors="replace")[:1500]
    info["marcadores_windows"] = marcadores(repo)
    return info


def herramientas() -> dict:
    cmds = {
        "git": ["git", "--version"], "gh": ["gh", "--version"], "node": ["node", "--version"],
        "npm": ["npm", "--version"], "pnpm": ["pnpm", "--version"], "bun": ["bun", "--version"],
        "python": [sys.executable, "--version"], "py_launcher": ["py", "--list"],
        "uv": ["uv", "--version"], "sqlite3": ["sqlite3", "--version"], "docker": ["docker", "--version"],
        "podman": ["podman", "--version"], "code": ["code", "--version"], "claude": ["claude", "--version"],
        "codex": ["codex", "--version"], "ollama": ["ollama", "--version"], "opencode": ["opencode", "--version"],
        "qwen": ["qwen", "--version"], "wsl": ["wsl", "--status"], "openspec_global": ["openspec", "--version"],
        "nvidia-smi": ["nvidia-smi", "--version"], "rustc": ["rustc", "--version"], "go": ["go", "version"],
        "java": ["java", "-version"], "cl_msvc": ["cl"], "gcc": ["gcc", "--version"], "make": ["make", "--version"],
    }
    salida = {}
    for k, argv in cmds.items():
        salida[k] = {"ruta": shutil.which(argv[0]), "version": ejecutar(argv)}
    import sqlite3
    salida["python_sqlite3_modulo"] = sqlite3.sqlite_version
    return salida


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", required=True)
    ap.add_argument("repos", nargs="+")
    a = ap.parse_args()
    datos = {"esquema": "dev-mode/inventario-deps/1",
             "tomado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "herramientas": herramientas(),
             "repos": {Path(r).name: repo_info(Path(r)) for r in a.repos}}
    out = Path(a.salida)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"inventario escrito en {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
