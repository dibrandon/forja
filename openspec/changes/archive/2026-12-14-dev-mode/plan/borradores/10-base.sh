#!/usr/bin/env bash
# F3 · Base del sistema (después del driver NVIDIA y de G2).
# BORRADOR de la misión dev-mode (14/12/2026). NO EJECUTAR durante la investigación.
# Solo con la autorización de Dirección (D-0) y en la fase indicada de PLAN-INSTALACION.md.
set -euo pipefail
if [ "${DEVMODE_AUTORIZADO:-}" != "si" ]; then
  echo "Borrador no autorizado: exporta DEVMODE_AUTORIZADO=si solo con la autorización de Dirección." >&2
  exit 1
fi
if [ "$(uname -s)" != "Linux" ]; then echo "Solo para Ubuntu 26.04 LTS." >&2; exit 1; fi

sudo apt update
sudo apt install -y systemd-zram-generator timeshift restic tmux bubblewrap socat \
  btop nvtop sysstat lm-sensors smartmontools nvme-cli linux-tools-generic stress-ng hyperfine

# zram: la mitad de la RAM con zstd (I13)
sudo tee /etc/systemd/zram-generator.conf >/dev/null <<'CONF'
[zram0]
zram-size = ram / 2
compression-algorithm = zstd
CONF

# Swapfile de respaldo de 8 GiB
if ! swapon --show | grep -q /swap.img; then
  sudo fallocate -l 8G /swap.img && sudo chmod 600 /swap.img && sudo mkswap /swap.img
  echo '/swap.img none swap sw,pri=-2 0 0' | sudo tee -a /etc/fstab
fi

# Tapa cerrada con corriente: no suspender (turnos desatendidos, I09)
sudo mkdir -p /etc/systemd/logind.conf.d
printf '[Login]\nHandleLidSwitchExternalPower=ignore\n' | sudo tee /etc/systemd/logind.conf.d/devmode.conf >/dev/null

# Actualizaciones desatendidas: solo seguridad y sin reinicio automático
printf 'Unattended-Upgrade::Automatic-Reboot "false";\n' | sudo tee /etc/apt/apt.conf.d/52devmode-unattended >/dev/null

# Persistencia de la GPU (evita la inicialización en cada carga de modelo)
sudo systemctl enable --now nvidia-persistenced || echo "nvidia-persistenced no disponible: anotar en la evidencia"

# Servicios prescindibles (I10 §3); revisar antes con Dirección si hay impresora
sudo systemctl disable --now ModemManager.service || true
sudo systemctl disable --now apport.service || true

sudo systemctl daemon-reload
echo "Base aplicada. Reiniciar y comprobar: zramctl; swapon --show; nvidia-smi."
