"""Collects observations from every source and builds the public quota contract."""

from __future__ import annotations

import time
import tomllib
from dataclasses import asdict
from pathlib import Path

from forja.quota import claude_statusline, codex_appserver, codex_jsonl
from forja.quota.config import codex_home, forja_home, load_config
from forja.quota.model import SCHEMA, Observation, Window, evaluate, iso
from forja.quota.store import read_json, write_json_atomic

PROVIDERS = ("claude", "codex")
APPSERVER_CACHE = "codex-appserver.json"


def _codex_config_model(home: Path) -> dict:
    """Configured default model/effort in ~/.codex/config.toml (only these two keys are read)."""
    try:
        data = tomllib.loads((home / "config.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    return {"configured_model": data.get("model"),
            "configured_effort": data.get("model_reasoning_effort")}


def _cache_observation(home: Path, obs: Observation) -> None:
    write_json_atomic(home / APPSERVER_CACHE, {"schema": "forja.codex-appserver/1", **asdict(obs)})


def _cached_observation(home: Path) -> Observation | None:
    data = read_json(home / APPSERVER_CACHE)
    if not data or data.get("schema") != "forja.codex-appserver/1":
        return None
    data.pop("schema")
    windows = [Window(**w) for w in data.pop("windows", [])]
    obs = Observation(**data, windows=windows)
    obs.source = "codex-app-server-cache"
    obs.notes = [n for n in obs.notes] + ["última consulta guardada de App Server"]
    return obs


def collect_codex(home: Path, cfg: dict, offline: bool = False, now: int | None = None,
                  command: list[str] | None = None) -> Observation:
    now = int(now if now is not None else time.time())
    errors: list[str] = []
    obs: Observation | None = None
    if not offline:
        try:
            result = codex_appserver.read_rate_limits(command, cfg["appserver_timeout_seconds"])
            obs = codex_appserver.observation_from_result(result, now)
            _cache_observation(home, obs)
        except codex_appserver.AppServerError as exc:
            errors.append(str(exc))
    files = codex_jsonl.session_files(codex_home(), int(cfg["jsonl_max_files"]))
    if obs is None:
        candidates = [c for c in (_cached_observation(home), codex_jsonl.observation_from_files(files))
                      if c is not None]
        obs = max(candidates, key=lambda c: c.observed_at or -1)
        if offline:
            obs.notes.append("modo sin conexión: no se consultó App Server")
    obs.errors.extend(errors)
    obs.details.update(_codex_config_model(codex_home()))
    turn = codex_jsonl.last_turn_context(files)
    if turn:
        obs.details["last_session_model"] = turn.get("model")
        obs.details["last_session_effort"] = turn.get("effort")
        obs.details["last_session_at"] = turn.get("at")
    return obs


def collect_claude(home: Path) -> Observation:
    obs = claude_statusline.observation(home)
    last_run = obs.details.get("statusline_last_run_at")
    if last_run:
        obs.details["statusline_last_run_at"] = iso(last_run)
    return obs


def build_report(providers: tuple[str, ...] = PROVIDERS, offline: bool = False,
                 home: Path | None = None, now: int | None = None,
                 codex_command: list[str] | None = None) -> dict:
    home = home or forja_home()
    cfg = load_config(home)
    now = int(now if now is not None else time.time())
    entries = []
    for provider in providers:
        if provider == "codex":
            obs = collect_codex(home, cfg, offline=offline, now=now, command=codex_command)
        else:
            obs = collect_claude(home)
        reserve = float(cfg["reserve_percent"].get(provider, 0))
        entries.append(evaluate(obs, now, cfg["stale_after_minutes"], reserve))
    return {"schema": SCHEMA, "generated_at": iso(now),
            "stale_after_minutes": cfg["stale_after_minutes"], "providers": entries}
