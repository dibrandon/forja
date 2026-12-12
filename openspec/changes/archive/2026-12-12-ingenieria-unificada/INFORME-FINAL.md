# Informe final · FORJA v0.6.0 · Ingeniería unificada

**Para:** Dirección · **Coordinador:** Claude Code · **Colaborador y revisor:** Codex ·
**Misión:** `ingenieria-unificada` · **Fecha:** 12/12/2026, 14:56–18:10 CET

## 1. Resumen ejecutivo

FORJA absorbe OpenSpec y pasa a ser el único sistema de ingeniería. Dirección y los agentes operan
todo el ciclo con `forja` (adopción, cambios, especificaciones, plan, ejecución, sincronización y
archivo). OpenSpec 2.2.0 queda como componente interno fijado, que FORJA instala y aísla. Una única
skill (`forja`) sustituye a las 7 + 7 skills de OpenSpec. El avance de las tareas tiene una sola
autoridad (SQLite) y `tasks.md` se proyecta desde ella. La adopción y la migración son un solo
comando, determinista, idempotente y recuperable con Git, validado sobre clones aislados de Reparto
Bike 2 y CallejeroCAT sin tocar los originales.

La misión se ejecutó **con** FORJA: 24 tareas en la cola, 21 intentos automáticos (motor `shell`,
Claude y Codex), una espera real de cuota que `drive` resolvió solo, paralelismo entre ejecutores,
tres rondas de revisión independiente de Codex y una decisión de Dirección. La revisión final (REV3)
declara la versión publicable tras dos correcciones, aplicadas y revalidadas.

## 2. Arquitectura anterior y nueva

| | v0.5.1 | v0.6.0 |
| --- | --- | --- |
| Sistemas de ingeniería por proyecto | FORJA + OpenSpec | FORJA (OpenSpec interno) |
| Interfaz | `forja mission` + `openspec …` + skills `openspec-*` | `forja setup/adopt/change/mission` + skill `forja` |
| Adopción | Protocolo FORJA + `openspec init`/skills | `forja adopt` + criterio del agente en ADOPTION |
| Estado de tareas | SQLite **y** casillas de `tasks.md` mantenidas a mano | SQLite; casillas enlazadas proyectadas con `forja change sync` |
| Archivo | Manual, con resumen reconstruido | `forja change archive` con puertas (validación, cola, casillas, esquema) |
| Instalación de OpenSpec | npm global, manual, telemetría activa | `forja setup`: versión fijada con lockfile, telemetría y estado global aislados |

## 3. Decisión sobre la integración tecnológica

Alternativa **A (dependencia interna gestionada) combinada con C (nativo parcial)**; **B
descartada** (D-032, D-033, [diseño D2](design.md)). Se reutilizan sin reescribir la validación
estricta, la guía de artefactos (`instructions`), la fusión de deltas y el archivo de OpenSpec. FORJA
implementa solo lo propio: el puente cambio ↔ misión, la adopción y migración, la skill y el
aislamiento. Mantener un fork de un CLI TypeScript con 13 dependencias contradecía D-002 sin
beneficio demostrado. La licencia MIT de OpenSpec lo permitía todo; npm conserva su aviso.

## 4. Funcionalidades absorbidas · dependencias conservadas · duplicaciones eliminadas

- **Absorbidas en la interfaz de FORJA:** crear, listar, mostrar, guiar, validar, consultar estado,
  sincronizar y archivar cambios; inicialización de proyectos (`--tools none`).
- **No expuestas:** `store`, `workset`, `view`, `context`, `doctor`, `feedback`, `update`,
  `config` y la generación de skills por herramienta. `forja openspec --` solo admite diagnóstico de
  lectura.
- **Dependencia conservada:** `@fission-ai/openspec` 2.2.0 (MIT), Node ≥ 22.20, lockfile con 66
  paquetes e integridad en `forja/change/vendor/`. El resto de FORJA sigue en Python estándar.
- **Duplicaciones eliminadas:** dos CLI y dos juegos de skills (→ una interfaz, una skill), dos
  protocolos de adopción (→ uno), casillas mantenidas a mano frente a SQLite (→ proyección), resumen
  de bloques en el handoff frente a la cola (→ el handoff solo guarda reservas), contexto de
  `config.yaml` con decisiones derogadas (A1 C9), regla «OpenSpec no se modifica ni se sustituye»
  (→ sustituida por D-032).

## 5. Nueva interfaz operativa

| Comando | Uso |
| --- | --- |
| `forja setup [--check]` | Instala o comprueba OpenSpec fijado |
| `forja adopt [RUTA] [--apply] [--json] [--allow-protected]` | Adopción, actualización y migración (0 al día · 1 pendiente · 2 conflicto · 3 precondición) |
| `forja change new\|list\|show\|instructions\|status\|validate` | Especificaciones y cambios |
| `forja change plan N --base-sha SHA [--write]` | Lote de la cola desde `tasks.md` |
| `forja change sync N [--write]` | Casillas enlazadas ← SQLite |
| `forja change archive N` | Archivo condicionado |
| `forja mission … start` | Cola, ciclos y medición del trabajo directo |

## 6. Procedimientos de adopción y migración

«Implementa FORJA en este proyecto» → el agente sigue [ADOPTION](../../../docs/ADOPTION.md):
`forja setup` (una vez por equipo), `forja adopt` (diagnóstico), rama de adopción, `--apply`,
resolución de lo que exige criterio (`PENDIENTE`, conflictos, desviaciones), validación y commit.
Escenarios: proyecto nuevo, proyecto con OpenSpec y proyecto con FORJA y OpenSpec. Rollback:
descartar la rama o revertir el commit. **RP2** (FORJA v0.3.0 + OpenSpec + cambio activo) y
**CallejeroCAT** (solo OpenSpec; sigue en espera hasta orden de Dirección) quedan preparados y
validados en clones; ninguno se ha modificado.

## 7. Validaciones realizadas

| Validación | Resultado | Evidencia |
| --- | --- | --- |
| Suite completa (motor, corte final) | 306 OK, 7 omitidas (privilegio de enlaces y pruebas opcionales) | `evidence/VAL4-UNIT.md` |
| Validación estricta con `forja change validate --all` | 10/10 | `evidence/VAL4-SPEC.md` |
| Recorridos integrales (operador, corte `9687b3b`) | 17 OK, 0 fallos, 1 omitido (6a: lo acredita esta misión) | `evidence/E2E-OPERADOR-FINAL.md` |
| Recorridos integrales (motor) | 10 OK, 0 fallos, 8 omitidos (ciclos: la guarda impide abrirlos dentro de un intento, DEF-13) | `evidence/VAL3-E2E.md` |
| Revisión independiente de Codex | REV: no publicable (4 P0) → REV2: no publicable → REV3: publicable tras REV3-1 y REV3-2, ambos resueltos | `review/` |

Los 14 recorridos de la orden §13 quedan cubiertos: adopción nueva, con OpenSpec (sintético y clon
de CallejeroCAT), actualización (sintética y clon de RP2), cambio y propuesta, misión desde el
cambio, ejecución, seguimiento, pausa y recuperación en un proceso nuevo, evidencias, sincronización
con conflicto, archivo con delta, historial, autoridad única y rollback. La ejecución con Claude y
Codex reales la acredita esta misión (§8).

## 8. Utilización efectiva de FORJA

| Clase | Medición | Detalle |
| --- | --- | --- |
| Motor (`shell`) | 12 min | 12 intentos: inventario A0, suites, validaciones y E2E (2 fallidos por el kit) |
| Ejecutores automáticos | 1 h 47 min (unión) · 1 h 54 min (suma) | Claude: A1, DOC, IMPL-ADOPT, FIX-ADOPT (40 min). Codex: IMPL-CHANGE, E2E-KIT, FIX-CHANGE, REV, REV2, REV3 (74 min) |
| Coordinador directo | **No medido por el motor** salvo REL2 (desde 17:57) | P0, DIS y MEAS se cerraron con el motor v0.5.1, sin `start`. Estimación por marcas observadas: preflight 14:56–15:05, diseño 15:03–15:08 (en paralelo a A1), MEAS 15:08–15:11, correcciones directas tras REV2/REV3 17:35–17:55 |
| Intervención humana | 1 decisión | Datos de cuota en el historial (D-036), unos 18 min de espera de respuesta |
| Espera de cuota | 37 min | IMPL-CHANGE bloqueada por la reserva QA de Codex; `drive` esperó la renovación (15:46) y continuó solo |

- **Delegaciones:** 10 tareas a ejecutores con brief y entregable verificable (4 Claude, 6 Codex).
- **Paralelismo efectivo:** REV ∥ E2E-KIT (Codex ∥ Codex, 7 min), REV2 ∥ VAL2-E2E; el coordinador
  trabajó en paralelo a la cola durante toda la misión (MEAS y DOC durante la espera de cuota).
- **Bloqueos:** 1 por cuota. **Reintentos automáticos:** 0 (todas las tareas con un intento).
  **Replanificaciones:** VAL-E2E y VAL2-E2E (kit) → VAL3-E2E; REL cancelada → REL2.
  **Recuperaciones:** espera y reanudación por cuota; 6 aperturas de `drive` (una detenida por el
  coordinador para registrar DOC; las demás por concesiones fijadas al abrir o por tareas fallidas).
- **Defectos encontrados por la propia misión:** 23 hallazgos de revisión (4 P0), una escritura
  global no prevista de OpenSpec (`projects.json`, corregida y limpiada con copia), la suite no
  hermética dentro de un intento (corregida), el ETA inicial optimista.

## 9. Consumo y duración

- **Duración real:** unas 3 h 15 min. **ETA inicial del coordinador:** 5–7 h. **ETA del motor:**
  «15:10, confianza baja» a las 15:08 (extrapoló 2 min de A1); después, «no disponible» la mayor
  parte del tiempo por falta de histórico comparable.
- **Cuota observada (Quota Monitor):** Claude 7d de 8 % a 17 % usado; Codex 7d de 14 % a 23 %. Las
  ventanas de 5 h se renovaron durante la misión (Codex estaba en reserva QA al inicio).
- **Tokens informados por los ejecutores:** Codex 18,1 M de entrada (17,5 M en caché) y 150 k de
  salida; Claude automático 218 k de salida, coste estimado a precio de lista 9,56 USD (no es un
  cargo: se usó la suscripción, verificada antes de cada lanzamiento).
- **Cambios:** 112 archivos, +9.644 / −3.389 líneas sobre v0.5.1.

## 10. Limitaciones

- Medición: el trabajo directo del coordinador solo se mide con `start` (disponible desde v0.6.0);
  las variaciones de cuota mezclan la sesión del coordinador y los ejecutores; los tokens de Claude
  automático no incluyen la sesión del coordinador.
- Técnicas (backlog): DEF-11 (ejecutor Claude limitado a su `cwd`: paralelismo reducido), DEF-12,
  DEF-13, DEF-14, DEF-15. Las referencias de evidencia que se editaron después (salidas de DOC e
  IMPL-ADOPT) aparecen como obsoletas en el informe de la cola; es esperado.
- RP2 y CallejeroCAT no se han actualizado (fuera del alcance de la orden).

## 11. Backlog

DEF-12 a DEF-15 y la actualización futura de la versión fijada de OpenSpec, en
[BACKLOG](../../../docs/BACKLOG.md). Notas para v0.7.0 en [ROADMAP](../../../docs/ROADMAP.md)
(sin desarrollo: no autorizado).

## 12. Publicación

Rama revisada `feat/ingenieria-unificada`, integrada en `main` con `--no-ff`. Tag `v0.6.0` y
release «FORJA v0.6.0» en `github.com/dibrandon/forja`. El SHA de integración publicado figura en
la release y en el historial del archivo de misión.

## 13. Cómo usar FORJA a partir de esta versión

Dirección solo invoca FORJA: «Implementa FORJA en este proyecto» para incorporar o actualizar un
proyecto, «Inicia …» para un trabajo nuevo y «Continúa la misión» para seguir. El agente elige el
nivel (corrección directa, cambio o misión), usa la skill `forja` y mantiene un único registro de
cada cosa. No hace falta instalar, configurar ni invocar OpenSpec.
