"""Simulated Claude Code for tests. Mode via FAKE_CLAUDE_MODE; argv logged to FAKE_CLAUDE_LOG."""
import json
import os
import sys
import time

MODE = os.environ.get("FAKE_CLAUDE_MODE", "ok")
LOG = os.environ.get("FAKE_CLAUDE_LOG")

if LOG:
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd()}) + "\n")

if "--version" in sys.argv[1:]:
    print("9.9.9 (Claude Code)")
    sys.exit(0)

if MODE == "hang":
    time.sleep(600)

REPORT = {
    "session": {"total_cost_usd": 0, "total_api_duration_ms": 0, "total_duration_ms": 900,
                "total_lines_added": 0, "total_lines_removed": 0, "model_usage": {}},
    "rate_limits": {"limits": [
        {"kind": "session", "group": "session", "percent": 20,
         "resets_at": "2099-12-06T22:30:00.142281+00:00", "scope": None, "severity": "normal",
         "is_active": False},
        {"kind": "weekly_all", "group": "weekly", "percent": 45,
         "resets_at": "2099-12-12T02:00:00+00:00", "scope": None, "severity": "normal", "is_active": True},
        {"kind": "weekly_scoped", "group": "weekly", "percent": 61, "resets_at": None,
         "scope": {"model": {"display_name": "Opus"}}, "severity": "warning", "is_active": False},
    ], "extra_usage": {"is_enabled": False, "monthly_limit": None, "used_credits": None,
                       "utilization": None, "currency": None}},
}
model = "claude-opus-x" if MODE == "inference" else "<synthetic>"
assistant = {"type": "assistant", "message": {"model": model, "content": [{"type": "text", "text": "..."}]},
             "local_command_source": "<local-command-stdout>...</local-command-stdout>"}
if MODE != "no_report":
    assistant["usage_report"] = REPORT if MODE != "null_limits" else {**REPORT, "rate_limits": None}
result = {"type": "result", "subtype": "success", "is_error": False,
          "num_turns": 1 if MODE == "inference" else 0,
          "duration_api_ms": 5000 if MODE == "inference" else 0,
          "total_cost_usd": 0.02 if MODE == "inference" else 0}
for msg in ({"type": "system", "subtype": "init", "slash_commands": ["usage"]}, assistant, result):
    print(json.dumps(msg))
