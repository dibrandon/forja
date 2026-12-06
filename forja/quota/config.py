"""Runtime locations and configuration. Runtime data never lives inside the repository."""

from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULTS: dict = {
    "stale_after_minutes": 30,
    "reserve_percent": {"codex": 10, "claude": 0},
    "appserver_timeout_seconds": 20,
    "jsonl_max_files": 30,
}


def forja_home() -> Path:
    """Directory for snapshots and config: FORJA_HOME, else a per-user state directory."""
    env = os.environ.get("FORJA_HOME")
    if env:
        return Path(env)
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "forja"
    base = os.environ.get("XDG_STATE_HOME") or str(Path.home() / ".local" / "state")
    return Path(base) / "forja"


def codex_home() -> Path:
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


def claude_settings_path() -> Path:
    base = os.environ.get("CLAUDE_CONFIG_DIR") or str(Path.home() / ".claude")
    return Path(base) / "settings.json"


class ConfigError(ValueError):
    pass


def load_config(home: Path | None = None) -> dict:
    """Defaults merged with FORJA_HOME/config.json. Invalid files raise ConfigError."""
    cfg = json.loads(json.dumps(DEFAULTS))
    path = (home or forja_home()) / "config.json"
    if not path.exists():
        return cfg
    try:
        user = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"{path}: {exc}") from exc
    if not isinstance(user, dict):
        raise ConfigError(f"{path}: se esperaba un objeto JSON")
    for key, value in user.items():
        if key not in DEFAULTS:
            raise ConfigError(f"{path}: clave desconocida '{key}'")
        if isinstance(DEFAULTS[key], dict):
            if not isinstance(value, dict):
                raise ConfigError(f"{path}: '{key}' debe ser un objeto")
            cfg[key].update(value)
        else:
            cfg[key] = value
    for provider, pct in cfg["reserve_percent"].items():
        if not isinstance(pct, (int, float)) or not 0 <= pct < 100:
            raise ConfigError(f"{path}: reserve_percent.{provider} debe estar entre 0 y 99")
    if not isinstance(cfg["stale_after_minutes"], (int, float)) or cfg["stale_after_minutes"] <= 0:
        raise ConfigError(f"{path}: stale_after_minutes debe ser positivo")
    return cfg
