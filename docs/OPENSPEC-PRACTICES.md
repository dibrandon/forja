# Prácticas OpenSpec recuperadas

Análisis de solo lectura del 06/12/2026 sobre Reparto Bike 2 (RP2,
`D:\dev\nuevo-reparto-v2\reparto-bike-2`) y el documento «Flujo de trabajo con OpenSpec»
(NensGo, 22/11/2026, propuesta pendiente de confirmación). OpenSpec es nuestra herramienta de
especificaciones; no se modifica ni se sustituye.

## Qué está comprobado

| Práctica | Evidencia |
| --- | --- |
| `openspec init` con skills para Claude Code (`.claude/skills`) y Codex (`.agents/skills`) | RP2; las skills de OpenSpec 2.2.0 son idénticas byte a byte a las generadas hoy en FORJA |
| La curación vive en `openspec/config.yaml`: `context` del proyecto, `rules` por artefacto y `operations` de apply/archive | RP2 `openspec/config.yaml` |
| Artefactos en español con encabezados estructurales y SHALL/MUST en inglés | RP2, 15 cambios |
| Ciclo propose → apply → archive, con archivo fechado (`archive/AAAA-MM-DD-nombre`) | RP2: 13 cambios archivados entre 02/12 y 06/12 |
| Cambios con nombre de tema y fecha corta (`operativa-0512`, `perimetro-0612`) | RP2 |
| La propuesta cita su origen y separa lo confirmado de lo pendiente | regla de RP2 aplicada en sus propuestas |
| La propuesta indica el agente responsable y los archivos reservados de cada bloque | regla de RP2 y briefs |
| Cada tarea termina con las pruebas que la verifican; sin datos reales como fixtures | regla de RP2 |
| Antes de archivar, la evidencia refleja el resultado real | regla de RP2, cierre de `operativa-0512` |
| Cada agente en su rama de bloque; si falta un dato, criterio pendiente con nombre | `operations.apply` de RP2 |

## Qué es solo propuesta (no comprobado)

Del documento de NensGo, sin piloto completado:

- Tamaños S/M/L según riesgo, con `design.md` solo en M y L.
- `review.md` dentro de la carpeta del cambio, con hallazgos P0–P3.
- Cuatro gates humanos (escenarios, diseño, merge, aceptación y despliegue).
- Guardarraíles por configuración: `permissions.deny` en Claude, `sandbox_mode` y
  `approval_policy` en Codex, subagentes revisores de solo lectura.
- `CLAUDE.md` con la línea `@AGENTS.md` (RP2 usa un enlace en texto que pide leer AGENTS.md).
- Traspaso de «una línea»: indicar solo el nombre del cambio al otro agente.

Se incorporan a la plantilla como opciones comentadas, no como reglas.

## Qué se ha retirado al generalizar

Referencias a Jira `REP`, Confluence `REPARTO`, NACEX, reglas R1–R10, glosario de expediciones,
PDF reales y roles propios de RP2. Quedan los principios que las motivaban: citar el origen, no
inventar datos, no usar datos privados en pruebas y no marcar como aceptado lo que corresponde a QA.

## Dónde se aplica

- FORJA: [openspec/config.yaml](../openspec/config.yaml).
- Plantilla para proyectos:
  [templates/project/openspec/config.yaml](../templates/project/openspec/config.yaml).
