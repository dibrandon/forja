"""Fallback and history source: rate_limits recorded in Codex session JSONL files.

Generalizes cuota-codex.sh (Reparto Bike 2): newest record per limit_id, any number of windows,
original timestamp preserved so old records are reported as old.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from forja.quota.model import Observation, Window


def _parse_ts(value: str | None) -> int | None:
    if not value:
        return None
    try:
        return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())
    except ValueError:
        return None


def session_files(codex_home: Path, max_files: int) -> list[Path]:
    root = codex_home / "sessions"
    if not root.is_dir():
        return []
    files = [p for p in root.rglob("*.jsonl") if p.is_file()]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return files[:max_files]


def latest_records(files: list[Path]) -> dict[str, tuple[int, dict]]:
    """Newest (timestamp, rate_limits) per limit_id across the given files."""
    found: dict[str, tuple[int, dict]] = {}
    for path in files:
        try:
            with path.open(encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if '"rate_limits"' not in line:
                        continue
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    payload = event.get("payload") if isinstance(event, dict) else None
                    if not isinstance(payload, dict):
                        continue
                    limits = payload.get("rate_limits")
                    ts = _parse_ts(event.get("timestamp"))
                    if not isinstance(limits, dict) or ts is None:
                        continue
                    limit_id = limits.get("limit_id") or "codex"
                    if limit_id not in found or ts >= found[limit_id][0]:
                        found[limit_id] = (ts, limits)
        except OSError:
            continue
    return found


def last_turn_context(files: list[Path]) -> dict:
    """Model and effort of the most recent local Codex turn (history, not current config)."""
    for path in files:
        result = None
        try:
            with path.open(encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if '"turn_context"' not in line:
                        continue
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    payload = event.get("payload") if isinstance(event, dict) else None
                    if isinstance(payload, dict) and event.get("type") == "turn_context":
                        result = {"model": payload.get("model"), "effort": payload.get("effort"),
                                  "at": event.get("timestamp")}
        except OSError:
            continue
        if result:
            return result
    return {}


def observation_from_files(files: list[Path]) -> Observation:
    records = latest_records(files)
    obs = Observation(provider="codex", source="codex-jsonl", observed_at=None)
    if not records:
        obs.notes.append("no hay registros rate_limits en las sesiones locales de Codex")
        return obs
    obs.observed_at = max(ts for ts, _ in records.values())
    for limit_id, (ts, limits) in sorted(records.items()):
        for key, value in limits.items():
            if isinstance(value, dict) and "used_percent" in value:
                obs.windows.append(Window(
                    id=f"{limit_id}:{key}", limit_id=limit_id,
                    used_percent=value.get("used_percent"),
                    resets_at=value.get("resets_at"),
                    duration_minutes=value.get("window_minutes"),
                    observed_at=ts))
        obs.plan = obs.plan or limits.get("plan_type")
        if limits.get("rate_limit_reached_type"):
            obs.blocked = True
            obs.notes.append(f"límite alcanzado en {limit_id}: {limits['rate_limit_reached_type']}")
    obs.notes.append("dato de la última sesión local de Codex, no de una consulta al servidor")
    return obs
