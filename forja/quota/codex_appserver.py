"""Codex App Server client restricted to the official account quota read.

Protocol: JSON-RPC messages over stdio, one JSON object per line (Codex CLI 0.166.0).
Only three methods may ever be sent; anything that could start a thread or a turn is refused.
"""

from __future__ import annotations

import json
import os
import queue
import shutil
import subprocess
import threading
import time

from forja import __version__
from forja.quota.model import Observation, Window

ALLOWED_METHODS = frozenset({"initialize", "initialized", "account/rateLimits/read"})


class AppServerError(RuntimeError):
    pass


def default_command() -> list[str]:
    exe = os.environ.get("FORJA_CODEX_BIN") or shutil.which("codex")
    if not exe:
        raise AppServerError("no se encuentra el ejecutable 'codex' en PATH")
    return [exe, "app-server"]


def _kill_tree(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        proc.kill()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass


def codex_version(timeout: float = 20) -> str:
    """`codex --version` with stdin closed; on timeout the whole process tree is killed.

    subprocess.run(timeout=...) only kills the direct child: with the npm .CMD shim a surviving
    grandchild keeps the pipes open and the call never returns on Windows.
    """
    exe = default_command()[0]
    proc = subprocess.Popen([exe, "--version"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        _kill_tree(proc)
        proc.communicate(timeout=5)
        raise AppServerError("`codex --version` no respondió a tiempo") from exc
    if proc.returncode != 0:
        raise AppServerError((err or out).strip() or f"codex --version terminó con {proc.returncode}")
    return out.strip()


class _Session:
    def __init__(self, command: list[str]):
        self.proc = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace", bufsize=1)
        self.lines: queue.Queue[str | None] = queue.Queue()
        self.stderr: list[str] = []
        self.threads = [threading.Thread(target=self._pump_stdout, daemon=True),
                        threading.Thread(target=lambda: self.stderr.extend(self.proc.stderr), daemon=True)]
        for thread in self.threads:
            thread.start()

    def _pump_stdout(self) -> None:
        for line in self.proc.stdout:
            self.lines.put(line)
        self.lines.put(None)

    def send(self, message: dict) -> None:
        method = message.get("method")
        if method not in ALLOWED_METHODS:
            raise AppServerError(f"método no permitido por FORJA: {method!r}")
        self.proc.stdin.write(json.dumps(message) + "\n")
        self.proc.stdin.flush()

    def wait_for(self, request_id: int, deadline: float) -> dict:
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise AppServerError("tiempo límite agotado esperando a Codex App Server")
            try:
                line = self.lines.get(timeout=min(remaining, 0.5))
            except queue.Empty:
                continue
            if line is None:
                tail = "".join(self.stderr)[-300:].strip()
                raise AppServerError(f"Codex App Server terminó sin responder. {tail}".strip())
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(message, dict) and message.get("id") == request_id:
                if "error" in message:
                    raise AppServerError(f"error de App Server: {message['error']}")
                return message.get("result") or {}

    def close(self, force: bool = False) -> None:
        """Close stdin (the server exits on EOF), kill the process tree if needed, release pipes."""
        try:
            self.proc.stdin.close()
        except OSError:
            pass
        if force:
            _kill_tree(self.proc)
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            _kill_tree(self.proc)
        for thread in self.threads:
            thread.join(timeout=2)
        for stream in (self.proc.stdout, self.proc.stderr):
            try:
                stream.close()
            except OSError:
                pass


def read_rate_limits(command: list[str] | None = None, timeout: float = 20) -> dict:
    """Run initialize + account/rateLimits/read and return the raw result."""
    deadline = time.monotonic() + timeout
    try:
        session = _Session(command or default_command())
    except OSError as exc:
        raise AppServerError(f"no se pudo iniciar Codex App Server: {exc}") from exc
    try:
        session.send({"id": 1, "method": "initialize", "params": {"clientInfo": {
            "name": "forja_quota", "title": "FORJA Quota Monitor", "version": __version__}}})
        session.wait_for(1, deadline)
        session.send({"method": "initialized"})
        session.send({"id": 2, "method": "account/rateLimits/read",
                      "params": {"excludeResetCreditDetails": True}})
        return session.wait_for(2, deadline)
    except (OSError, ValueError) as exc:
        raise AppServerError(f"fallo de comunicación con App Server: {exc}") from exc
    finally:
        session.close(force=time.monotonic() >= deadline)


def _windows_from_snapshot(limit_id: str, snapshot: dict, observed_at: int) -> list[Window]:
    windows = []
    for key, value in snapshot.items():
        if isinstance(value, dict) and "usedPercent" in value:
            windows.append(Window(
                id=f"{limit_id}:{key}", limit_id=limit_id,
                used_percent=value.get("usedPercent"),
                resets_at=value.get("resetsAt"),
                duration_minutes=value.get("windowDurationMins"),
                observed_at=observed_at))
    return windows


def observation_from_result(result: dict, observed_at: int) -> Observation:
    """Normalize a GetAccountRateLimitsResponse without assuming a number of windows."""
    buckets = result.get("rateLimitsByLimitId")
    if not isinstance(buckets, dict) or not buckets:
        single = result.get("rateLimits") or {}
        buckets = {single.get("limitId") or "codex": single} if single else {}
    obs = Observation(provider="codex", source="codex-app-server", observed_at=observed_at)
    reached = []
    for limit_id, snapshot in sorted(buckets.items()):
        if not isinstance(snapshot, dict):
            continue
        obs.windows.extend(_windows_from_snapshot(limit_id, snapshot, observed_at))
        obs.plan = obs.plan or snapshot.get("planType")
        if snapshot.get("rateLimitReachedType"):
            reached.append(f"{limit_id}: {snapshot['rateLimitReachedType']}")
    allowed = result.get("ordinaryUsageAllowed")
    if allowed is False or reached:
        obs.blocked = True
    elif allowed is True:
        obs.blocked = False
    if reached:
        obs.notes.append("límite alcanzado según el servidor: " + ", ".join(reached))
    if allowed is None:
        obs.notes.append("ordinaryUsageAllowed no disponible")
    return obs
