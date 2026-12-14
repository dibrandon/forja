# Protocolo de rendimiento de DEV-MODE · versión 2

Sustituye al protocolo de [I13 §3–§4](../../2026-12-14-dev-mode/research/I13.md) e incorpora
[I14](../../2026-12-14-dev-mode-i14/research/I14.md) e [I15](../research/I15.md). Se ejecuta **después de la
migración**, con autorización de Dirección, alternando Windows y Linux en el mismo equipo.

Cambios respecto a I13: **(v2)**.

## 1. Herramientas

| Herramienta | Uso |
| --- | --- |
| `llama-bench` | Prefill (`pp512`, `pp2048`) y *decode* (`tg128`) normalizados, con repeticiones |
| API de Ollama (`prompt_eval_*`, `eval_*`) | Kit v0.7.0 (`medir_perfil.py`) portado (I07 K03–K07) |
| `hyperfine` | Compilación y pruebas, con calentamiento y repeticiones |
| `nvidia-smi … -l 1`, `nvidia-smi dmon`, `nvtop` | Temperatura, potencia, relojes y motivos de *throttling* (`-q -d PERFORMANCE`) |
| `sensors` (`k10temp`, `nvme`, ventiladores ASUS), `turbostat` | Temperatura, frecuencia y **energía del paquete de la CPU (RAPL)** **(v2)** |
| `/sys/class/power_supply/BAT*/power_now` | **(v2)** Consumo total en reposo sin corriente |
| Medidor de enchufe (opcional, si Dirección dispone de uno) | **(v2)** Consumo total con corriente |
| `/sys/bus/pci/devices/<GPU>/power/runtime_status` | **(v2)** Estado RTD3 de la GPU dedicada |
| PSI (`/proc/pressure/{cpu,memory,io}`) | Presión bajo carga concurrente |
| `stress-ng` | Carga térmica controlada |

## 2. Condiciones fijas (registradas en cada ejecución)

- **Corriente y entorno:**
  - Corriente conectada, salvo en las medidas de batería de P9.
  - Temperatura ambiente anotada.
  - Base y orientación del portátil anotadas **(v2)**.
- **Equivalencia de perfiles:** máximo rendimiento equivalente en ambos sistemas: «Turbo» de
  Armoury Crate en Windows; en Linux, el perfil 2 de I15 con `powerprofilesctl` en `performance`,
  el mismo modo de GPU y la persistencia activa.
- **(v2) Se registran en cada ejecución:**
  - perfil de I15 (1–4);
  - `platform_profile` y EPP;
  - estado del impulso de la CPU;
  - persistencia y `nvidia-powerd` activos o no;
  - límite de potencia de la GPU;
  - estado RTD3;
  - tapa abierta o cerrada;
  - puerto del monitor externo y GPU que lo gobierna.
- **Antes de cada serie:** reinicio y 10 minutos de reposo, sin aplicaciones personales abiertas.
- **Modelo y motor:**
  - Mismo digest de modelo.
  - **Ollama 0.40.22 en ambos sistemas** **(v2)**.
  - Mismas opciones: `num_ctx`, FA activado, KV q8_0, `num_batch 256`, semilla 42 y especulación
    desactivada.
- **Repeticiones:** fixture agéntica v3; 3 repeticiones con 300 s de reposo entre ellas; la
  primera carga tras el arranque cuenta como «frío» en ambos sistemas.
- **(v2) Versiones congeladas durante la serie:**
  - snaps con `snap refresh --hold`;
  - paquetes con `apt-mark hold`;
  - versiones anotadas en la evidencia.

## 3. Matriz de pruebas

| Bloque | Prueba | Métrica | Origen |
| --- | --- | --- | --- |
| P1 Reposo | Perfiles 1 y 4 de Linux y sesión mínima de Windows | RAM y VRAM ocupadas y disponibles; **estado RTD3 (v2)** | I13 |
| P2 Velocidad | `llama-bench` con el mismo GGUF (9B, Gemma 12B y 30B) en ambos SO; Ollama con el kit | Prefill y *decode* en tok/s | I13 |
| P3 Contexto | Escalones 16K → 32K → 64K con las guardas, por modelo | Mayor contexto que pasa la fixture v3 2/2 | I13 |
| P4 Tamaño | 27B y 30B (Q4_K_M) y, si P1 lo permite, una cuantización mayor | Mayor modelo admisible y apto | I13 |
| P5 Compilación y pruebas | `hyperfine`: `unittest` de FORJA; RP2 `npm ci`, `build`, `test`; `npm test` de CallejeroCAT; compilación de llama.cpp | Mediana y dispersión | I13 |
| P6 Térmica | 30 min de *decode* continuo (30B a 32K) | Temperatura máxima, potencia, relojes, *throttling*; tok/s en el minuto 1 frente al 30 | I13 |
| P7 Concurrencia | P6 + `npm test` de RP2 en bucle | Degradación del *decode* y de las pruebas; PSI | I13 |
| P8 MoE (solo Linux) | 30B en llama.cpp con `--n-cpu-moe` ∈ {todos, 36, 30, 24…} hasta el límite de VRAM. **(v2)** Variante: *inference snap* `qwen3-coder` (Q4_K_M, retenida) con su motor `nvidia-gpu` por defecto | *Decode* y prefill frente a P2; tamaño en disco real de la snap | I13, **I14** |
| **P9 Energía (v2)** | Reposo de 15 min en los perfiles 1 y 4 (pantalla apagada): con la GPU dedicada en D3 y con persistencia. Carga del perfil 2 (P6) | W en el paquete de la CPU (RAPL) y en la GPU; W totales (batería en reposo o medidor); Wh por 1.000 tokens generados | I15 §4.12 |
| **P10 Transiciones (v2)** | 1 → 3 → 1 con `systemctl stop/start display-manager` frente a `systemctl isolate`; 2 → 4 → 2 | RAM liberada; tiempo de cada transición; procesos de FORJA intactos; GPU en D3 tras pasar al perfil 4; carga en frío con y sin persistencia | I15 §4.1, §4.4, §4.13 |
| **P11 Térmica del G513QR (v2)** | P6 con: `platform_profile` balanced o performance; impulso de CPU activado o no; `nvidia-powerd` activo o no (¿llega a 130 W?); tapa abierta o cerrada; base elevada o no. `nvidia-smi -pl` si el driver lo permite. `asusctl` con curva de ventilador solo si hay *throttling* | tok/s sostenido en el minuto 30; temperatura máxima; ruido (anotado) | I15 §4.2 |
| **P12 Recuperación (v2)** | `kill -9` del servidor de Ollama y de `llama-server`; fallo repetido (límite de arranques); `OnFailure` → ntfy; batería del 80 % respetada tras el reinicio | Tiempo de recuperación; aviso recibido; ningún bucle de reinicios | I15 §4.8, §4.11 |

## 4. Criterios para dar por buena una mejora

Se toma la mediana de 3 repeticiones. Una mejora cuenta si cumple una de estas condiciones:
- es igual o superior al 10 % y las dispersiones no se solapan;
- cambia de categoría, por ejemplo de `requiere_mas_memoria_libre` a apto 2/2.

**(v2) Rendimiento sostenido.** En inferencia larga cuentan los tok/s del minuto 30 (P6 y P11), no
el pico.

**(v2) Energía.** Un ajuste que solo ahorra energía se adopta en los perfiles 1 y 4 si ahorra
≥ 10 % sin perder estabilidad.

Una optimización que no supere estos criterios **no se adopta**.

## 5. Resultado que el protocolo debe producir

- Los valores definitivos de la tabla de perfiles de I15 §5.
- Una decisión sobre:
  - `nvidia-powerd`;
  - el impulso de CPU en el perfil 3;
  - tapa abierta o cerrada;
  - `asusctl`;
  - la *inference snap* frente a Ollama y llama.cpp.
- Las cifras de consumo reales que sustituyen a las estimaciones de I15 §4.12.
