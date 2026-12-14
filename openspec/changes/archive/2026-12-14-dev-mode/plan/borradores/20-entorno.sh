#!/usr/bin/env bash
# F4 · Entorno de desarrollo (MANIFIESTO.md, sección Desarrollo).
# BORRADOR de la misión dev-mode (14/12/2026). NO EJECUTAR durante la investigación.
# Solo con la autorización de Dirección (D-0) y en la fase indicada de PLAN-INSTALACION.md.
set -euo pipefail
if [ "${DEVMODE_AUTORIZADO:-}" != "si" ]; then
  echo "Borrador no autorizado: exporta DEVMODE_AUTORIZADO=si solo con la autorización de Dirección." >&2
  exit 1
fi
if [ "$(uname -s)" != "Linux" ]; then echo "Solo para Ubuntu 26.04 LTS." >&2; exit 1; fi

sudo apt install -y git python3 python3-venv python3-dev build-essential pkg-config cmake ccache \
  sqlite3 podman curl ca-certificates gpg

# GitHub CLI desde su repositorio oficial
curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg \
  | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg status=none
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" \
  | sudo tee /etc/apt/sources.list.d/github-cli.list >/dev/null

# VS Code desde el repositorio de Microsoft
curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor \
  | sudo dd of=/usr/share/keyrings/microsoft.gpg status=none
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/microsoft.gpg] https://packages.microsoft.com/repos/code stable main" \
  | sudo tee /etc/apt/sources.list.d/vscode.list >/dev/null

sudo apt update && sudo apt install -y gh code

# uv y mise en ~/.local/bin (instaladores oficiales; revisar el script antes de ejecutarlo)
curl -LsSf https://astral.sh/uv/install.sh -o /tmp/uv-install.sh && less /tmp/uv-install.sh && sh /tmp/uv-install.sh
curl -fsSL https://mise.run -o /tmp/mise-install.sh && less /tmp/mise-install.sh && sh /tmp/mise-install.sh
"$HOME/.local/bin/mise" use -g node@24.11.1
grep -q 'mise activate bash' ~/.bashrc || echo 'eval "$($HOME/.local/bin/mise activate bash)"' >> ~/.bashrc

# Directorios de trabajo (volúmenes LVM ya montados en F2)
sudo chown "$USER:$USER" /srv/proyectos /srv/forja
echo "Entorno aplicado. Siguiente: gh auth login; borradores/verificar.sh."
