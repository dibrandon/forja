# Backlog de FORJA

Fuente única de funcionalidades futuras, defectos conocidos y mejoras (D-027). Nada de esta
lista es requisito para usar FORJA. Una entrada se recupera cuando una necesidad real,
un defecto observado o una decisión de Dirección lo justifica. Se registra el origen y, al
cerrarla, el commit o la decisión.

<a id="defectos-y-limitaciones-conocidas-v050"></a>

## Defectos y limitaciones conocidas

| Id | Descripción | Impacto | Procedimiento mientras tanto | Origen |
| --- | --- | --- | --- | --- |
| DEF-01 | La guarda de recursión se basa en la variable `FORJA_MISSION_ATTEMPT`. Un descendiente que limpie su entorno podría abrir ciclos en **otra** base; la misma base ya la protege el lock (`run` devuelve 4) | Bajo: las tareas `shell` son código de confianza del plan | No planificar tareas que lancen `forja mission` sobre otras bases | Revisión Codex 12/12, hallazgo 5 |
| DEF-02 | `write_root` no lo impone el SO a las herramientas de comandos de Claude. `--restricted` limita las herramientas de archivos al directorio de trabajo; los comandos dependen de los patrones de `allowed_tools` | Medio | Patrones acotados, que FORJA exige para Bash y PowerShell, y revisión del plan por el coordinador | Revisión Codex, hallazgo 2 |
| DEF-03 | La cualificación ejecuta `--version`, `--help` y `auth status` del binario del plan fuera del Job Object | Bajo: el plan es código local de confianza, como `shell` | Usar `executable: auto` o rutas de la instalación oficial | Revisión Codex, hallazgo 3 |
| DEF-04 | El plazo de `drive` se comprueba entre ciclos; un ciclo en curso termina según el timeout de sus intentos | Bajo | Fijar timeouts por tarea acordes con el plazo | Revisión Codex, hallazgo 10 |
| DEF-05 | La reserva de cuota se comprueba con la última observación en cada admisión, sin contabilizar el consumo de los intentos en curso. Varias tareas paralelas del mismo proveedor pueden consumir la reserva | Medio en misiones con muchas plazas | `max_parallel` bajo o una reserva de misión mayor | Revisión Codex, hallazgo 11 |
| DEF-06 | El ETA supone plazas intercambiables; las raíces de escritura solapadas se ejecutan en serie | Bajo: el intervalo puede ser optimista | Leer la confianza y los motivos | Revisión Codex, hallazgo 13 |
| DEF-07 | En el sandbox de Codex, `LOCALAPPDATA` se redirige y la caché de cuota es de solo lectura. Sin `FORJA_HOME` explícito la cuota de Claude es desconocida | Bajo (documentado) | `-c 'shell_environment_policy.set.FORJA_HOME="…"'` y `network_access=true` | Relevo real 12/12 |
| DEF-08 | `codex exec` espera stdin si no está cerrado y exige `--skip-git-repo-check` fuera de un repositorio | Bajo | `< /dev/null` y la opción indicada | Misión de cierre 12/12 |
| DEF-10 | La integridad del handoff mantiene una ventana entre el cotejo y la acción. Un timeout no idempotente queda en `effect_uncertain` hasta que el operador reconcilia | Bajo | `resolve`/`cancel` con evidencia de reconciliación | Estabilización (B) |
| DEF-11 | Una tarea del ejecutor Claude solo lee bajo su `cwd`. Las tareas que leen todo el repositorio reservan la raíz y se ejecutan en serie | Medio en misiones con trabajo paralelo | Acotar `cwd` cuando baste una carpeta; contar con la serie al planificar | Misión `ingenieria-unificada`, 12/12 |
| DEF-12 | Las escrituras de FORJA en un proyecto (`adopt`, `sync`, `plan --write`) revalidan los bytes antes de escribir, pero no comparten un bloqueo entre procesos: dos operaciones simultáneas sobre el mismo archivo pueden competir en la ventana final | Bajo | No ejecutar dos operaciones de FORJA a la vez sobre el mismo proyecto | Revisión Codex REV, hallazgo 9 |
| DEF-13 | Un intento de FORJA no puede abrir ciclos, tampoco de misiones sintéticas en otras bases (guarda de recursión). Los recorridos E2E con ciclos los ejecuta un operador fuera del motor | Bajo (comportamiento deliberado) | Ejecutar `validation/e2e_v060.py` como operador | VAL-E2E, misión `ingenieria-unificada` |
| DEF-14 | `forja change` prepara el área aislada de OpenSpec en `FORJA_HOME` incluso para consultas de lectura: sin permiso de escritura allí, el diagnóstico falla antes de ejecutar OpenSpec | Bajo | `FORJA_HOME` escribible (requisito ya documentado) | Revisión Codex REV2, N3 |
| DEF-15 | Una descripción de casilla que cita la sintaxis `(forja: ID)` entre comillas invertidas se rechaza como enlace desplazado | Bajo | No citar la sintaxis literal dentro de una casilla | Revisión Codex REV2, N4 |
| DEC-01 | **Pendiente de decisión de Dirección.** AGENTS.md (regla 4) prohíbe en Git los datos de uso de las cuentas, mientras que la plantilla de handoff pedía un resumen fechado de cuota y handoffs publicados contienen porcentajes. Desde v0.6.0 la plantilla pide solo un estado cualitativo; el historial no se reescribe (regla 7) | Bajo | Estado cualitativo (disponible, reserva, agotada) y hora de renovación | Revisión Codex REV, hallazgo 1 |

## Defectos cerrados

### DEF-09 · Recuperación de permisos tras A1

La restauración de la pasada elevada de A1 dejó ACE Deny residuales en objetos de otro propietario.
El token elevado de la propia cuenta seguía sujeto a las denegaciones y `icacls` no pudo completar
la restauración. El incidente bloqueó el respaldo hasta que se retiraron 76.248 ACE y se comprobaron
los 87.978 objetos. Las cuatro DACL raíz coincidieron con el respaldo previo a A1. En los
descendientes se cotejaron las instantáneas de antes y después de la reparación. Su estado exacto
anterior a A1 queda indeterminado donde falta evidencia original. [Auditoría de recuperación](../openspec/changes/archive/2026-12-12-cierre-fundacional/a1/AUDITORIA-RECUPERACION.md).

Dirección aceptó el cierre de la retirada y DEF-09 queda cerrado en `v0.5.1`. El expediente conserva
el procedimiento inicial, las verificaciones y los límites reconocidos. [D-031](DECISIONS.md) ·
[Informe de retirada](../openspec/changes/archive/2026-12-12-cierre-fundacional/retirada/INFORME-RETIRADA.md).

## Mejoras de eficiencia (cierre de I09 e I10G, §10)

Partir de mediciones del trabajo real (ETA, `usage_json`, informes), no de experimentos
sintéticos:

- Agrupar lecturas y eliminar relecturas en los briefs y handoffs.
- Reducir llamadas innecesarias y elegir la granularidad de tarea por coste observado.
- Elegir modelo y esfuerzo por tipo de tarea; preferir scripts deterministas.
- Optimizar el contexto con índices locales y, si hay demanda, modelos locales.
- **Cerrada en v0.6.0** ([D-035](DECISIONS.md)): medir el trabajo efectivo del agente coordinador
  cuando ejecuta tareas directamente. En la retirada de DW Forge, el tiempo de ejecución directa
  quedó fuera del cómputo basado en intentos. Ahora: `forja mission start`
  ([MISSIONS](MISSIONS.md#progreso-y-eta)).
- Mejorar el ETA inicial cuando todavía no existe histórico comparable. En la retirada de DW
  Forge, el ETA inicial figuró como no disponible.

## Funcionalidades futuras (§16)

| Funcionalidad | Valoración |
| --- | --- |
| Cambio automático de agente ante falta de cuota (tarea con ejecutor alternativo) | Útil; hoy se replanifica con `cancel` y `add` (COLLABORATION §2.1) |
| Ejecutar las sondas de cualificación dentro del Job Object | Útil (DEF-03) |
| Contabilizar la reserva por intentos activos | Útil (DEF-05) |
| Actualizar la versión fijada de OpenSpec | Decisión futura, con pruebas del contrato de la CLI (JSON, textos y comandos) antes de cambiar el lockfile (D-033) |
| Director avanzado, router inteligente | Descartado mientras las reglas sencillas basten |
| Integración de Ollama y worker de modelos locales | Potencial; requiere demanda medida |
| Panel móvil o web, servicios residentes | Descartado: fuera del modelo de ciclos finitos |
| FTS5, búsqueda semántica, grafos, GraphRAG, Neo4j, LangGraph | Descartado hasta que la búsqueda en Git y archivos no baste |
| Nuevos motores de ejecución | Descartado: un único motor |
| Analítica avanzada, predicción de cuotas, telemetría compleja | Descartado; el ETA determinista cubre la necesidad actual |
| Experimentación adicional de contexto | Pospuesta indefinidamente (D-026) |

## Observaciones sin defecto

- 12/12/2026: hay procesos `codex app-server` de días anteriores en el equipo. Todos tienen
  padre vivo (sesiones de Codex CLI o del plugin, la app ChatGPT y VS Code); ninguno desciende
  de FORJA.
