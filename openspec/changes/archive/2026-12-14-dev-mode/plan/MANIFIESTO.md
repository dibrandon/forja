# Manifiesto de instalación de DEV-MODE

> **Sustituido (14/12/2026)** por la [versión 2](../../2026-12-14-dev-mode-i15/plan/MANIFIESTO.md) (I14 e I15). Este texto se conserva como registro.

Misión `dev-mode` · 14/12/2026. Fuente única de lo que se instala. Los borradores de
[`borradores/`](borradores/) lo aplican y **abortan** si no existe `DEVMODE_AUTORIZADO=si`. Versiones:
las fijadas aquí o, si dice «repositorio», la del repositorio de Ubuntu 26.04 el día de la
instalación. `verificar.sh` las registra.

## Sistema base

| Componente | Paquete o fuente | Versión |
| --- | --- | --- |
| Ubuntu Desktop | ISO 26.04.x (última puntual), SHA256 + GPG verificados | 26.04.x |
| Kernel | GA de 26.04 | 7.0 (repositorio) |
| Driver NVIDIA | `nvidia-driver-595-open` | repositorio; retenido con `apt-mark hold` |
| Persistencia NVIDIA | `nvidia-persistenced` (incluido en el driver) | — |
| zram | `systemd-zram-generator` | repositorio |
| Energía | `power-profiles-daemon` (incluido) | — |
| Respaldo | `timeshift`, `restic` | repositorio |
| Diagnóstico | `btop`, `nvtop`, `sysstat`, `lm-sensors`, `smartmontools`, `nvme-cli`, `linux-tools-generic`, `stress-ng`, `hyperfine` | repositorio |
| Sesiones | `tmux` | repositorio |
| Sandbox | `bubblewrap`, `socat` | repositorio |

## Desarrollo

| Componente | Fuente | Versión |
| --- | --- | --- |
| Git | `git` | repositorio |
| GitHub CLI | Repositorio apt oficial (`cli.github.com`) | última |
| Python | `python3`, `python3-venv`, `python3-dev` | repositorio (≥ 3.11) |
| uv | Instalador oficial (`astral.sh`) en `~/.local/bin` | última |
| mise | Instalador oficial (`mise.run`) en `~/.local/bin` | última |
| Node.js | `mise use -g node@24.11.1` (+ `.nvmrc` por proyecto) | 24.11.1 |
| Compilación | `build-essential`, `pkg-config`, `cmake`, `ccache` | repositorio |
| CUDA toolkit | Paquete CUDA de los repositorios de Ubuntu 26.04 (nombre exacto por confirmar con `apt search cuda-toolkit`) | repositorio |
| SQLite CLI | `sqlite3` | repositorio |
| Podman | `podman` | repositorio |
| NVIDIA Container Toolkit | Repositorio de NVIDIA (opcional) | última |
| VS Code | Repositorio apt de Microsoft | última |
| Playwright | `npx playwright install --with-deps chromium` dentro de RP2 | 1.65.1 (lockfile) |

## Agentes e IA

| Componente | Fuente | Versión |
| --- | --- | --- |
| Claude Code | Instalador nativo oficial | última |
| Codex CLI | `npm i -g @openai/codex` (Node de mise) | la vigente |
| OpenCode, Qwen Code | npm (opcionales) | las vigentes |
| Ollama | Instalador oficial (servicio systemd), **script revisado antes de ejecutarlo** | última estable |
| llama.cpp | `github.com/ggml-org/llama.cpp`, compilado con `-DGGML_CUDA=ON` | etiqueta de *release* anotada en la evidencia |
| Modelos | Copiados desde `C:\Users\kuro\.ollama\models` (89 GiB) y verificados por digest | los de v0.7.0 |

## Configuración (archivos que se crean)

| Archivo | Contenido |
| --- | --- |
| `/etc/systemd/zram-generator.conf` | `[zram0]` `zram-size = ram / 2`, `compression-algorithm = zstd` |
| `/etc/systemd/system/ollama.service.d/override.conf` | Variables de I05 §3 |
| `/etc/systemd/logind.conf.d/devmode.conf` | `HandleLidSwitchExternalPower=ignore` (solo con corriente) |
| `/etc/apt/apt.conf.d/52devmode-unattended` | Solo actualizaciones de seguridad, sin reinicio automático |
| `~/.config/mise/config.toml` | `node = "24.11.1"` |
| Perfil AppArmor para `bwrap` | El que indica la guía de sandbox de Claude Code |

## Explícitamente fuera

Docker Engine, Java, Rust, pnpm/bun/yarn, kernels de terceros, Firejail y cualquier herramienta
de pago.
