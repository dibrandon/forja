#!/usr/bin/env bash
# BORRADOR NO AUTORIZADO · DEV-MODE I15 §4.13 · cambio entre los perfiles 1–4.
# No se ejecuta durante la investigación. Uso previsto tras la migración:
#   sudo DEVMODE_AUTORIZADO=si devmode-perfil {1|2|3|4} [--mision ID]
# Pendiente de validar con el bloque P10 del protocolo antes de usarlo.
set -euo pipefail
if [ "${DEVMODE_AUTORIZADO:-}" != "si" ]; then echo "Borrador no autorizado: requiere DEVMODE_AUTORIZADO=si tras la autorización de Dirección." >&2; exit 1; fi
if [ "$(uname -s)" != "Linux" ]; then echo "Solo para Ubuntu 26.04 LTS." >&2; exit 1; fi

PERFIL="${1:?perfil 1|2|3|4}"
MISION="${3:-}"
ESTADO=/run/devmode/perfil
FORJA=/srv/forja/bin/forja            # ruta prevista; confirmar tras la migración
MODELO="${DEVMODE_MODELO:-qwen3-coder:30b}"
log() { logger -t devmode-perfil "$*"; echo "$*"; }

case "$PERFIL" in 1|2|3|4) ;; *) echo "Perfil no válido: $PERFIL" >&2; exit 2;; esac

# Guarda 1: ningún intento de FORJA dentro de la sesión gráfica (se perdería al parar el escritorio).
if loginctl list-sessions --no-legend | grep -q seat; then
  if pgrep -af 'forja (mission|change)' | grep -v devmode-perfil >/dev/null; then
    for pid in $(pgrep -f 'forja (mission|change)'); do
      if grep -q 'session-.*\.scope' "/proc/$pid/cgroup" 2>/dev/null; then
        echo "Hay procesos de FORJA en la sesión gráfica (PID $pid). Muévelos a una unidad antes de cambiar." >&2; exit 3
      fi
    done
  fi
fi

# Guarda 2: los perfiles 2 y 3 solo con corriente y la GPU por debajo de 80 °C en reposo.
if [ "$PERFIL" = 2 ] || [ "$PERFIL" = 3 ]; then
  if ! grep -qx 1 /sys/class/power_supply/AC*/online 2>/dev/null; then echo "Sin corriente: perfil $PERFIL no permitido." >&2; exit 4; fi
  t=$(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader,nounits 2>/dev/null || echo 0)
  if [ "${t:-0}" -ge 80 ]; then echo "GPU a ${t} °C: esperar antes de subir de perfil." >&2; exit 4; fi
fi

# Paso común: pausar la admisión de la misión (no mata el intento en curso).
if [ -n "$MISION" ]; then log "Pausando la admisión de $MISION"; "$FORJA" mission pause "$MISION"; fi

descargar_modelo() { curl -fsS http://127.0.0.1:11434/api/generate -d "{\"model\":\"$MODELO\",\"keep_alive\":0}" >/dev/null || true; }
precargar_modelo() { curl -fsS http://127.0.0.1:11434/api/generate -d "{\"model\":\"$MODELO\",\"keep_alive\":-1}" >/dev/null; }

case "$PERFIL" in
  1) # Desarrollo interactivo
     descargar_modelo; systemctl stop nvidia-persistenced || true
     powerprofilesctl set balanced
     systemctl start display-manager ;;
  2) # Máximo rendimiento de inferencia
     powerprofilesctl set performance
     systemctl start nvidia-persistenced
     systemctl start nvidia-powerd || true      # P11 decide si se mantiene
     precargar_modelo ;;
  3) # Servidor desatendido nocturno
     systemctl stop display-manager
     systemctl stop bluetooth cups || true
     powerprofilesctl set "${DEVMODE_ENERGIA_P3:-balanced}"   # balanced|performance según P6/P11
     systemctl start nvidia-persistenced
     systemctl start nvidia-powerd || true
     precargar_modelo ;;
  4) # Reposo eficiente
     descargar_modelo; systemctl stop nvidia-persistenced nvidia-powerd || true
     systemctl stop display-manager
     powerprofilesctl set power-saver ;;
esac

mkdir -p /run/devmode
printf '%s %s\n' "$PERFIL" "$(date -Iseconds)" > "$ESTADO"
log "Perfil $PERFIL aplicado ($(powerprofilesctl get))"
if [ -n "$MISION" ]; then log "Reanudar la admisión de $MISION queda en manos del coordinador (forja mission resume)."; fi
