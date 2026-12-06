"""Simulated Codex App Server for tests. Mode via FAKE_MODE; received methods logged to FAKE_LOG."""
import json
import os
import sys
import time

MODE = os.environ.get("FAKE_MODE", "ok")
LOG = os.environ.get("FAKE_LOG")

RESULT_OK = {
    "ordinaryUsageAllowed": True,
    "rateLimits": {"limitId": "codex", "primary": {"usedPercent": 20, "windowDurationMins": 300, "resetsAt": 2000000000}},
    "rateLimitsByLimitId": {
        "codex": {"limitId": "codex", "planType": "plus",
                  "primary": {"usedPercent": 20, "windowDurationMins": 300, "resetsAt": 2000000000},
                  "secondary": {"usedPercent": 40, "windowDurationMins": 10080, "resetsAt": 2000500000},
                  "credits": {"hasCredits": False, "unlimited": False, "balance": "0"}},
    },
}

if "--version" in sys.argv[1:]:
    if MODE == "hang":
        time.sleep(600)
    print("codex-cli 0.0.0-fake")
    sys.exit(0)

for line in sys.stdin:
    msg = json.loads(line)
    if LOG:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(msg.get("method", "") + "\n")
    if MODE == "silent":
        continue
    if MODE == "exit":
        sys.exit(3)
    if "id" not in msg:
        continue
    print(json.dumps({"method": "configWarning", "params": {"summary": "noise"}}), flush=True)
    print("not json at all", flush=True)
    if msg["method"] == "initialize":
        print(json.dumps({"id": msg["id"], "result": {"userAgent": "fake"}}), flush=True)
    elif MODE == "error":
        print(json.dumps({"id": msg["id"], "error": {"code": -32600, "message": "not logged in"}}), flush=True)
    else:
        print(json.dumps({"id": msg["id"], "result": RESULT_OK}), flush=True)
