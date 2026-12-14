#!/usr/bin/env bash
# F8 · IA local: Ollama como servicio, modelos copiados desde Windows y llama.cpp con CUDA.
# BORRADOR de la misión dev-mode (14/12/2026). NO EJECUTAR durante la investigación.
# Solo con la autorización de Dirección (D-0) y en la fase indicada de PLAN-INSTALACION.md.
set -euo pipefail
if [ "${DEVMODE_AUTORIZADO:-}" != "si" ]; then
  echo "Borrador no autorizado: exporta DEVMODE_AUTORIZADO=si solo con la autorización de Dirección." >&2
  exit 1
fi
if [ "$(uname -s)" != "Linux" ]; then echo "Solo para Ubuntu 26.04 LTS." >&2; exit 1; fi
WIN_PART="${WIN_PART:?Indica la partición NTFS de Windows (C:), identificada con lsblk por modelo y tamaño}"

# Ollama: instalador oficial, revisado antes de ejecutarlo
curl -fsSL https://ollama.com/install.sh -o /tmp/ollama-install.sh && less /tmp/ollama-install.sh && sh /tmp/ollama-install.sh
sudo systemctl stop ollama
sudo mkdir -p /etc/systemd/system/ollama.service.d /srv/modelos/ollama
sudo tee /etc/systemd/system/ollama.service.d/override.conf >/dev/null <<'CONF'
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_MODELS=/srv/modelos/ollama"
Environment="OLLAMA_FLASH_ATTENTION=1"
Environment="OLLAMA_KV_CACHE_TYPE=q8_0"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_NUM_PARALLEL=1"
CONF

# Copia de los modelos desde Windows, montado en SOLO LECTURA
sudo mkdir -p /mnt/windows-c
sudo mount -t ntfs3 -o ro "$WIN_PART" /mnt/windows-c
sudo rsync -a --info=progress2 /mnt/windows-c/Users/kuro/.ollama/models/ /srv/modelos/ollama/
sudo umount /mnt/windows-c
sudo chown -R ollama:ollama /srv/modelos/ollama
sudo systemctl daemon-reload && sudo systemctl start ollama
ollama list    # comparar con ollama-list.txt de F0 (V-I1)

# llama.cpp con CUDA (paquete CUDA del repositorio de Ubuntu; nombre exacto en MANIFIESTO.md)
mkdir -p /srv/modelos/src && cd /srv/modelos/src
[ -d llama.cpp ] || git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp && git describe --tags
cmake -B build -DGGML_CUDA=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_COMPILER_LAUNCHER=ccache
cmake --build build -j 8
./build/bin/llama-cli --version
