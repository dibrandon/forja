"""Environment diagnosis for the Quota Monitor. Read-only except for the FORJA_HOME write probe."""

from __future__ import annotations

import sys
import time
from pathlib import Path

from forja.quota import claude_statusline, claude_usage, codex_appserver, codex_jsonl
from forja.quota.config import ConfigError, claude_settings_path, codex_home, forja_home, load_config
from forja.quota.service import USAGE_CACHE, USAGE_CWD, disable_claude_usage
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
        add("codex_cli", OK, codex_appserver.codex_version())
    except (codex_appserver.AppServerError, OSError) as exc:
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

    claude_ok = False
    try:
        exe = claude_usage.command()[0]
        add("claude_cli", OK, f"{claude_usage.claude_version(exe)} ({exe})")
        claude_ok = True
    except (claude_usage.UsageError, OSError) as exc:
        add("claude_cli", FAIL, str(exc), "instalar Claude Code o definir FORJA_CLAUDE_BIN")

    usage_state = read_json(home / USAGE_CACHE) or {}
    if usage_state.get("inference_detected_at"):
        add("claude_usage", FAIL, "fuente /usage desactivada tras detectar indicios de inferencia",
            f"revisar {home / USAGE_CACHE} y borrarlo para reactivarla")
    elif offline or not claude_ok:
        add("claude_usage", WARN, "no comprobado" + (" (--offline)" if offline else ""))
    else:
        started = time.monotonic()
        try:
            timeout = cfg["claude_usage_timeout_seconds"] if cfg else 30
            report, _ = claude_usage.read_usage(home / USAGE_CWD, timeout)
            n = len(claude_usage.observation_from_report(report, int(time.time())).windows)
            add("claude_usage", OK if n else WARN,
                f"/usage respondió sin inferencia en {time.monotonic() - started:.1f} s con {n} límites")
        except claude_usage.InferenceDetected as exc:
            path = disable_claude_usage(home, int(time.time()), str(exc))
            add("claude_usage", FAIL, f"{exc}; fuente /usage desactivada",
                f"revisar la versión de Claude Code y borrar {path} para reactivarla")
        except claude_usage.UsageError as exc:
            add("claude_usage", FAIL, str(exc), "se usará la statusline o la última observación guardada")

    settings = claude_settings_path()
    state = claude_statusline.installed_state(settings)
    if state == "forja":
        add("claude_statusline_config", OK, f"statusLine de FORJA en {settings}")
    elif state == "foreign":
        add("claude_statusline_config", WARN, "hay otra statusLine configurada (complementaria)",
            "integrarla a mano: ver docs/QUOTA-MONITOR.md")
    else:
        add("claude_statusline_config", WARN, f"statusLine {state} en {settings} (complementaria)",
            "opcional: forja statusline install")

    snap = read_json(home / claude_statusline.STATE_FILE)
    if snap and snap.get("last_run_at"):
        detail = f"última ejecución hace {_age(time.time() - snap['last_run_at'])}"
        server = snap.get("last_server_data_at")
        detail += f"; último dato del servidor hace {_age(time.time() - server)}" if server else "; sin rate_limits todavía"
        add("claude_statusline_data", OK if server else WARN, detail,
            "" if server else "enviar un mensaje en Claude Code con un plan de suscripción")
    else:
        add("claude_statusline_data", WARN, "Claude Code no ha ejecutado la statusline de FORJA (complementaria)",
            "instalarla y abrir una sesión de Claude Code (CLI); ver limitaciones en docs/QUOTA-MONITOR.md")
    return checks
