"""Vista Markdown de una instantánea operativa de FORJA."""

from collections import defaultdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import string
import tempfile
import unicodedata

from . import MissionError, eta
from .db import _outside_git, local_path, private_directory, read_mission
from .evidence import evidence_issue


_UNKNOWN = "desconocido"
_REDACTED = "[redactado]"
_MD = str.maketrans({char: f"&#{ord(char)};" for char in string.punctuation if char not in ".-/:="})


def _literal(value):
    if value is None:
        return _UNKNOWN
    text = "".join(
        " " if unicodedata.category(char)[0] in "CZ" else char
        for char in str(value)
    )
    return text.translate(_MD)


def _code(value):
    if value is None:
        return _UNKNOWN
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:/-]{0,79}", value):
        return _REDACTED
    return _literal(value)


def _relative(value):
    path = PureWindowsPath(value)
    if path.anchor or ".." in path.parts or not path.parts:
        return _REDACTED
    return _literal(value)


def _timestamp(value):
    if isinstance(value, str) and len(value) <= 35:
        try:
            stamp = datetime.fromisoformat(value)
        except ValueError:
            pass
        else:
            if stamp.tzinfo is not None:
                return stamp.isoformat()
    return _UNKNOWN


def _object(raw):
    try:
        value = json.loads(raw) if raw is not None else None
    except (ValueError, RecursionError):
        return {}
    return value if isinstance(value, dict) else {}


def _count(value):
    return value if type(value) is int and value >= 0 else None


def _tokens(raw):
    usage = _object(raw)
    if usage.get("source") == "claude-print-json":
        fields = {
            "entrada": "input_tokens",
            "creación de caché": "cache_creation_input_tokens",
            "lectura de caché": "cache_read_input_tokens",
            "salida": "output_tokens",
        }
        values = ", ".join(f"{label} {_literal(_count(usage.get(key)))}" for label, key in fields.items())
        cost = usage.get("estimated_cost_usd")
        cost = f"{cost:.4f}" if type(cost) in (int, float) else _UNKNOWN
        return (f"Tokens · {values} · coste estimado de lista {cost} USD (no es un cargo con"
                f" suscripción) · OAuth {_literal(usage.get('oauth_credential'))}"
                f" · fuente {_code(usage.get('source'))}")
    fields = {
        "entrada": "input_tokens",
        "entrada en caché": "cached_input_tokens",
        "salida": "output_tokens",
        "razonamiento": "reasoning_output_tokens",
    }
    counts = {label: _count(usage.get(key)) for label, key in fields.items()}
    cached = counts["entrada en caché"]
    total = counts["entrada"]
    if cached is not None and total is not None and cached > total:
        counts["entrada en caché"] = None
    values = ", ".join(f"{label} {_literal(value)}" for label, value in counts.items())
    return f"Tokens · {values} · fuente {_code(usage.get('source'))}"


def _quota(decision):
    if not isinstance(decision, dict) or not decision:
        return [f"Cuota registrada · {_UNKNOWN}"]
    observed = decision.get("observation", decision)
    if not isinstance(observed, dict):
        observed = {}
    code = decision.get("code")
    verdict = {0: "0 disponible", 1: "1 insuficiente", 2: "2 desconocido"}
    lines = [
        "Cuota registrada · instantánea histórica"
        f" · veredicto {verdict.get(code, _UNKNOWN) if type(code) is int else _UNKNOWN}"
        f" · proveedor {_code(observed.get('provider'))} · fuente {_code(observed.get('source'))}"
        f" · observación {_timestamp(observed.get('observed_at'))}"
        f" · frescura registrada {_code(observed.get('freshness'))}"
    ]
    windows = observed.get("windows")
    if isinstance(windows, list):
        for window in windows:
            if not isinstance(window, dict):
                continue
            remaining = window.get("remaining_percent")
            if type(remaining) not in (int, float) or not 0 <= remaining <= 100:
                quota = _UNKNOWN
            else:
                quota = f"{remaining:g} %"
            lines.append(
                f"Ventana {_code(window.get('id'))} · restante {quota}"
                f" · duración {_literal(_count(window.get('duration_minutes')))} min"
                f" · observación {_timestamp(window.get('observed_at'))}"
                f" · reinicio {_timestamp(window.get('resets_at'))}"
                f" · estado registrado {_code(window.get('state'))}"
            )
    return lines


def _evidence_line(mission, task, row):
    issue = evidence_issue(mission, task, row, declared_only=False)
    status = "vigente al consultar" if issue is None else f"obsoleta ({_code(issue)})"
    return (
        f"Evidencia #{row['id']} · {_relative(row['path'])} · tipo {_literal(row['kind'])}"
        f" · SHA-256 {_code(row['sha256'])} · base {_code(row['base_sha'])}"
        f" · autoridad {_literal(row['authority'])} · {status}"
    )


def _snapshot(conn):
    """Materializa la instantánea SQLite antes de comprobar archivos."""
    mission = read_mission(conn)
    tasks = conn.execute("SELECT id, block_id, base_sha, agent, executor, state, block_reason, config_json "
                         "FROM task ORDER BY seq").fetchall()
    events = conn.execute("SELECT seq, at, kind, task_id, attempt_id, data_json FROM event ORDER BY seq").fetchall()
    attempts, evidence, inputs, dependencies = (defaultdict(list) for _ in range(4))
    for row in conn.execute(
        """SELECT id, task_id, number, state, started_at, finished_at, exit_code, reason, usage_json, quota_json
           FROM attempt ORDER BY task_id, number"""
    ):
        attempts[row["task_id"]].append(row)
    for row in conn.execute("SELECT * FROM evidence ORDER BY id"):
        evidence[row["attempt_id"]].append(row)
    for row in conn.execute("SELECT attempt_id, evidence_id FROM attempt_input ORDER BY evidence_id"):
        inputs[row["attempt_id"]].append(str(row["evidence_id"]))
    for row in conn.execute(
        """SELECT d.task_id, p.id, p.state FROM dependency d JOIN task p ON p.id = d.prerequisite_id
           ORDER BY p.seq"""
    ):
        dependencies[row["task_id"]].append(f"{_literal(row['id'])} ({_code(row['state'])})")
    return mission, tasks, events, attempts, evidence, inputs, dependencies, eta.estimate(conn)


def render_report(snapshot, *, now=None):
    """Renderiza la instantánea con comprobaciones de archivos posteriores."""
    mission, tasks, events, attempts, evidence, inputs, dependencies, estimate = snapshot
    sequence = events[-1]["seq"] if events else 0
    date = (now or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat()
    handoff = Path(mission["handoff_path"]).relative_to(mission["project_root"]).as_posix()
    lines = [
        f"# Informe de misión {_literal(mission['id'])}", "",
        f"- Instantánea operativa · secuencia de eventos {sequence} · UTC {date}",
        f"- SHA base · {_code(mission['base_sha'])}",
        f"- Admisión · {'en pausa' if mission['paused'] else 'sin pausa'}",
        f"- Autoridad de alcance, autorizaciones, decisiones y reservas · «Misión activa» en {_literal(handoff)}",
        "", "## Progreso y ETA", "",
        *(f"- {line.strip().lstrip('· ')}" for line in eta.lines(estimate)),
        "", "## Tareas", "",
    ]
    for task in tasks:
        task_id = task["id"]
        lines.extend((
            f"### {_literal(task_id)} · {_code(task['state'])}", "",
            f"- Bloque {_literal(task['block_id'])} · base {_code(task['base_sha'])}"
            f" · agente {_code(task['agent'])} · ejecutor {_code(task['executor'])}",
        ))
        if task["block_reason"] is not None:
            lines.append(f"- Causa del bloqueo · {_code(task['block_reason'])}")
        if dependencies[task_id]:
            lines.append("- Predecesoras · " + ", ".join(dependencies[task_id]))
        for attempt in attempts[task_id]:
            ident = attempt["id"]
            lines.append(
                f"- Intento {attempt['number']} · {_literal(ident)} · {_code(attempt['state'])}"
                f" · inicio {_timestamp(attempt['started_at'])} · fin {_timestamp(attempt['finished_at'])}"
                f" · código de salida {_literal(attempt['exit_code'])}"
            )
            if attempt["reason"] is not None:
                lines.append(f"  - Detalle del intento · {_REDACTED}")
            lines.append("  - " + _tokens(attempt["usage_json"]))
            lines.extend("  - " + quota for quota in _quota(_object(attempt["quota_json"])))
            if inputs[ident]:
                lines.append("  - Evidencias de entrada · #" + ", #".join(inputs[ident]))
            lines.extend("  - " + _evidence_line(mission, task, ref) for ref in evidence[ident])
        lines.append("")

    lines.extend(("## Eventos", ""))
    for event in events:
        lines.append(
            f"- #{event['seq']} · {_timestamp(event['at'])} · {_code(event['kind'])}"
            f" · tarea {_literal(event['task_id'])} · intento {_literal(event['attempt_id'])}"
        )
        if event["kind"] == "task_blocked":
            data = _object(event["data_json"])
            lines.append(f"  - Causa · {_code(data.get('block_reason'))}")
            if data.get("block_reason") == "quota":
                lines.extend("  - " + quota for quota in _quota(data.get("quota", data.get("details"))))
    return "\n".join(lines) + "\n"


def _write_report(database_path, output, markdown, handoff_path):
    """Reemplaza un informe Markdown en el directorio privado de la base."""
    private = private_directory(Path(database_path))
    target = local_path(output, root=private)
    lexical = Path(output)
    if not lexical.is_absolute():
        lexical = private / lexical
    if target != lexical or target == private or target.suffix.lower() != ".md":
        raise MissionError("El informe requiere una ruta Markdown privada sin alias")
    if target == Path(handoff_path):
        raise MissionError("El informe no puede reemplazar el archivo de misión")
    _outside_git(target)
    try:
        info = target.lstat()
    except FileNotFoundError:
        pass
    else:
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise MissionError("El destino del informe debe ser un archivo regular sin enlaces")
    private.mkdir(mode=0o700, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=target.parent, prefix=".informe-", delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(markdown)
            stream.flush()
            os.fsync(stream.fileno())
        if private_directory(Path(database_path)) != private or local_path(target, root=private) != target:
            raise MissionError("El destino privado del informe cambió")
        os.replace(temporary, target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return target


def mission_report(store, *, output=None):
    """Obtiene el Markdown y, si se indicó destino, lo guarda en el área privada."""
    with store.read() as conn:
        handoff_path = read_mission(conn)["handoff_path"]
        snapshot = _snapshot(conn)
    markdown = render_report(snapshot)
    if output is not None:
        _write_report(store.path, output, markdown, handoff_path)
    return markdown
