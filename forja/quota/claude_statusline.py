"""Claude Code statusLine integration.

Claude Code pipes a JSON document to the statusLine command after events (new assistant message,
/compact, mode changes, timers). A local run does not mean new server data: rate limits only change
with API responses. FORJA therefore records a window observation only when the session's API
counter (cost.total_api_duration_ms) changes, and keeps the local run time separately.

Persisted fields are limited to what quota decisions need: model, effort, context usage, rate
limit windows and timestamps. No cwd, transcript path, session name or cost in money is stored.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

from forja.quota.model import Observation, Window
from forja.quota.store import read_json, write_json_atomic

STATE_SCHEMA = "forja.claude-statusline/1"
STATE_FILE = "claude-statusline.json"
MAX_SESSIONS = 20
WINDOW_DURATIONS = {"five_hour": 300, "seven_day": 10080}


def _session_key(session_id: str | None) -> str:
    return hashlib.sha256((session_id or "").encode("utf-8")).hexdigest()[:12]


def ingest(payload: dict, home: Path, now: int | None = None) -> dict:
    """Merge one statusline payload into the persisted state and return the new state."""
    now = int(now if now is not None else time.time())
    path = home / STATE_FILE
    state = read_json(path) or {}
    if state.get("schema") != STATE_SCHEMA:
        state = {"schema": STATE_SCHEMA, "sessions": {}, "windows": {}}

    key = _session_key(payload.get("session_id"))
    cost = payload.get("cost") if isinstance(payload.get("cost"), dict) else {}
    api_ms = cost.get("total_api_duration_ms")
    previous = state["sessions"].get(key)

    new_server_data, estimated, observed_at = False, False, now
    if previous is None:
        if api_ms:
            new_server_data, estimated = True, True
            transcript = payload.get("transcript_path")
            try:
                observed_at = min(now, int(os.path.getmtime(transcript))) if transcript else now
            except (OSError, TypeError, ValueError):
                observed_at = now
    elif api_ms != previous.get("api_ms"):
        new_server_data = True

    rate_limits = payload.get("rate_limits")
    if new_server_data and isinstance(rate_limits, dict):
        for name, value in rate_limits.items():
            if not isinstance(value, dict) or "used_percentage" not in value:
                continue
            current = state["windows"].get(name)
            if current and (current.get("observed_at") or 0) > observed_at:
                continue  # never overwrite a newer observation with an older estimate
            state["windows"][name] = {
                "used_percent": value.get("used_percentage"),
                "resets_at": value.get("resets_at"),
                "observed_at": observed_at,
                "estimated": estimated,
            }
        state["last_server_data_at"] = max(observed_at, state.get("last_server_data_at") or 0)
    if new_server_data and not isinstance(rate_limits, dict):
        state["rate_limits_missing_at"] = now

    state["sessions"][key] = {"api_ms": api_ms, "seen_at": now}
    if len(state["sessions"]) > MAX_SESSIONS:
        ordered = sorted(state["sessions"].items(), key=lambda kv: kv[1].get("seen_at") or 0)
        state["sessions"] = dict(ordered[-MAX_SESSIONS:])

    model = payload.get("model") if isinstance(payload.get("model"), dict) else {}
    effort = payload.get("effort") if isinstance(payload.get("effort"), dict) else {}
    ctx = payload.get("context_window") if isinstance(payload.get("context_window"), dict) else {}
    state["local"] = {
        "model_id": model.get("id"),
        "model_name": model.get("display_name"),
        "effort": effort.get("level"),
        "context_used_percent": ctx.get("used_percentage"),
        "context_window_size": ctx.get("context_window_size"),
        "claude_code_version": payload.get("version"),
    }
    state["last_run_at"] = now
    write_json_atomic(path, state)
    return state


def observation(home: Path) -> Observation:
    state = read_json(home / STATE_FILE)
    if not state or state.get("schema") != STATE_SCHEMA:
        obs = Observation(provider="claude", source="claude-statusline", observed_at=None)
        obs.notes.append("sin datos: la statusline de FORJA no está instalada o Claude Code aún no la ha ejecutado")
        return obs
    windows = []
    for name, w in sorted(state.get("windows", {}).items()):
        windows.append(Window(
            id=name, used_percent=w.get("used_percent"), resets_at=w.get("resets_at"),
            duration_minutes=WINDOW_DURATIONS.get(name), observed_at=w.get("observed_at"),
            estimated=bool(w.get("estimated"))))
    observed = max((w.observed_at for w in windows if w.observed_at), default=None)
    obs = Observation(provider="claude", source="claude-statusline", observed_at=observed,
                      windows=windows, details=dict(state.get("local") or {}))
    obs.details["statusline_last_run_at"] = state.get("last_run_at")
    if not windows:
        obs.notes.append("Claude Code no ha enviado rate_limits (solo planes de suscripción y tras la primera respuesta de la API)")
    if any(w.estimated for w in windows):
        obs.notes.append("alguna fecha de observación es estimada (primera ejecución de una sesión)")
    return obs


def render_line(state: dict, now: int | None = None) -> str:
    now = int(now if now is not None else time.time())
    local = state.get("local") or {}
    parts = [local.get("model_name") or local.get("model_id") or "Claude"]
    if local.get("effort"):
        parts.append(str(local["effort"]))
    if local.get("context_used_percent") is not None:
        parts.append(f"ctx {local['context_used_percent']:.0f}%")
    labels = {"five_hour": "5h", "seven_day": "7d"}
    for name, w in sorted(state.get("windows", {}).items()):
        label = labels.get(name, name)
        resets = w.get("resets_at")
        if resets is not None and resets <= now and (w.get("observed_at") or 0) < resets:
            parts.append(f"{label} ?")
            continue
        text = f"{label} {w.get('used_percent', 0):.0f}%"
        if resets:
            text += " (" + datetime.fromtimestamp(resets).strftime("%H:%M") + ")"
        parts.append(text)
    return " | ".join(parts)


def run(stdin_text: str, home: Path) -> str:
    """Statusline entry point. Never raises: a broken statusline must not disturb Claude Code."""
    try:
        payload = json.loads(stdin_text) if stdin_text.strip() else {}
        if not isinstance(payload, dict):
            payload = {}
        return render_line(ingest(payload, home))
    except Exception as exc:  # noqa: BLE001 - statusline must always print something
        return f"FORJA statusline: {type(exc).__name__}"


# --- Reversible installation in ~/.claude/settings.json -------------------------------------

MARKER = "forja.py"


def statusline_command() -> str:
    launcher = (Path(__file__).resolve().parents[2] / "bin" / "forja.py").as_posix()
    python = Path(sys.executable).as_posix()
    return f'"{python}" -X utf8 "{launcher}" statusline'


def _backup(path: Path) -> Path | None:
    if not path.exists():
        return None
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    target = path.with_name(f"{path.name}.forja-backup-{stamp}")
    shutil.copy2(path, target)
    return target


def _load_settings(path: Path) -> dict:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} no contiene un objeto JSON")
    return data


def installed_state(path: Path) -> str:
    """'absent', 'forja' or 'foreign'."""
    try:
        current = _load_settings(path).get("statusLine")
    except (OSError, ValueError):
        return "unreadable"
    if not current:
        return "absent"
    return "forja" if MARKER in str(current.get("command", "")) else "foreign"


def install(path: Path) -> tuple[bool, str]:
    settings = _load_settings(path)
    current = settings.get("statusLine")
    if current and MARKER not in str(current.get("command", "")):
        return False, f"ya existe una statusLine ajena a FORJA; no se modifica: {json.dumps(current)}"
    wanted = {"type": "command", "command": statusline_command(), "padding": 0}
    if current == wanted:
        return True, "la statusline de FORJA ya estaba instalada"
    backup = _backup(path)
    settings["statusLine"] = wanted
    write_json_atomic(path, settings)
    return True, f"statusline instalada en {path}" + (f" (copia: {backup.name})" if backup else "")


def uninstall(path: Path) -> tuple[bool, str]:
    settings = _load_settings(path)
    current = settings.get("statusLine")
    if not current:
        return True, "no había statusline instalada"
    if MARKER not in str(current.get("command", "")):
        return False, "la statusline actual no es de FORJA; no se modifica"
    backup = _backup(path)
    del settings["statusLine"]
    write_json_atomic(path, settings)
    return True, f"statusline de FORJA retirada de {path} (copia: {backup.name})"
