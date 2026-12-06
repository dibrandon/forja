"""Environment diagnosis for the Quota Monitor. Read-only except for the FORJA_HOME write probe."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

from forja.quota import claude_statusline, codex_appserver, codex_jsonl
from forja.quota.config import ConfigError, claude_settings_path, codex_home, forja_home, load_config
from forja.quota.store import read_json

OK, WARN, FAIL = "ok", "warn", "fail"


def _age(seconds: float) -> str:
    seconds = int(seconds)
    if seconds < 120:
        return f"{seconds} s"
    if seconds < 7200:
        return f"{seconds // 60} min"
    return f"{seconds // 3600} h"


def run_checks(offline: bool = False, home: Path | None = None) -> list[dict]:
    home = home or forja_home()
    checks: list[dict] = []

    def add(name: str, status: str, detail: str, action: str = "") -> None:
        checks.append({"check": name, "status": status, "detail": detail, "action": action})

    v = sys.version_info
    add("python", OK if v >= (3, 11) else FAIL, f"{v.major}.{v.minor}.{v.micro}",
        "" if v >= (3, 11) else "instalar Python 3.11 o superior (tomllib)")

    try:
        home.mkdir(parents=True, exist_ok=True)
        probe = home / ".write-probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        add("forja_home", OK, str(home))
    except OSError as exc:
        add("forja_home", FAIL, f"{home}: {exc}", "definir FORJA_HOME en un directorio escribible")

    cfg = None
    try:
        cfg = load_config(home)
        add("config", OK, "valores por defecto" if not (home / "config.json").exists()
            else str(home / "config.json"))
    except ConfigError as exc:
        add("config", FAIL, str(exc), "corregir o eliminar config.json")

    try:
        cmd = codex_appserver.default_command()
        out = subprocess.run([cmd[0], "--version"], capture_output=True, text=True, timeout=20)
        add("codex_cli", OK if out.returncode == 0 else FAIL, (out.stdout or out.stderr).strip())
    except (codex_appserver.AppServerError, OSError, subprocess.TimeoutExpired) as exc:
        add("codex_cli", FAIL, str(exc), "instalar Codex CLI o definir FORJA_CODEX_BIN")

    if offline:
        add("codex_app_server", WARN, "no comprobado (--offline)")
    else:
        started = time.monotonic()
        try:
            timeout = cfg["appserver_timeout_seconds"] if cfg else 20
            result = codex_appserver.read_rate_limits(timeout=timeout)
            n = len(codex_appserver.observation_from_result(result, int(time.time())).windows)
            add("codex_app_server", OK if n else WARN,
                f"account/rateLimits/read respondió en {time.monotonic() - started:.1f} s con {n} ventanas")
        except codex_appserver.AppServerError as exc:
            add("codex_app_server", FAIL, str(exc), "se usará el respaldo JSONL; revisar la autenticación de Codex")

    files = codex_jsonl.session_files(codex_home(), 30)
    records = codex_jsonl.latest_records(files)
    if records:
        newest = max(ts for ts, _ in records.values())
        add("codex_jsonl", OK, f"{len(files)} sesiones recientes; último rate_limits hace {_age(time.time() - newest)}")
    else:
        add("codex_jsonl", WARN, f"sin rate_limits en {codex_home() / 'sessions'}",
            "normal si Codex no se ha usado en este equipo")

    settings = claude_settings_path()
    state = claude_statusline.installed_state(settings)
    if state == "forja":
        add("claude_statusline_config", OK, f"statusLine de FORJA en {settings}")
    elif state == "foreign":
        add("claude_statusline_config", FAIL, "hay otra statusLine configurada",
            "integrarla a mano: ver docs/QUOTA-MONITOR.md")
    else:
        add("claude_statusline_config", FAIL, f"statusLine {state} en {settings}",
            "ejecutar: forja statusline install")

    snap = read_json(home / claude_statusline.STATE_FILE)
    if snap and snap.get("last_run_at"):
        detail = f"última ejecución hace {_age(time.time() - snap['last_run_at'])}"
        server = snap.get("last_server_data_at")
        detail += f"; último dato del servidor hace {_age(time.time() - server)}" if server else "; sin rate_limits todavía"
        add("claude_statusline_data", OK if server else WARN, detail,
            "" if server else "enviar un mensaje en Claude Code con un plan de suscripción")
    else:
        add("claude_statusline_data", FAIL, "Claude Code no ha ejecutado la statusline de FORJA",
            "instalarla y abrir una sesión de Claude Code (CLI); ver limitaciones en docs/QUOTA-MONITOR.md")
    return checks
