"""Ejecuta un comando y guarda su resultado literal como evidencia de una tarea `shell`.

Uso: python -X utf8 record.py SALIDA.md TITULO -- COMANDO [ARGS…]

Escribe el comando, el directorio, las marcas de inicio y fin, el código de salida y la salida
combinada. Devuelve el código del comando, de modo que la tarea falla si el comando falla.
"""

from __future__ import annotations

from datetime import datetime, timezone
import os
from pathlib import Path
import subprocess
import sys


def main(argv: list[str]) -> int:
    if len(argv) < 4 or argv[2] != "--":
        raise SystemExit(__doc__)
    out, title, command = Path(argv[0]), argv[1], argv[3:]
    started = datetime.now(timezone.utc)
    proc = subprocess.run(
        command, capture_output=True, text=True, encoding="utf-8", errors="replace",
        stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONUTF8": "1"},
    )
    finished = datetime.now(timezone.utc)
    body = (proc.stdout or "") + (("\n" + proc.stderr) if proc.stderr else "")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        f"# {title}\n\n"
        f"- Comando: `{' '.join(command)}`\n- Directorio: `{os.getcwd()}`\n"
        f"- Inicio: {started.isoformat(timespec='seconds')} · fin: {finished.isoformat(timespec='seconds')}\n"
        f"- Código de salida: {proc.returncode}\n\n```text\n{body.strip()}\n```\n",
        encoding="utf-8", newline="\n",
    )
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
