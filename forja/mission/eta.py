"""Estimación determinista del tiempo de finalización de una misión.

Usa solo lo que SQLite ya registra: duraciones de intentos cerrados, dependencias,
paralelismo, bloqueos con su observación de cuota y tareas manuales. Sin consultas de cuota,
sin modelos y sin predicción: devuelve intervalos y declara lo que no puede estimar.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from graphlib import TopologicalSorter
import json
from statistics import quantiles

SCHEMA = "forja.mission-eta/1"
_OPEN = ("pending", "ready", "running", "blocked")
_AGENT_EXECUTORS = ("codex", "claude")
WORK_CLASSES = ("motor", "ejecutores", "coordinador", "humano")
_CLASS_LABELS = {"motor": "motor", "ejecutores": "ejecutores automáticos",
                 "coordinador": "coordinador directo", "humano": "intervención humana"}


def work_class(executor, agent):
    """Clase de trabajo: motor (shell), ejecutores automáticos, coordinador directo o persona."""
    if executor == "shell":
        return "motor"
    if executor in _AGENT_EXECUTORS:
        return "ejecutores"
    return "coordinador" if agent in _AGENT_EXECUTORS else "humano"


def _stamp(value):
    if not isinstance(value, str):
        return None
    try:
        stamp = datetime.fromisoformat(value)
    except ValueError:
        return None
    return stamp if stamp.tzinfo is not None else None


def _object(raw):
    try:
        value = json.loads(raw) if raw else None
    except (ValueError, RecursionError):
        return {}
    return value if isinstance(value, dict) else {}


def _union(intervals):
    total, end = 0.0, None
    for start, finish in sorted(intervals):
        if end is None or start > end:
            total += (finish - start).total_seconds()
            end = finish
        elif finish > end:
            total += (finish - end).total_seconds()
            end = finish
    return total


def _range(samples):
    """Intervalo central de duraciones comparables: min–max con pocas muestras, p25–p75 con más."""
    if len(samples) < 4:
        return min(samples), max(samples)
    q = quantiles(samples, n=4, method="inclusive")
    return q[0], q[2]


def _quota_reset(data, now):
    """Instante en que vuelve a haber cuota según la observación del bloqueo, si consta."""
    decision = data.get("quota", data.get("details"))
    observation = decision.get("observation", decision) if isinstance(decision, dict) else {}
    windows = observation.get("windows") if isinstance(observation, dict) else None
    if not isinstance(windows, list):
        return None
    resets, lowest = [], None
    for window in windows:
        if not isinstance(window, dict):
            continue
        reset = _stamp(window.get("resets_at"))
        if reset is None or reset <= now:
            continue
        if window.get("state") in ("reserve", "exhausted"):
            resets.append(reset)
        remaining = window.get("remaining_percent")
        if type(remaining) in (int, float) and (lowest is None or remaining < lowest[0]):
            lowest = (remaining, reset)
    if resets:
        return max(resets)
    # Veto por una política de misión más estricta: la ventana más baja es la limitante.
    return lowest[1] if lowest else None


def human(seconds):
    if seconds is None:
        return "desconocido"
    minutes = int(round(seconds / 60))
    if minutes < 1:
        return "menos de 1 min"
    hours, minutes = divmod(minutes, 60)
    if hours >= 48:
        return f"{hours // 24} d {hours % 24} h"
    return f"{hours} h {minutes:02d} min" if hours else f"{minutes} min"


def estimate(conn, *, now=None):
    """Calcula progreso, tiempos e intervalo de ETA a partir de una instantánea de lectura."""
    now = now or datetime.now(timezone.utc)
    mission = conn.execute("SELECT max_parallel, paused FROM mission").fetchone()
    tasks = {row["id"]: dict(row) for row in conn.execute(
        "SELECT id, block_id, agent, executor, state, block_reason FROM task ORDER BY seq")}
    deps = {task_id: [] for task_id in tasks}
    for row in conn.execute("SELECT task_id, prerequisite_id FROM dependency"):
        deps[row["task_id"]].append(row["prerequisite_id"])
    attempts = conn.execute(
        """SELECT a.task_id, a.state, a.started_at, a.finished_at, t.executor, t.agent, t.block_id
           FROM attempt a JOIN task t ON t.id = a.task_id""").fetchall()
    first = conn.execute("SELECT MIN(at) FROM event").fetchone()[0]
    blocks = {}
    for row in conn.execute(
            "SELECT task_id, data_json FROM event WHERE kind = 'task_blocked' ORDER BY seq"):
        blocks[row["task_id"]] = _object(row["data_json"])
    quota_waits, waiting = [], {}
    for row in conn.execute(
            "SELECT at, kind, task_id, data_json FROM event "
            "WHERE task_id IS NOT NULL AND kind LIKE 'task\\_%' ESCAPE '\\' ORDER BY seq"):
        stamp = _stamp(row["at"])
        begun = waiting.pop(row["task_id"], None)
        if begun is not None and stamp is not None and stamp >= begun:
            quota_waits.append((begun, stamp))
        if row["kind"] == "task_blocked" and _object(row["data_json"]).get("block_reason") == "quota" \
                and stamp is not None:
            waiting[row["task_id"]] = stamp
    quota_waits.extend((begun, max(now, begun)) for begun in waiting.values())

    counted = [t for t in tasks.values() if t["state"] != "cancelled"]
    done = sum(t["state"] == "completed" for t in counted)
    started = _stamp(first)
    result = {
        "schema": SCHEMA,
        "progress_percent": round(100 * done / len(counted), 1) if counted else None,
        "completed": done, "total": len(counted),
        "elapsed_seconds": (now - started).total_seconds() if started else None,
        "effective_work_seconds": None, "remaining_work_seconds": None,
        "estimated_wait_seconds": None, "eta": None, "confidence": None,
        "available": False, "reasons": [],
        "work_by_class": None, "unmeasured_direct_work": [],
    }
    reasons = result["reasons"]

    intervals, samples, running = [], {}, {}
    by_class = {name: [] for name in WORK_CLASSES}
    for attempt in attempts:
        start, finish = _stamp(attempt["started_at"]), _stamp(attempt["finished_at"])
        if start is None:
            continue
        kind = work_class(attempt["executor"], attempt["agent"])
        if attempt["state"] == "running":
            running[attempt["task_id"]] = (now - start).total_seconds()
            intervals.append((start, max(now, start)))
            by_class[kind].append((start, max(now, start)))
            continue
        if finish is None or finish < start:
            continue
        if attempt["executor"] == "manual":
            # Un cierre manual sin `start` no tiene duración medida: no se infiere.
            if finish == start:
                result["unmeasured_direct_work"].append(attempt["task_id"])
            else:
                intervals.append((start, finish))
                by_class[kind].append((start, finish))
            continue
        intervals.append((start, finish))
        by_class[kind].append((start, finish))
        if attempt["state"] == "completed":
            seconds = (finish - start).total_seconds()
            samples.setdefault((attempt["executor"], attempt["block_id"]), []).append(seconds)
            samples.setdefault((attempt["executor"], None), []).append(seconds)
    # Trabajo manual iniciado con `start` y aún abierto: intervalo en curso hasta ahora.
    for row in conn.execute(
            "SELECT task_id, MAX(at) AS at FROM event WHERE kind = 'manual_started' GROUP BY task_id"):
        task = tasks.get(row["task_id"])
        start = _stamp(row["at"])
        if task is None or start is None or task["executor"] != "manual" or task["state"] not in _OPEN:
            continue
        intervals.append((start, max(now, start)))
        by_class[work_class(task["executor"], task["agent"])].append((start, max(now, start)))
    result["effective_work_seconds"] = _union(intervals)
    result["work_by_class"] = {name: _union(spans) for name, spans in by_class.items()}
    result["work_by_class"]["espera_cuota"] = _union(quota_waits)

    remaining = [t for t in tasks.values() if t["state"] in _OPEN]
    if not remaining:
        result.update(available=True, remaining_work_seconds=[0, 0], estimated_wait_seconds=[0, 0],
                      eta=[now.isoformat(), now.isoformat()], confidence="alta")
        reasons.append("Misión sin tareas abiertas")
        return result
    if mission["paused"]:
        reasons.append("Admisión en pausa: el ETA supone que se reanuda ahora")

    dead = {t["id"] for t in tasks.values() if t["state"] in ("failed", "cancelled")}
    stuck, changed = set(), True
    while changed:
        changed = False
        for task in remaining:
            if task["id"] not in stuck and any(d in dead or d in stuck for d in deps[task["id"]]):
                stuck.add(task["id"])
                changed = True
    if stuck:
        reasons.append("Sin camino de finalización (predecesora fallida o cancelada): "
                       + ", ".join(sorted(stuck)))
        reasons.append("Estimación no disponible hasta replanificar esas tareas")
        return result

    cost, sample_sizes, humans, unknown, waits = {}, [], [], [], []
    direct = []
    for task in remaining:
        if task["executor"] == "manual":
            (direct if task["agent"] in _AGENT_EXECUTORS else humans).append(task["id"])
            cost[task["id"]] = (0.0, 0.0)
            continue
        pool = samples.get((task["executor"], task["block_id"])) or samples.get((task["executor"], None))
        if not pool:
            unknown.append(task["id"])
            cost[task["id"]] = (0.0, 0.0)
            continue
        low, high = _range(pool)
        spent = running.get(task["id"], 0.0)
        cost[task["id"]] = (max(low - spent, 0.0), max(high - spent, 0.0))
        sample_sizes.append(len(pool))
        if task["state"] == "blocked":
            if task["block_reason"] == "quota":
                reset = _quota_reset(blocks.get(task["id"], {}), now)
                if reset is None:
                    reasons.append(f"{task['id']}: espera de cuota sin hora de renovación registrada")
                    waits.append(None)
                else:
                    waits.append((reset - now).total_seconds())
                    reasons.append(f"{task['id']}: espera de cuota hasta {reset.isoformat(timespec='minutes')}")
            else:
                reasons.append(f"{task['id']}: bloqueo {task['block_reason']} que requiere al operador")
                waits.append(None)

    if direct:
        reasons.append("Trabajo directo del coordinador pendiente, sin duración estimable: "
                       + ", ".join(direct))
    if humans:
        reasons.append("Intervención humana pendiente, sin duración estimable: " + ", ".join(humans))
    if unknown:
        reasons.append("Sin histórico comparable: " + ", ".join(unknown))
    if len(unknown) * 2 > len(remaining) - len(humans) - len(direct) or not sample_sizes:
        reasons.append("Estimación no disponible: faltan duraciones comparables")
        return result

    open_ids = {t["id"] for t in remaining}
    graph = {task_id: [d for d in deps[task_id] if d in open_ids] for task_id in open_ids}
    path = {}
    for task_id in TopologicalSorter(graph).static_order():
        before = [path[d] for d in graph[task_id]]
        path[task_id] = tuple(
            cost[task_id][i] + max((p[i] for p in before), default=0.0) for i in (0, 1))
    critical = tuple(max(p[i] for p in path.values()) for i in (0, 1))
    work = tuple(sum(c[i] for c in cost.values()) for i in (0, 1))
    slots = mission["max_parallel"]
    # Cotas de planificación en lista: max(camino crítico, trabajo/P) ≤ T ≤ trabajo/P + camino crítico.
    low = max(critical[0], work[0] / slots)
    high = min(work[1], work[1] / slots + critical[1])
    wait = (0.0, 0.0)
    if waits and None not in waits:
        longest = max(waits)
        wait = (max(longest - low, 0.0), longest)
    result.update(
        remaining_work_seconds=[round(low), round(high)],
        estimated_wait_seconds=None if None in waits else [round(wait[0]), round(wait[1])],
        eta=[(now + timedelta(seconds=low + wait[0])).isoformat(timespec="seconds"),
             (now + timedelta(seconds=high + wait[1])).isoformat(timespec="seconds")],
        available=True,
    )
    reasons.append(f"Camino crítico {human(critical[0])}–{human(critical[1])} con {slots} plaza(s);"
                   " supone plazas intercambiables (las raíces solapadas se ejecutan en serie)")
    if None in waits:
        reasons.append("El ETA excluye esperas sin fin conocido")
    if humans or direct:
        reasons.append("El ETA excluye el tiempo del trabajo manual (coordinador directo o persona)")
    manual = humans or direct
    minimum = min(sample_sizes)
    if minimum >= 5 and not (manual or unknown or None in waits):
        result["confidence"] = "alta"
    elif minimum >= 2 and not manual and None not in waits:
        result["confidence"] = "media"
    else:
        result["confidence"] = "baja"
    return result


def lines(eta):
    """Resumen legible para status e informes."""
    def span(values):
        if not values:
            return "no disponible"
        low, high = values
        return human(low) if human(low) == human(high) else f"{human(low)} – {human(high)}"

    progress = eta.get("progress_percent")
    out = [
        f"Progreso {progress if progress is not None else 'desconocido'} % "
        f"({eta['completed']}/{eta['total']} tareas) · transcurrido {human(eta['elapsed_seconds'])}"
        f" · trabajo efectivo {human(eta['effective_work_seconds'])}",
    ]
    if eta["available"]:
        start, end = (datetime.fromisoformat(value).astimezone() for value in eta["eta"])
        when = start.strftime("%d/%m %H:%M")
        if end.strftime("%d/%m %H:%M") != when:
            when += " – " + end.strftime("%d/%m %H:%M")
        out.append(
            f"Trabajo restante {span(eta['remaining_work_seconds'])} · espera "
            f"{span(eta['estimated_wait_seconds'])} · ETA {when} · confianza {eta['confidence']}")
    else:
        out.append("ETA todavía no disponible")
    by_class = eta.get("work_by_class")
    if by_class:
        out.append("Trabajo por clase · " + " · ".join(
            f"{_CLASS_LABELS[name]} {human(by_class[name])}" for name in WORK_CLASSES)
            + f" · espera de cuota {human(by_class['espera_cuota'])}")
    if eta.get("unmeasured_direct_work"):
        out.append("  · Sin duración medida (cerradas sin start): "
                   + ", ".join(eta["unmeasured_direct_work"]))
    out.extend(f"  · {reason}" for reason in eta["reasons"])
    return out
