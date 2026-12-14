# Plan de validación de DEV-MODE

Misión `dev-mode` · 14/12/2026. Pruebas de aceptación de la migración (puertas G0–G9 de
[I11](../research/I11.md)). Cada prueba deja evidencia en el expediente (salida del comando o
captura). Lo que no se pueda comprobar se registra como **no comprobado**, nunca como superado.

## 1. Sistema y hardware

| ID | Prueba | Criterio |
| --- | --- | --- |
| V-H1 | Arranque dual | Linux por defecto; Windows desde GRUB y desde el menú del firmware; Windows funciona como antes |
| V-H2 | `nvidia-smi` | RTX 3070 Laptop, driver 595-open, 8.192 MiB; **0 MiB** de VRAM con el escritorio (proceso gráfico en la iGPU) |
| V-H3 | `nvidia-smi -q -d POWER` en `balanced` y `performance` | Límite y potencia registrados (Dynamic Boost: dato, no criterio) |
| V-H4 | Wi-Fi, Ethernet, Bluetooth (ratón Logitech M240 y auriculares), audio (altavoces, auriculares, HDMI), monitor externo | Funcionan |
| V-H5 | Suspensión y reanudación (3 ciclos) | Sin cuelgues; NVIDIA operativa tras reanudar |
| V-H6 | `sensors`, `cat /sys/firmware/acpi/platform_profile`, `scaling_driver` | `k10temp` legible; perfiles disponibles; `amd-pstate-epp` |
| V-H7 | `zramctl`, `swapon --show` | zram activa y swapfile de respaldo |
| V-H8 | `lsblk -f`, `cryptsetup status` | Disposición de I03; LUKS2 activo |
| V-H9 | D: montada en solo lectura desde Linux | Lista `D:\dev` sin errores; **la custodia EFS no se intenta leer** |

## 2. Desarrollo

| ID | Prueba | Criterio |
| --- | --- | --- |
| V-D1 | `verificar.sh` | Versiones del manifiesto registradas |
| V-D2 | FORJA: `python3 -X utf8 -m unittest discover -s tests -t .` | Verde, con las omisiones previstas de los casos nativos de Windows; lista de omitidas registrada |
| V-D3 | FORJA: `bash bin/forja setup --check` y `change validate --all` | Correctos |
| V-D4 | RP2: `npm ci && npm run verify` (lint, typecheck, formato, unitarias, scripts, build, e2e) | Verde |
| V-D5 | CallejeroCAT: `npm ci && npm run check` | Verde |
| V-D6 | Ramas locales | Todas las ramas de los bundles presentes (`git branch -a` comparado con la lista de F0) |
| V-D7 | Podman sin privilegios | `podman run --rm --network=none docker.io/library/alpine true` |

## 3. Agentes y FORJA

| ID | Prueba | Criterio |
| --- | --- | --- |
| V-A1 | `forja quota status` | Lecturas válidas de Claude y Codex |
| V-A2 | Sandbox de Claude Code | Un comando que intenta escribir fuera del proyecto es denegado; la red fuera de la lista también |
| V-A3 | Sandbox de Codex (`workspace-write`) | Ídem |
| V-A4 | Misión sintética en modo manual (`init`, `add`, `start`, `complete`, `report`) | Funciona |
| V-A5 | `forja mission run` con una tarea `shell` | Bloqueada «sin supervisor cualificado» (esperado hasta D-I) |

## 4. IA local

| ID | Prueba | Criterio |
| --- | --- | --- |
| V-I1 | `ollama list` frente a la lista de F0 | Mismos modelos y digests |
| V-I2 | `qwen3.5:9b` a 16K por la API | Responde; `ollama ps` muestra GPU |
| V-I3 | `llama-bench` del 9B (`pp512`, `tg128`) | Se ejecuta con CUDA; cifras registradas |
| V-I4 | Telemetría durante V-I2 | Temperatura < 85 °C; VRAM y RAM registradas |

## 5. Comparativa (I13)

Bloques P1 (reposo) y P2 (velocidad) el mismo fin de semana; P3–P8 en la semana siguiente, en turnos
desatendidos y con Windows arrancado en condiciones idénticas para su lado de la comparación.

## 6. Contención (después de la misión de portabilidad, D-I)

Batería C1–C12 de [I08](../research/I08.md) §4, con controles positivos. Es requisito para admitir
trabajo del ejecutor local.
