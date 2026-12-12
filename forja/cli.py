"""Command line interface for quota, statusline and mission."""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime

from forja import __version__
from forja.adopt import register_adopt
from forja.change.cli import register_change
from forja.mission.cli import register_mission
from forja.quota import claude_statusline, doctor, service
from forja.quota.config import ConfigError, claude_settings_path, forja_home
from forja.quota.model import EXIT_UNKNOWN, check

AVAILABILITY_ES = {"available": "DISPONIBLE", "reserve": "SOLO RESERVA QA",
                   "exhausted": "AGOTADA", "unknown": "DESCONOCIDA"}
FRESHNESS_ES = {"fresh": "reciente", "stale": "ANTIGUO", "unknown": "inexistente"}


def _local(iso_text: str | None, fmt: str = "%d/%m %H:%M") -> str:
    if not iso_text:
        return "?"
    return datetime.fromisoformat(iso_text).astimezone().strftime(fmt)


def _age(seconds: int | None) -> str:
    if seconds is None:
        return "nunca"
    if seconds < 120:
        return f"hace {seconds} s"
    if seconds < 7200:
        return f"hace {seconds // 60} min"
    return f"hace {seconds // 3600} h {seconds % 3600 // 60} min"


def _print_provider(entry: dict) -> None:
    print(f"{entry['provider']:<7} {AVAILABILITY_ES[entry['availability']]} · dato "
          f"{FRESHNESS_ES[entry['freshness']]} ({_age(entry['age_seconds'])}) · fuente {entry['source']}")
    for w in entry["windows"]:
        label = w["label"]
        if entry["provider"] == "claude" and ":" in w["id"]:
            label = f"{label} {w['id'].split(':', 1)[1]}"  # model- or surface-specific limit
        if w["remaining_percent"] is None:
            why = "reinicio vencido sin observación posterior" if w["reset_passed"] else "sin dato"
            print(f"  {label:<5} restante DESCONOCIDO ({why}; último uso {w['used_percent']} %)")
        else:
            est = " (fecha estimada)" if w["observed_at_estimated"] else ""
            print(f"  {label:<5} {w['used_percent']:g} % usado · {w['remaining_percent']:g} % restante"
                  f" · reinicio {_local(w['resets_at'])}{est}")
    d = entry["details"]
    if entry["provider"] == "claude" and (d.get("model_id") or d.get("model_name")):
        ctx = d.get("context_used_percent")
        print(f"  modelo {d.get('model_name')} ({d.get('model_id')}) · razonamiento {d.get('effort') or '?'}"
              f" · contexto {'?' if ctx is None else f'{ctx:.0f} %'}")
    if entry["provider"] == "codex" and d.get("configured_model"):
        print(f"  config.toml: {d.get('configured_model')} / {d.get('configured_effort')}"
              f" · última sesión: {d.get('last_session_model')} / {d.get('last_session_effort')}")
    if entry["reserve_percent"]:
        print(f"  reserva QA {entry['reserve_percent']:g} %")
    for note in entry["notes"]:
        print(f"  nota: {note}")
    for err in entry["errors"]:
        print(f"  error: {err}")


def cmd_status(args: argparse.Namespace) -> int:
    report = service.build_report(offline=args.offline)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    print(f"FORJA quota · {_local(report['generated_at'], '%d/%m/%Y %H:%M')} · antiguo a partir de "
          f"{report['stale_after_minutes']:g} min")
    for entry in report["providers"]:
        _print_provider(entry)
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    report = service.build_report(providers=(args.provider,), offline=args.offline)
    entry = report["providers"][0]
    code, reason = check(entry, allow_reserve=args.qa)
    if args.json:
        print(json.dumps({"provider": args.provider, "exit_code": code, "reason": reason,
                          "report": entry}, indent=2, ensure_ascii=False))
    else:
        print(f"{args.provider}: {reason} (código {code})")
        _print_provider(entry)
    return code


def cmd_doctor(args: argparse.Namespace) -> int:
    checks = doctor.run_checks(offline=args.offline)
    if args.json:
        print(json.dumps(checks, indent=2, ensure_ascii=False))
    else:
        marks = {"ok": "OK  ", "warn": "AVISO", "fail": "FALLO"}
        for c in checks:
            print(f"[{marks[c['status']]}] {c['check']}: {c['detail']}")
            if c["action"]:
                print(f"        acción: {c['action']}")
    return 0 if all(c["status"] == "ok" for c in checks) else 1


def cmd_statusline(args: argparse.Namespace) -> int:
    action = args.action or "run"
    if action == "run":
        print(claude_statusline.run(sys.stdin.read(), forja_home()))
        return 0
    path = claude_settings_path()
    if action == "command":
        print(claude_statusline.statusline_command())
        return 0
    if action == "status":
        print(f"{claude_statusline.installed_state(path)} ({path})")
        return 0
    ok, message = (claude_statusline.install if action == "install" else claude_statusline.uninstall)(path)
    print(message)
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="forja", description="Caja de herramientas FORJA")
    parser.add_argument("--version", action="version", version=f"forja {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    quota = sub.add_parser("quota", help="cuota de Claude Code y Codex sin consumir inferencia")
    qsub = quota.add_subparsers(dest="quota_command", required=True)
    status = qsub.add_parser("status", help="estado de todos los proveedores")
    status.add_argument("--json", action="store_true")
    status.add_argument("--offline", action="store_true",
                        help="no lanzar consultas (Codex App Server, /usage de Claude Code)")
    status.set_defaults(func=cmd_status)
    chk = qsub.add_parser("check", help="¿puede aceptar trabajo? código 0 sí, 1 insuficiente, 2 desconocido")
    chk.add_argument("provider", choices=service.PROVIDERS)
    chk.add_argument("--qa", action="store_true", help="permitir el uso de la reserva de QA")
    chk.add_argument("--json", action="store_true")
    chk.add_argument("--offline", action="store_true")
    chk.set_defaults(func=cmd_check)
    doc = qsub.add_parser("doctor", help="diagnóstico del entorno")
    doc.add_argument("--json", action="store_true")
    doc.add_argument("--offline", action="store_true")
    doc.set_defaults(func=cmd_doctor)

    sl = sub.add_parser("statusline", help="integración con la statusLine de Claude Code")
    sl.add_argument("action", nargs="?", choices=["run", "install", "uninstall", "status", "command"],
                    help="run (por defecto, lo invoca Claude Code), install, uninstall, status, command")
    sl.set_defaults(func=cmd_statusline)
    register_mission(sub)
    register_change(sub)
    register_adopt(sub)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ConfigError as exc:
        print(f"forja: configuración inválida: {exc}", file=sys.stderr)
        return EXIT_UNKNOWN
