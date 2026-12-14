#!/usr/bin/env bash
# G4 · Registro de versiones del manifiesto (solo lectura). Salida para la evidencia de la migración.
# BORRADOR de la misión dev-mode (14/12/2026). NO EJECUTAR durante la investigación.
# Solo con la autorización de Dirección (D-0) y en la fase indicada de PLAN-INSTALACION.md.
set -euo pipefail
if [ "${DEVMODE_AUTORIZADO:-}" != "si" ]; then
  echo "Borrador no autorizado: exporta DEVMODE_AUTORIZADO=si solo con la autorización de Dirección." >&2
  exit 1
fi
if [ "$(uname -s)" != "Linux" ]; then echo "Solo para Ubuntu 26.04 LTS." >&2; exit 1; fi
set +e
for c in "uname -r" "lsb_release -ds" "nvidia-smi --query-gpu=name,driver_version,memory.total,memory.used --format=csv,noheader" \
         "git --version" "gh --version" "python3 --version" "uv --version" "mise --version" "node --version" "npm --version" \
         "sqlite3 --version" "podman --version" "code --version" "tmux -V" "bwrap --version" "socat -V" "restic version" \
         "claude --version" "codex --version" "ollama --version" "zramctl" "swapon --show" \
         "cat /sys/firmware/acpi/platform_profile" "cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_driver"; do
  printf '## %s\n' "$c"; bash -c "$c" 2>&1 | head -5; echo
done
