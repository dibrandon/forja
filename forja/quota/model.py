"""Normalized quota contract shared by every provider, and its deterministic evaluation.

Rules that never bend:
- Unknown data stays unknown: a missing percentage is None, never 100 % available.
- A window whose reset time has passed without a later observation is NOT assumed restored.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

SCHEMA = "forja.quota/1"

FRESH, STALE, UNKNOWN = "fresh", "stale", "unknown"
AVAILABLE, RESERVE, EXHAUSTED = "available", "reserve", "exhausted"

EXIT_OK, EXIT_INSUFFICIENT, EXIT_UNKNOWN = 0, 1, 2


@dataclass
class Window:
    id: str
    used_percent: float | None
    resets_at: int | None = None  # epoch seconds
    duration_minutes: int | None = None
    limit_id: str | None = None
    observed_at: int | None = None  # epoch seconds of the server data, not of the local run
    estimated: bool = False  # observed_at is an approximation


@dataclass
class Observation:
    provider: str
    source: str
    observed_at: int | None
    windows: list[Window] = field(default_factory=list)
    blocked: bool | None = None  # provider says ordinary usage is not allowed
    plan: str | None = None
    details: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def label_for(window: Window) -> str:
    minutes = window.duration_minutes
    if minutes:
        if minutes % 1440 == 0:
            return f"{minutes // 1440}d"
        if minutes % 60 == 0:
            return f"{minutes // 60}h"
        return f"{minutes}m"
    return window.id


def iso(epoch: int | float | None) -> str | None:
    if epoch is None:
        return None
    return datetime.fromtimestamp(epoch, tz=timezone.utc).astimezone().isoformat(timespec="seconds")


def _window_report(w: Window, now: int, reserve: float) -> dict:
    observed = w.observed_at
    reset_passed = bool(w.resets_at is not None and w.resets_at <= now
                        and (observed is None or observed < w.resets_at))
    remaining = None
    if w.used_percent is not None and not reset_passed:
        remaining = round(max(0.0, 100.0 - float(w.used_percent)), 1)
    if remaining is None:
        state = UNKNOWN
    elif float(w.used_percent) >= 100:
        state = EXHAUSTED
    elif reserve > 0 and remaining <= reserve:
        state = RESERVE
    else:
        state = "ok"
    return {
        "id": w.id,
        "limit_id": w.limit_id,
        "label": label_for(w),
        "duration_minutes": w.duration_minutes,
        "used_percent": w.used_percent,
        "remaining_percent": remaining,
        "resets_at": iso(w.resets_at),
        "reset_passed": reset_passed,
        "observed_at": iso(observed),
        "observed_at_estimated": w.estimated,
        "state": state,
    }


def evaluate(obs: Observation, now: int, stale_after_minutes: float, reserve_percent: float) -> dict:
    """Turn an observation into the public contract (one provider entry)."""
    if obs.observed_at is None:
        freshness, age = UNKNOWN, None
    else:
        age = max(0, now - obs.observed_at)
        freshness = STALE if age > stale_after_minutes * 60 else FRESH

    windows = [_window_report(w, now, reserve_percent) for w in obs.windows]
    states = [w["state"] for w in windows]
    any_reset_passed = any(w["reset_passed"] for w in windows)

    if obs.blocked:
        availability = UNKNOWN if any_reset_passed else EXHAUSTED
    elif EXHAUSTED in states:
        availability = EXHAUSTED
    elif not windows or UNKNOWN in states:
        availability = UNKNOWN
    elif RESERVE in states:
        availability = RESERVE
    else:
        availability = AVAILABLE

    return {
        "provider": obs.provider,
        "source": obs.source,
        "observed_at": iso(obs.observed_at),
        "age_seconds": age,
        "freshness": freshness,
        "availability": availability,
        "reserve_percent": reserve_percent,
        "plan": obs.plan,
        "blocked": obs.blocked,
        "windows": windows,
        "details": obs.details,
        "notes": obs.notes,
        "errors": obs.errors,
    }


def check(report: dict, allow_reserve: bool = False) -> tuple[int, str]:
    """Decide whether new work can be accepted. Returns (exit code, reason)."""
    availability, freshness = report["availability"], report["freshness"]
    if availability == EXHAUSTED:
        return EXIT_INSUFFICIENT, "cuota agotada"
    if availability == UNKNOWN or freshness == UNKNOWN:
        return EXIT_UNKNOWN, "cuota desconocida: no se puede afirmar que haya disponibilidad"
    if freshness == STALE:
        return EXIT_UNKNOWN, "dato antiguo: renovar la observación antes de decidir"
    if availability == RESERVE:
        if allow_reserve:
            return EXIT_OK, "solo queda la reserva de QA; uso autorizado con --qa"
        return EXIT_INSUFFICIENT, f"solo queda la reserva de QA ({report['reserve_percent']:g} %)"
    return EXIT_OK, "cuota suficiente con datos recientes"
