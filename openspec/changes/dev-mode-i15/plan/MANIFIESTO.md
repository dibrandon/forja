# Manifiesto de instalación de DEV-MODE · versión 2

Sustituye a la [versión 1](../../archive/2026-12-14-dev-mode/plan/MANIFIESTO.md) (misión `dev-mode`,
14/12/2026) e incorpora los hallazgos de [I14](../../dev-mode-i14/research/I14.md) y
[I15](../research/I15.md). Es la fuente única de lo que se instala.

Los [borradores](../../archive/2026-12-14-dev-mode/plan/borradores/) de la versión 1 y el nuevo
[`40-perfiles.sh`](borradores/40-perfiles.sh) **abortan** si no existe `DEVMODE_AUTORIZADO=si`. Se
ajustarán a esta versión cuando Dirección autorice la migración.

Versiones: las fijadas aquí o, si dice «repositorio», la del repositorio de Ubuntu 26.04 el día de
la instalación. `verificar.sh` las registra.

Cambios respecto a la versión 1: **(v2)**.

## Sistema base

| Componente | Paquete o fuente | Versión |
| --- | --- | --- |
| Ubuntu Desktop | ISO 26.04.x (última puntual), con SHA256 y GPG verificados | 26.04.x |
| Kernel | GA de 26.04 (cumple el mínimo de 6.19 de `asus-armoury`) | 7.0 (repositorio) |
| Driver NVIDIA | `nvidia-driver-595-open`, instalado explícitamente (no `ubuntu-drivers autoinstall`) **(v2)** | Repositorio; retenido con `apt-mark hold` |
| Módulos NVIDIA | Los precompilados y firmados de Ubuntu para el kernel instalado; DKMS solo si faltan **(v2)** | Repositorio |
| Persistencia NVIDIA | `nvidia-persistenced` (incluido en el driver), **activada solo en los perfiles 2 y 3** **(v2)** | — |
| Dynamic Boost | `nvidia-powerd` (incluido en el driver) **(v2, por probar en P11)** | — |
| zram | `systemd-zram-generator` | Repositorio |
| Energía | `power-profiles-daemon` (de serie); **ni TLP, ni `tuned`, ni `cpufrequtils`** **(v2)** | — |
| Respaldo | `timeshift`, `restic` | Repositorio |
| Diagnóstico | `btop`, `nvtop`, `sysstat`, `lm-sensors`, `smartmontools`, `nvme-cli`, `linux-tools-generic` (`perf`, `turbostat`), `stress-ng`, `hyperfine` | Repositorio |
| Sesiones | `tmux` | Repositorio |
| Sandbox | `bubblewrap`, `socat` | Repositorio |

## Desarrollo

| Componente | Fuente | Versión |
| --- | --- | --- |
| Git | `git` | Repositorio |
| GitHub CLI | Repositorio apt oficial (`cli.github.com`) | Última |
| Python | `python3`, `python3-venv`, `python3-dev` | Repositorio (≥ 3.11) |
| uv | Instalador oficial (`astral.sh`) en `~/.local/bin` | Última |
| mise | Instalador oficial (`mise.run`) en `~/.local/bin` | Última |
| Node.js | `mise use -g node@24.11.1` (+ `.nvmrc` por proyecto) | 24.11.1 |
| Compilación | `build-essential`, `pkg-config`, `cmake`, `ccache` | Repositorio |
| CUDA toolkit | Paquete CUDA de los repositorios de Ubuntu 26.04 (nombre exacto por confirmar con `apt search cuda-toolkit`); **nunca el repositorio `ubuntu2404` de NVIDIA** **(v2)** | Repositorio |
| SQLite CLI | `sqlite3` | Repositorio |
| Podman | `podman` | Repositorio |
| NVIDIA Container Toolkit | Repositorio de NVIDIA (opcional; CDI para Podman y, si se adopta, LXD) | Última |
| VS Code | Repositorio apt de Microsoft | Última |
| Playwright | `npx playwright install --with-deps chromium` dentro de RP2 | 1.65.1 (lockfile) |

## Agentes e IA

| Componente | Fuente | Versión |
| --- | --- | --- |
| Claude Code | Instalador nativo oficial (no el SDK de Workshop, I14) | Última |
| Codex CLI | `npm i -g @openai/codex` (Node de mise) | La vigente |
| OpenCode, Qwen Code | npm (opcionales) | Las vigentes |
| Ollama | Instalador oficial **descargado, revisado y ejecutado con `OLLAMA_VERSION=0.40.22`** (servicio systemd) **(v2)** | **0.40.22**, la de la línea base de Windows |
| llama.cpp | `github.com/ggml-org/llama.cpp`, compilado con `-DGGML_CUDA=ON` | Etiqueta de *release* anotada en la evidencia |
| Modelos | Copiados desde `C:\Users\kuro\.ollama\models` (89 GiB) y verificados por digest | Los de v0.7.0 |
| *Inference snap* `qwen3-coder` | Snap Store, **solo para la variante P8** del protocolo, retenida con `snap refresh --hold` **(v2, I14)** | La del día de la prueba, anotada |

## Configuración (archivos que se crean)

| Archivo | Contenido |
| --- | --- |
| `/etc/systemd/zram-generator.conf` | `[zram0]` `zram-size = ram / 2`, `compression-algorithm = zstd` |
| `/etc/systemd/system/ollama.service.d/override.conf` | **(v2)** Lista 1 |
| `/etc/systemd/system/devmode-aviso@.service` | **(v2)** *Oneshot* que envía `%i` (la unidad caída) a ntfy (I09) |
| `/etc/systemd/system/devmode-bateria.service` | **(v2)** *Oneshot* al arranque: `echo 80 > /sys/class/power_supply/BAT*/charge_control_end_threshold`, si existe (I15 §4.3; probar) |
| `/etc/systemd/logind.conf.d/devmode.conf` | `HandleLidSwitchExternalPower=ignore` (solo con corriente) |
| `/etc/crypttab` | **(v2)** `discard` en el volumen LUKS2 **si Dirección lo acepta con D-C** (TRIM en un QLC; revela qué bloques están libres) |
| `/etc/apt/apt.conf.d/52devmode-unattended` | Solo actualizaciones de seguridad, sin reinicio automático |
| `~/.config/mise/config.toml` | `node = "24.11.1"` |
| Perfil AppArmor para `bwrap` | El que indica la guía de sandbox de Claude Code |
| `/usr/local/sbin/devmode-perfil` | **(v2)** Cambio de perfil (borrador `40-perfiles.sh`); estado en `/run/devmode/perfil` |

Lista 1, el *override* de Ollama (I15 §4.10):

- `OLLAMA_HOST=127.0.0.1:11434`
- `OLLAMA_MODELS=/srv/modelos/ollama`
- `OLLAMA_FLASH_ATTENTION=1`
- `OLLAMA_KV_CACHE_TYPE=q8_0`
- `OLLAMA_MAX_LOADED_MODELS=1`
- `OLLAMA_NUM_PARALLEL=1`
- `OLLAMA_NO_CLOUD=1`
- `[Unit]`: `StartLimitIntervalSec=300`, `StartLimitBurst=5`, `OnFailure=devmode-aviso@%n.service`

## Comprobaciones nuevas para `verificar.sh` y el plan de validación (v2)

- `cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_driver` (se espera `amd-pstate-epp`) y
  `/sys/devices/system/cpu/amd_pstate/status`.
- `powerprofilesctl list`.
- `cat /sys/firmware/acpi/platform_profile{,_choices}`.
- `cat /sys/bus/pci/devices/<GPU>/power/runtime_status` con el modelo descargado (se espera
  `suspended`).
- `systemctl cat nvidia-persistenced` (con qué opciones arranca).
- `nvidia-smi -q -d POWER` (límites por defecto y máximos).
- `cat /sys/block/nvme*/queue/scheduler` (se espera `none`).
- `systemctl is-enabled fstrim.timer`.
- `lsblk --discard`.
- `ls /sys/class/power_supply/BAT*/charge_control_end_threshold`.
- Qué puerto de vídeo va a cada GPU (`/sys/class/drm/card*-*/status`).
- `ollama --version` = 0.40.22.

## Explícitamente fuera

| Elemento | Motivo |
| --- | --- |
| Docker Engine y el grupo `docker` | Equivale a root; Podman cubre el caso |
| Java, Rust, pnpm, bun y yarn | Ningún repositorio los usa |
| Kernels de terceros y Firejail | I10 |
| Herramientas de pago | Orden de Dirección |
| **(v2)** TLP, `tuned`, `cpufrequtils`, `fancontrol` y `pwmconfig` | Compiten con `power-profiles-daemon`, o no gobiernan ventiladores de portátil |
| **(v2)** Repositorio CUDA de NVIDIA `ubuntu2404`, `cuda-toolkit-12-6` y PATH en `.bashrc` | Ubuntu 26.04 trae CUDA |
| **(v2)** `OLLAMA_HOST=0.0.0.0`, `OLLAMA_NUM_PARALLEL=2` y `OLLAMA_MAX_LOADED_MODELS=2` | Seguridad y 8 GiB de VRAM |
| **(v2)** `nvidia-smi -pm 1` permanente y el *drop-in* `[Install]` de la guía | Persistencia por perfil (I15 §4.4) |
| **(v2)** `noatime` y la regla udev del planificador | Mejora marginal o ya es el valor por defecto |
| **(v2)** `asusctl` (Homebrew, tap de terceros) el día 1 | Solo si P11 demuestra que hacen falta curvas de ventilador |
| **(v2)** Workshop, SDK de agentes, COS y DSS | I14 |
