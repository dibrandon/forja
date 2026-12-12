# Ciclo de ingeniería de FORJA

Documento canónico. FORJA es el único sistema de ingeniería de un proyecto adoptado: va de la
necesidad al archivo y al conocimiento ([D-032](DECISIONS.md)). La adopción está en
[ADOPTION.md](ADOPTION.md), la cola en [MISSIONS.md](MISSIONS.md), la coordinación en
[COLLABORATION.md](COLLABORATION.md) y Git en [GIT-WORKFLOW.md](GIT-WORKFLOW.md).

## Etapas y artefactos

Las rutas `proposal.md`, `design.md`, `tasks.md` y `specs/` de un cambio viven en
`openspec/changes/<cambio>/` del proyecto.

| Etapa | Artefacto (autoridad) | Interfaz | Cuándo |
| --- | --- | --- | --- |
| Necesidad | Origen citado en `proposal.md` o en el encargo | — | Siempre |
| Definición | `proposal.md` | `forja change new`, skill `forja` | Niveles 1 y 2 |
| Especificación | Deltas `specs/<capacidad>/spec.md` | `forja change instructions specs` | Si cambia comportamiento especificado |
| Diseño | `design.md` | `forja change instructions design` | Nivel 2, o riesgo o arquitectura |
| Planificación | `tasks.md` (qué) y cola SQLite (cómo y quién) | `forja change plan`, `forja mission init` y `add` | Plan: niveles 1 y 2. Cola: nivel 2 |
| Ejecución | Git | `forja mission run` o `drive`, o trabajo directo | Siempre |
| Pruebas y revisión | Evidencias verificables (con SHA-256 en SQLite o en el commit) | `Validation` del commit, tareas `shell` | Siempre |
| Integración | `main`, con `--no-ff` | [Flujo Git](GIT-WORKFLOW.md) | Siempre, con autorización |
| Publicación | Autorización en «Misión activa» y remoto | [Flujo Git](GIT-WORKFLOW.md) | Solo con autorización |
| Sincronización y archivo | `openspec/specs/` y `openspec/changes/archive/` | `forja change sync`, `forja change archive` | Niveles 1 y 2 |
| Conocimiento | [knowledge/](knowledge/README.md), DECISIONS, BACKLOG | — | Cuando se adquiere |

## Proporcionalidad

Se elige el nivel más bajo que cubra el trabajo.

| Nivel | Cuándo | Qué exige | Autoridad del avance |
| --- | --- | --- | --- |
| **0 · directo** | Corrección acotada sin cambio de comportamiento especificado | Rama, prueba y commit. Sin cambio ni cola | El commit |
| **1 · cambio** | Cambia comportamiento o hay que coordinar varios pasos | Cambio con `proposal.md`, deltas si procede y `tasks.md`. Sin cola | `tasks.md`: el agente marca las casillas |
| **2 · misión** | Varios bloques o agentes, ejecución desatendida, riesgo alto o arquitectura | Además, `design.md` y una cola | SQLite para las casillas enlazadas; nadie las marca a mano |

Si el alcance crece, se sube de nivel: `forja change plan` enlaza las casillas al abrir la misión.

## Interfaz

| Comando | Qué hace |
| --- | --- |
| `forja setup [--check]` | Instala o comprueba Node y el OpenSpec fijado |
| `forja adopt [RUTA] [--apply] [--json]` | Adopta, actualiza o migra un proyecto ([protocolo](ADOPTION.md)) |
| `forja change new NOMBRE [--description T]` | Crea un cambio |
| `forja change list [--specs]` y `show` | Consulta cambios y especificaciones |
| `forja change instructions ARTEFACTO --change N` | Guía para redactar un artefacto |
| `forja change status [N] [--mission ID] [--json]` | Artefactos, avance de la cola y deriva de `tasks.md` |
| `forja change validate [N\|--all]` | Validación estricta |
| `forja change plan N --base-sha SHA [--write]` | Genera el lote de la cola y enlaza las casillas |
| `forja change sync N [--mission ID] [--write]` | Marca las casillas enlazadas según SQLite |
| `forja change archive N [--mission ID]` | Archiva tras las comprobaciones |
| `forja mission …` | Cola de tareas ([guía](MISSIONS.md)) |
| `forja openspec -- ARGS` | Solo diagnóstico; fuera del flujo |

La misión de un cambio tiene por defecto **el mismo ID que el cambio** y su base es
`<FORJA_HOME>/missions/<id>/mission.sqlite3`. `--mission` y `--db` lo sustituyen.

## Autoridad por tipo de información

| Información | Autoridad | Derivados |
| --- | --- | --- |
| Comportamiento esperado | `openspec/specs/` y deltas del cambio | — |
| Diseño técnico | `design.md` | — |
| Qué hay que hacer | `tasks.md` | Lote generado por `plan` |
| Plan de ejecución, dependencias, ejecutor | SQLite | — |
| Estado de una tarea enlazada | SQLite | Casilla de `tasks.md`, mediante `sync` |
| Estado de una tarea no enlazada | Casilla de `tasks.md` | — |
| Coordinador vigente | Eventos de SQLite (con cola) o «Misión activa» (sin cola) | Línea en «Misión activa» |
| Alcance, autorizaciones, reservas | «Misión activa» | — |
| Implementación | Git | — |
| Resultados de pruebas | Evidencias con SHA-256 y `Validation` | Informes, que son instantáneas |
| Conocimiento | knowledge, DECISIONS, BACKLOG | — |

Una casilla se enlaza terminándola en `(forja: ID)` o `(forja: ID1, ID2)`. Está hecha cuando
todas sus tareas están `completed`. Una tarea `cancelled` no cuenta: enlaza la casilla con la
tarea que la sustituye.

### `plan`

- Cada casilla sin marcar y sin enlace produce una tarea (`T<sección>-<n>`, bloque `S<sección>`, agente y
  ejecutor `manual`, el SHA base indicado) en un lote JSON, por la salida estándar o `--output`.
- Con `--write` añade los enlaces a `tasks.md`. Repetirlo no duplica tareas.
- El coordinador ajusta ejecutores y salidas en el lote **antes** de `forja mission add`.

### `sync`

- Sin `--write` solo informa. Con `--write` marca `[x]` las casillas completadas en la cola y
  conserva el resto del archivo byte a byte.
- Nunca desmarca. Una casilla `[x]` con tareas sin completar es un **conflicto** (código 2): se
  resuelve en la cola (`complete`) o corrigiendo el enlace. Tras `cancel`, la casilla sigue
  abierta hasta enlazarla con la tarea sustituta. Un ID inexistente es un error.

**Casos frecuentes.** Un cambio de nivel 1 sin deltas (documentación, herramientas) declara
`skip_specs: true` en su `.openspec.yaml` para superar la validación estricta. Al subir a nivel 2
un cambio empezado, `plan` solo enlaza las casillas sin marcar: las ya marcadas siguen rigiéndose
por `tasks.md`. El delta de una capacidad nueva incluye `## Purpose`: al archivar, OpenSpec solo
lo lee al crear la capacidad (si falta, deja un marcador que la validación estricta rechaza).
- La base SQLite es local y privada: `tasks.md` es lo único versionado del progreso. Sincroniza y
  confirma al cerrar cada bloque y antes de archivar.

### `archive`

Archiva solo si la validación estricta pasa, las tareas enlazadas están completadas (con la base
localizada), `tasks.md` está sincronizado (si solo falta eso, lo hace antes) y no quedan casillas
abiertas. Fusiona los deltas en `openspec/specs/` y no permite omitir la validación. Como mueve
la carpeta del cambio, también mueve las evidencias que SQLite referencia: archiva con la cola
terminada y busca antes las rutas escritas en documentos y pruebas.

## Especificación, implementación y QA

Son tres cosas distintas. La especificación dice qué debe ocurrir; Git, qué se ha construido; la
aceptación la dan la evidencia de QA o la decisión del responsable. Pruebas en verde y casillas
marcadas no son aceptación: ningún agente registra como aceptado lo que corresponde a QA.

## OpenSpec, componente interno

FORJA usa [OpenSpec](https://github.com/Fission-AI/OpenSpec) por dentro para validar, guiar
artefactos, archivar y fusionar especificaciones ([D-033](DECISIONS.md)).

- `forja setup` instala, una vez por equipo, la versión fijada por el lockfile de
  `forja/change/vendor/` en `<FORJA_HOME>/openspec/<versión>`. Necesita Node ≥ 22.20, npm y red.
  `forja setup --check` informa sin escribir. No modifica configuraciones globales.
- El adaptador desactiva la telemetría, la comprobación de actualizaciones y el color.
- Si no hay una instalación de la versión fijada, `forja change` falla sin ejecutar nada e indica
  `forja setup`.
- **Nadie invoca `openspec` directamente** ni ejecuta `openspec init` o `update` en un proyecto.
  Una sola skill, `forja`, sustituye a las skills de OpenSpec.
- Cambiar de versión es una decisión con pruebas ([BACKLOG](BACKLOG.md)).

La curación de cada proyecto sigue en su `openspec/config.yaml` (contexto y reglas por artefacto).
Origen de esas reglas: [prácticas recuperadas](OPENSPEC-PRACTICES.md).
