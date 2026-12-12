"""Admisión por proveedor a partir del contrato público de Quota Monitor."""

from datetime import datetime
from math import isfinite
import re
import time

from forja.quota import model, service


_OBSERVATION_FIELDS = ("source", "observed_at", "freshness", "availability", "reserve_percent")
_WINDOW_FIELDS = (
    "id", "limit_id", "duration_minutes", "remaining_percent", "observed_at",
    "observed_at_estimated", "resets_at", "reset_passed", "state",
)


def _number(value):
    return type(value) is int or (type(value) is float and isfinite(value))


def _percent(value):
    return _number(value) and 0 <= value <= 100


def _metadata(record, fields):
    result = {}
    for key in fields:
        value = record.get(key)
        result[key] = value if type(value) in (str, bool) or _number(value) else None
    return result


def _epoch(value):
    if isinstance(value, str):
        try:
            stamp = datetime.fromisoformat(value)
            if stamp.tzinfo is not None:
                return stamp.timestamp()
        except (ValueError, OverflowError, OSError):
            pass
    return None


def _policy(policy, provider):
    if not isinstance(policy, dict) or set(policy).difference(service.PROVIDERS):
        raise ValueError("política de cuota de misión inválida")
    rules = policy.get(provider, {})
    if not isinstance(rules, dict) or set(rules).difference({
        "stale_after_minutes", "min_remaining_by_window", "min_remaining_by_duration", "weekly",
        "reserve_percent", "reserve_priority",
    }):
        raise ValueError("política de cuota del proveedor inválida")
    age = rules.get("stale_after_minutes")
    if "stale_after_minutes" in rules and (not _number(age) or age <= 0):
        raise ValueError("stale_after_minutes debe ser positivo")
    by_id = rules.get("min_remaining_by_window", {})
    by_duration = rules.get("min_remaining_by_duration", {})
    for limits in (by_id, by_duration):
        if not isinstance(limits, dict) or any(
            not isinstance(key, str) or not key.strip() or not _percent(value)
            for key, value in limits.items()
        ):
            raise ValueError("mínimos de cuota inválidos")
    if any(not re.fullmatch(r"[1-9][0-9]*", key) for key in by_duration):
        raise ValueError("las duraciones de cuota deben expresarse en minutos enteros positivos")
    if "weekly" in rules:
        weekly = rules["weekly"]
        if not _percent(weekly):
            raise ValueError("el mínimo semanal de cuota es inválido")
        by_duration = by_duration | {"10080": max(weekly, by_duration.get("10080", 0))}
    reserve = rules.get("reserve_percent")
    if "reserve_percent" in rules and not _percent(reserve):
        raise ValueError("reserve_percent debe ser un porcentaje entre 0 y 100")
    priority = rules.get("reserve_priority")
    if "reserve_priority" in rules and type(priority) is not int:
        raise ValueError("reserve_priority debe ser un entero")
    return age, by_id, by_duration, reserve, priority


def validate_policy(policy):
    """Comprueba las reglas de todos los proveedores sin consultar sus cuotas."""
    for provider in service.PROVIDERS:
        _policy(policy, provider)


def _window_problem(window, now, max_age):
    observed = _epoch(window.get("observed_at"))
    reset_text = window.get("resets_at")
    reset = _epoch(reset_text)
    if window.get("reset_passed") is True or (reset is not None and reset <= now):
        return "reinicio vencido sin observación vigente"
    if observed is None or observed > now or (reset_text is not None and reset is None):
        return "fecha de ventana desconocida o inválida"
    if now - observed > max_age * 60:
        return "dato antiguo en la ventana"
    if not _percent(window.get("remaining_percent")):
        return "porcentaje restante desconocido"
    return None


def _minimums(windows, by_id, by_duration):
    by_minutes = {}
    for window in windows.values():
        minutes = window.get("duration_minutes")
        if type(minutes) is int and minutes > 0:
            by_minutes.setdefault(str(minutes), []).append(window)
    required = [(key, [windows[key]] if key in windows else [], minimum)
                for key, minimum in by_id.items()]
    required += [(f"{key} min", by_minutes.get(key, []), minimum)
                 for key, minimum in by_duration.items()]
    for key, matching, _ in required:
        if not matching:
            return model.EXIT_UNKNOWN, f"ventana exigida ausente: {key}"
    for _, matching, minimum in required:
        for window in matching:
            if window["remaining_percent"] < minimum:
                return model.EXIT_INSUFFICIENT, f"{window['id']}: mínimo de misión {minimum:g} % restante"
    return None


def _reserve_check(entry, windows, reserve, may_use_reserve):
    """Aplica la reserva de la misión en lugar de la general de Quota Monitor."""
    if entry.get("availability") == model.EXHAUSTED:
        return model.EXIT_INSUFFICIENT, "cuota agotada"
    if may_use_reserve or not reserve:
        return model.EXIT_OK, "cuota suficiente con datos recientes"
    for key, window in windows.items():
        if window["remaining_percent"] <= reserve:
            return model.EXIT_INSUFFICIENT, f"{key}: solo queda la reserva de la misión ({reserve:g} %)"
    return model.EXIT_OK, "cuota suficiente con datos recientes"


def _decide(report, entry, rules, now, priority=0):
    if entry.get("errors"):
        return model.EXIT_UNKNOWN, "error al observar la cuota"
    max_age, by_id, by_duration, reserve, reserve_priority = rules
    monitor_age = report.get("stale_after_minutes")
    source = entry.get("source")
    if (not _number(monitor_age) or monitor_age <= 0
            or not isinstance(source, str) or not source.strip()):
        return model.EXIT_UNKNOWN, "contrato de observación de cuota inválido"
    freshness, availability = entry.get("freshness"), entry.get("availability")
    if (freshness not in (model.FRESH, model.STALE, model.UNKNOWN)
            or availability not in (model.AVAILABLE, model.RESERVE, model.EXHAUSTED, model.UNKNOWN)
            or not _percent(entry.get("reserve_percent"))):
        return model.EXIT_UNKNOWN, "veredicto de Quota Monitor inválido"
    max_age = monitor_age if max_age is None else min(max_age, monitor_age)
    observed = _epoch(entry.get("observed_at"))
    if observed is None or observed > now or freshness == model.UNKNOWN:
        return model.EXIT_UNKNOWN, "fecha de observación desconocida o inválida"
    if freshness == model.STALE or now - observed > max_age * 60:
        return model.EXIT_UNKNOWN, "dato antiguo: renovar la observación antes de decidir"

    raw_windows = entry.get("windows")
    if not isinstance(raw_windows, list):
        return model.EXIT_UNKNOWN, "ventanas de cuota inválidas"
    windows = {}
    for window in raw_windows:
        key = window.get("id") if isinstance(window, dict) else None
        if not isinstance(key, str) or not key.strip() or key in windows:
            return model.EXIT_UNKNOWN, "identificador de ventana inválido o repetido"
        issue = _window_problem(window, now, max_age)
        if issue:
            return model.EXIT_UNKNOWN, f"{key}: {issue}"
        windows[key] = window

    if not windows:
        return model.EXIT_UNKNOWN, "no hay ventanas de cuota observadas"
    # La prioridad autorizada en la política de la misión puede usar la reserva.
    may_use_reserve = reserve_priority is not None and priority >= reserve_priority
    if reserve is None and not may_use_reserve:
        base = model.check(entry, allow_reserve=False)
    else:
        base = _reserve_check(entry, windows, reserve, may_use_reserve)
    if base[0] != model.EXIT_OK:
        return base
    return _minimums(windows, by_id, by_duration) or base


def admit(provider, policy, *, offline=False, now=None, priority=0):
    """Devuelve code, reason y observation aptos para persistir antes del claim.

    La política se agrupa por proveedor. Los mínimos de porcentaje restante se
    indican por ID de ventana o por duración en minutos (clave JSON de texto).
    """
    decision = {"code": model.EXIT_UNKNOWN, "observation": {"provider": provider}}
    if provider not in service.PROVIDERS:
        return decision | {"reason": "proveedor de cuota desconocido"}
    try:
        rules = _policy(policy, provider)
    except ValueError as exc:
        return decision | {"reason": str(exc)}
    try:
        report = service.build_report(providers=(provider,), offline=offline, now=now)
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        return decision | {"reason": "falló la consulta a Quota Monitor"}
    entries = report.get("providers") if isinstance(report, dict) else None
    if (not isinstance(entries, list) or len(entries) != 1
            or report.get("schema") != model.SCHEMA
            or not isinstance(entries[0], dict) or entries[0].get("provider") != provider):
        return decision | {"reason": "respuesta de Quota Monitor inválida"}
    entry = entries[0]
    observation = decision["observation"]
    observation.update(_metadata(entry, _OBSERVATION_FIELDS))
    observation.update(_metadata(report, ("generated_at",)))
    windows = entry.get("windows")
    if isinstance(windows, list):
        observation["windows"] = [
            _metadata(window, _WINDOW_FIELDS)
            for window in windows if isinstance(window, dict)
        ]
    code, reason = _decide(report, entry, rules, time.time() if now is None else now, priority)
    return decision | {"code": code, "reason": reason}
