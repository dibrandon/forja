"""Collects observations from every source and builds the public quota contract."""

from __future__ import annotations

import os
import tempfile
import time
import tomllib
from dataclasses import asdict
from pathlib import Path

from forja.quota import claude_statusline, claude_usage, codex_appserver, codex_jsonl
from forja.quota.config import codex_home, forja_home, load_config
from forja.quota.model import SCHEMA, Observation, Window, evaluate, iso
from forja.quota.store import read_json, write_json_atomic

PROVIDERS = ("claude", "codex")
APPSERVER_CACHE = "codex-appserver.json"
USAGE_CACHE = "claude-usage.json"
USAGE_SCHEMA = "forja.claude-usage/1"
USAGE_CWD = "claude-usage-cwd"


def _codex_config_model(home: Path) -> dict:
    """Configured default model/effort in ~/.codex/config.toml (only these two keys are read)."""
    try:
        data = tomllib.loads((home / "config.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    return {"configured_model": data.get("model"),
            "configured_effort": data.get("model_reasoning_effort")}


def _writable(home: Path) -> bool:
    """True si se puede persistir la caché (falso, p. ej., en un sandbox de solo lectura)."""
    probe = None
    try:
        home.mkdir(parents=True, exist_ok=True)
        fd, probe = tempfile.mkstemp(prefix=".forja-probe-", dir=home)
        os.close(fd)
        target = probe + ".replaced"
        os.replace(probe, target)  # el sandbox de Codex permite crear pero no reemplazar
        probe = target
    except OSError:
        return False
    finally:
        if probe:
            try:
                os.unlink(probe)
            except OSError:
                pass
    return True


def _cache_observation(home: Path, obs: Observation) -> None:
    try:
        write_json_atomic(home / APPSERVER_CACHE, {"schema": "forja.codex-appserver/1", **asdict(obs)})
    except OSError:
        pass  # la observación en vivo sigue siendo válida; solo se pierde la copia de respaldo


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


def _observation_from_dict(data) -> Observation | None:
    try:
        data = dict(data)
        windows = [Window(**w) for w in data.pop("windows", [])]
        return Observation(**data, windows=windows)
    except (TypeError, ValueError):
        return None  # damaged cache: treated as no previous observation


def disable_claude_usage(home: Path, now: int, reason: str) -> Path:
    """Persist an inference detection: /usage will not run again until the file is removed."""
    path = home / USAGE_CACHE
    state = read_json(path) or {}
    if state.get("schema") != USAGE_SCHEMA:
        state = {"schema": USAGE_SCHEMA}
    state.update({"inference_detected_at": now, "last_error": reason})
    write_json_atomic(path, state)
    return path


def _query_claude_usage(home: Path, cfg: dict, now: int, command: list[str] | None,
                        offline: bool) -> tuple[Observation | None, list[str], list[str]]:
    """Run or reuse `/usage` according to the cache rules. Returns (observation, notes, errors)."""
    path = home / USAGE_CACHE
    state = read_json(path) or {}
    if state.get("schema") != USAGE_SCHEMA:
        state = {"schema": USAGE_SCHEMA}
    notes: list[str] = []
    errors: list[str] = []
    cached = _observation_from_dict(state["observation"]) if state.get("observation") else None
    if cached:
        cached.source = "claude-usage-cache"

    if state.get("inference_detected_at"):
        errors.append(f"fuente /usage desactivada: se detectaron indicios de inferencia el "
                      f"{iso(state['inference_detected_at'])}; revisar y borrar {path} para reactivarla")
        return cached, notes, errors
    last_attempt = state.get("last_attempt_at")
    if offline:
        notes.append("modo sin conexión: no se lanzó /usage")
        return cached, notes, errors
    if last_attempt is not None and now - last_attempt < cfg["claude_usage_min_interval_seconds"]:
        if state.get("last_error"):
            errors.append(f"último intento de /usage fallido ({iso(last_attempt)}): {state['last_error']}")
        notes.append("no se relanzó /usage: intervalo mínimo entre consultas "
                     f"({cfg['claude_usage_min_interval_seconds']:g} s)")
        return cached, notes, errors

    if not _writable(home):
        # Sin persistencia no se puede respetar el intervalo mínimo ni la desactivación por
        # inferencia (D-010): se usa la última observación guardada y no se lanza /usage.
        notes.append(f"caché de solo lectura ({home}): no se lanzó /usage; se usa la última observación")
        return cached, notes, errors

    state["last_attempt_at"] = now
    try:
        report, evidence = claude_usage.read_usage(home / USAGE_CWD, cfg["claude_usage_timeout_seconds"],
                                                   command)
        obs = claude_usage.observation_from_report(report, int(time.time()))
        obs.details["inference_evidence"] = evidence
        state["observation"] = asdict(obs)
        state["last_error"] = None
        write_json_atomic(path, state)
        return obs, notes, errors
    except claude_usage.InferenceDetected as exc:
        state["inference_detected_at"] = now
        state["last_error"] = str(exc)
        errors.append(f"{exc}; fuente /usage desactivada (borrar {path} para reactivarla)")
    except claude_usage.UsageError as exc:
        state["last_error"] = str(exc)
        errors.append(f"/usage: {exc}")
    write_json_atomic(path, state)
    return cached, notes, errors


def collect_claude(home: Path, cfg: dict | None = None, offline: bool = False, now: int | None = None,
                   command: list[str] | None = None) -> Observation:
    """/usage on demand, statusline as a complement, last valid observation as fallback."""
    cfg = cfg or load_config(home)
    now = int(now if now is not None else time.time())
    statusline = claude_statusline.observation(home)
    last_run = statusline.details.get("statusline_last_run_at")
    if last_run:
        statusline.details["statusline_last_run_at"] = iso(last_run)
    usage, notes, errors = _query_claude_usage(home, cfg, now, command, offline)
    candidates = [c for c in (usage, statusline) if c is not None and c.observed_at is not None]
    obs = max(candidates, key=lambda c: c.observed_at) if candidates else statusline
    if obs is usage and obs.source == "claude-usage-cache":
        obs.notes.append("última observación válida de /usage")
    obs.notes.extend(notes)
    obs.errors.extend(errors)
    return obs


def build_report(providers: tuple[str, ...] = PROVIDERS, offline: bool = False,
                 home: Path | None = None, now: int | None = None,
                 codex_command: list[str] | None = None,
                 claude_command: list[str] | None = None) -> dict:
    home = home or forja_home()
    cfg = load_config(home)
    now = int(now if now is not None else time.time())
    entries = []
    for provider in providers:
        if provider == "codex":
            obs = collect_codex(home, cfg, offline=offline, now=now, command=codex_command)
        else:
            obs = collect_claude(home, cfg, offline=offline, now=now, command=claude_command)
        reserve = float(cfg["reserve_percent"].get(provider, 0))
        entries.append(evaluate(obs, now, cfg["stale_after_minutes"], reserve))
    return {"schema": SCHEMA, "generated_at": iso(now),
            "stale_after_minutes": cfg["stale_after_minutes"], "providers": entries}
