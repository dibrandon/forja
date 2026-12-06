"""Claude Code plan quota through the local `/usage` command in non-interactive mode.

Claude Code documents `/usage` (plan usage limits) and, for non-interactive clients, a structured
twin `usage_report` attached to the synthetic assistant message that delivers a local command's
output (Agent SDK, `SDKUsageReport`, experimental). `/usage` is a local command: it bypasses the
query loop and does not start an inference. FORJA:

- runs a fixed argument list without a shell (Git Bash rewrites a bare `/usage` argument into a
  Windows path, which turns it into an ordinary prompt and starts an inference);
- isolates the process: empty working directory, no tools, no plugins, no MCP, no persisted session;
- reads only the structured `usage_report`, never the terminal text;
- refuses any reply with signs of inference and reports it, so the caller can disable the source.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from forja.quota.codex_appserver import _kill_tree
from forja.quota.model import Observation, Window

PROMPT = "/usage"
ARGS = ("-p", PROMPT, "--output-format", "stream-json", "--verbose", "--safe-mode",
        "--strict-mcp-config", "--no-session-persistence", "--tools", "",
        "--permission-prompts", "none")
SYNTHETIC_MODEL = "<synthetic>"
GROUP_DURATIONS = {"session": 300, "weekly": 10080}
EXTENSION_DIRS = (".vscode", ".vscode-insiders")


class UsageError(RuntimeError):
    pass


class InferenceDetected(UsageError):
    """The reply shows signs of a model turn: the source must not run again by itself."""


def _version_key(path: Path) -> tuple:
    match = re.search(r"claude-code-(\d+)\.(\d+)\.(\d+)", str(path))
    return tuple(int(x) for x in match.groups()) if match else (0, 0, 0)


def find_executable() -> str | None:
    env = os.environ.get("FORJA_CLAUDE_BIN")
    if env:
        return env
    found = shutil.which("claude")
    if found:
        return found
    exe = "claude.exe" if os.name == "nt" else "claude"
    local = Path.home() / ".local" / "bin" / exe
    if local.is_file():
        return str(local)
    candidates = []
    for base in EXTENSION_DIRS:
        candidates.extend((Path.home() / base / "extensions").glob(
            f"anthropic.claude-code-*/resources/native-binary/{exe}"))
    candidates = [c for c in candidates if c.is_file()]
    return str(max(candidates, key=_version_key)) if candidates else None


def command(exe: str | None = None) -> list[str]:
    exe = exe or find_executable()
    if not exe:
        raise UsageError("no se encuentra el ejecutable de Claude Code (PATH, ~/.local/bin, extensión de "
                         "VS Code); definir FORJA_CLAUDE_BIN")
    return [exe, *ARGS]


def _run(cmd: list[str], timeout: float, cwd: Path) -> subprocess.CompletedProcess:
    """Run without a shell, stdin closed; on timeout the whole process tree is killed."""
    cwd.mkdir(parents=True, exist_ok=True)
    try:
        proc = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    except OSError as exc:
        raise UsageError(f"no se pudo iniciar Claude Code: {exc}") from exc
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        _kill_tree(proc)
        proc.communicate(timeout=5)
        raise UsageError("tiempo límite agotado esperando a `claude -p /usage`") from exc
    return subprocess.CompletedProcess(cmd, proc.returncode, out, err)


def claude_version(exe: str | None = None, timeout: float = 30) -> str:
    exe = exe or command()[0]
    proc = _run([exe, "--version"], timeout, Path.cwd())
    if proc.returncode != 0:
        raise UsageError((proc.stderr or proc.stdout).strip() or f"claude --version terminó con {proc.returncode}")
    return proc.stdout.strip()


def parse_stream(text: str) -> tuple[dict, dict]:
    """Return (usage_report, evidence) from stream-json output. Raises on inference or missing data."""
    report, assistant_models, result = None, [], None
    for line in text.splitlines():
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(msg, dict):
            continue
        if msg.get("type") == "assistant":
            message = msg.get("message") if isinstance(msg.get("message"), dict) else {}
            assistant_models.append(message.get("model"))
            if isinstance(msg.get("usage_report"), dict):
                report = msg["usage_report"]
        elif msg.get("type") == "result":
            result = msg
    if result is None:
        raise UsageError("Claude Code terminó sin mensaje de resultado")
    evidence = {"assistant_models": assistant_models, "num_turns": result.get("num_turns"),
                "duration_api_ms": result.get("duration_api_ms"),
                "total_cost_usd": result.get("total_cost_usd")}
    if (any(m != SYNTHETIC_MODEL for m in assistant_models) or result.get("num_turns")
            or result.get("duration_api_ms") or result.get("total_cost_usd")):
        raise InferenceDetected(f"indicios de inferencia en la respuesta a /usage: {json.dumps(evidence)}")
    if result.get("is_error"):
        raise UsageError(f"Claude Code devolvió un error: {str(result.get('result'))[:300]}")
    if report is None:
        raise UsageError("la respuesta no incluye usage_report (versión de Claude Code antigua, "
                         "autenticación sin plan de claude.ai o facturación por uso)")
    limits = (report.get("rate_limits") or {}).get("limits")
    if limits is None:
        raise UsageError("Claude Code no pudo obtener los límites del plan (rate_limits nulo)")
    return report, evidence


def read_usage(cwd: Path, timeout: float = 30, cmd: list[str] | None = None) -> tuple[dict, dict]:
    proc = _run(cmd or command(), timeout, cwd)
    try:
        return parse_stream(proc.stdout)
    except InferenceDetected:
        raise
    except UsageError as exc:
        if proc.returncode != 0:
            tail = (proc.stderr or "").strip()[-300:]
            raise UsageError(f"{exc}; código {proc.returncode}. {tail}".strip()) from exc
        raise


def _epoch(iso_text: str | None) -> int | None:
    if not iso_text:
        return None
    try:
        return int(datetime.fromisoformat(str(iso_text).replace("Z", "+00:00")).timestamp())
    except ValueError:
        return None


def _scope_label(scope) -> str | None:
    if not isinstance(scope, dict):
        return None
    for key in ("model", "surface"):
        value = scope.get(key)
        if isinstance(value, dict) and value.get("display_name"):
            return f"{key}={value['display_name']}"
    return "scoped"


def observation_from_report(report: dict, observed_at: int) -> Observation:
    """One window per server row, in the server's order; unscoped rows are account-wide limits."""
    obs = Observation(provider="claude", source="claude-usage", observed_at=observed_at)
    limits = (report.get("rate_limits") or {}).get("limits") or []
    for row in limits:
        if not isinstance(row, dict) or row.get("kind") is None:
            continue
        label = _scope_label(row.get("scope"))
        obs.windows.append(Window(
            id=f"{row['kind']}:{label}" if label else str(row["kind"]), limit_id=str(row["kind"]),
            used_percent=row.get("percent"), resets_at=_epoch(row.get("resets_at")),
            duration_minutes=GROUP_DURATIONS.get(row.get("group")), observed_at=observed_at))
    obs.details["usage_limits"] = [
        {k: row.get(k) for k in ("kind", "group", "percent", "resets_at", "scope", "severity", "is_active")}
        for row in limits if isinstance(row, dict)]
    extra = (report.get("rate_limits") or {}).get("extra_usage")
    if isinstance(extra, dict):
        obs.details["extra_usage_enabled"] = extra.get("is_enabled")
    if not obs.windows:
        obs.notes.append("el servidor no informó ningún límite del plan")
    if any(":" in w.id for w in obs.windows):
        obs.notes.append("hay límites específicos de modelo o superficie además de los generales")
    return obs
