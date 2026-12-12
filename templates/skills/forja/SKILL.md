---
name: forja
description: Ciclo de ingeniería de FORJA para Claude Code y Codex. Úsala ante cualquier trabajo de especificación, propuesta, cambio, diseño, tareas, misión o cola, adopción o actualización de FORJA, validación, sincronización o archivo de cambios, también cuando se pida «OpenSpec», «propose», «apply» o «archive».
---

# FORJA · ciclo de ingeniería

FORJA es el único sistema de ingeniería de este proyecto. OpenSpec es un componente interno que
usa `forja change`: tú no lo invocas.

Antes de empezar, lee `AGENTS.md`, `docs/FORJA.md` (datos y particularidades del proyecto) y
«Misión activa» del handoff. Las reglas del proyecto prevalecen sobre esta skill.

`forja` es el lanzador por ruta absoluta (no está en el PATH): `D:\dev\forja\bin\forja.cmd` en
PowerShell o cmd y `/d/dev/forja/bin/forja` en Git Bash. Metodología completa: FORJA
`docs/ENGINEERING.md`.

## Ciclo

| Etapa | Artefacto (autoridad) | Cuándo |
| --- | --- | --- |
| Necesidad | Origen citado en `proposal.md` o en el encargo | Siempre |
| Definición | `proposal.md` | Niveles 1 y 2 |
| Especificación | Deltas `specs/<capacidad>/spec.md` | Si cambia comportamiento especificado |
| Diseño | `design.md` | Nivel 2, o riesgo o arquitectura |
| Planificación | `tasks.md` (qué) y cola SQLite (cómo y quién) | Plan: niveles 1 y 2. Cola: nivel 2 |
| Ejecución | Git | Siempre |
| Pruebas y revisión | Evidencias verificables y `Validation` del commit | Siempre |
| Integración | `main` con `--no-ff` | Siempre, con autorización |
| Publicación | Autorización en «Misión activa» | Solo con autorización |
| Sincronización y archivo | `openspec/specs/` y `openspec/changes/archive/` | Niveles 1 y 2 |
| Conocimiento | `docs/knowledge/`, DECISIONS, BACKLOG | Cuando se adquiere |

Los artefactos de un cambio viven en `openspec/changes/<cambio>/`.

## Elegir el nivel

Elige el nivel más bajo que cubra el trabajo. Si el alcance crece, sube de nivel.

- **Nivel 0 · directo.** Corrección acotada sin cambio de comportamiento especificado: rama,
  prueba y commit. Sin cambio ni cola.
- **Nivel 1 · cambio.** Cambia comportamiento o hay que coordinar varios pasos:
  `forja change new`, `proposal.md`, deltas si procede y `tasks.md`. Sin cola. `tasks.md` es la
  autoridad del avance: marcas tú las casillas al verificarlas.
- **Nivel 2 · misión.** Varios bloques o agentes, ejecución desatendida, riesgo alto o
  arquitectura: además `design.md` y una cola (`forja change plan` y `forja mission`). SQLite es
  la autoridad de las casillas enlazadas.

Preguntas para decidir: ¿cambia algo que dicen `openspec/specs/`? (nivel 1 o más) ¿Hay más de un
bloque o agente, o se ejecuta sin supervisión? (nivel 2) ¿Ninguna de las dos? (nivel 0).

## Redactar artefactos

```text
forja change new NOMBRE --description "TEXTO"
forja change instructions proposal --change NOMBRE
forja change instructions specs --change NOMBRE
forja change instructions design --change NOMBRE
forja change instructions tasks --change NOMBRE
```

`instructions` devuelve la plantilla del artefacto con el contexto y las reglas de
`openspec/config.yaml`. Síguela para redactar. Si esa guía pide marcar casillas enlazadas, esperar
confirmación entre artefactos o usar comandos de OpenSpec, manda esta skill: FORJA decide.

## Autoridad del avance

- Una casilla enlazada termina en `(forja: ID)` o `(forja: ID1, ID2)`. **Nunca la marques a
  mano**: la marca `forja change sync NOMBRE --write` cuando todas sus tareas están `completed`
  en SQLite. Una tarea `cancelled` no cuenta: enlaza la casilla con la que la sustituye.
- Las casillas sin enlace (nivel 1) sí las marcas tú, solo con evidencia real.
- Un `[x]` cuyas tareas no están completadas es un conflicto: se resuelve en la cola
  (`complete`) o corrigiendo el enlace, nunca desmarcando a ciegas. Tras `cancel`, enlaza la
  casilla con la tarea sustituta.
- Un cambio de nivel 1 sin deltas declara `skip_specs: true` en su `.openspec.yaml`.
- La base SQLite es local: sincroniza y confirma `tasks.md` al cerrar cada bloque y antes de
  archivar.

## Comandos

| Comando | Para qué |
| --- | --- |
| `forja change list [--specs]` · `show NOMBRE` | Consultar cambios y especificaciones |
| `forja change status [NOMBRE] [--json]` | Artefactos, avance de la cola y deriva de `tasks.md` |
| `forja change validate NOMBRE` · `--all` | Validación estricta (antes de integrar y de archivar) |
| `forja change plan NOMBRE --base-sha SHA [--write]` | Lote de la cola desde `tasks.md`; `--write` enlaza las casillas |
| `forja change sync NOMBRE [--write]` | Casillas enlazadas según SQLite; sin `--write` solo informa |
| `forja change archive NOMBRE` | Archiva tras validar, comprobar la cola y las casillas; fusiona los deltas |
| `forja mission init ID --manifest F` · `add ID --file F` | Registrar la misión y el lote (ajusta antes ejecutores y salidas) |
| `forja mission status ID [--json]` · `report ID` | Estado, causas de espera e informe |
| `forja mission run ID` · `drive ID` | Ejecutar ciclos de la cola, con concesiones `--allow-claude/--allow-codex` |
| `forja mission start ID TASK` · `complete ID TASK --evidence P` | Medir y cerrar una tarea manual |
| `forja mission coordinator ID --set AGENTE` | Asumir o transferir la coordinación |
| `forja adopt [RUTA] [--apply] [--json]` | Adoptar, actualizar o migrar un proyecto a FORJA |
| `forja setup [--check]` | Instalar o comprobar el OpenSpec fijado (una vez por equipo) |

La misión de un cambio usa por defecto el mismo ID que el cambio. Antes de lanzar o delegar
trabajo: `forja quota check claude` o `forja quota check codex` (código 0 para lanzar).

## Adopción

«Implementa FORJA en este proyecto» sigue FORJA `docs/ADOPTION.md`: `forja adopt` diagnostica
(sin escribir), `forja adopt --apply` aplica la parte determinista en la rama de adopción con el
árbol limpio, y tú resuelves lo que exige criterio (`PENDIENTE`, conflictos, desviaciones).
Códigos: 0 al día, 1 cambios pendientes, 2 conflictos que exigen decisión, 3 precondición
incumplida. No adoptes proyectos protegidos sin orden expresa de Dirección.

## Especificación, implementación y QA

Son tres cosas distintas: las specs dicen qué debe ocurrir; Git, qué se ha construido; la
aceptación la dan la evidencia de QA o la decisión del responsable. Pruebas en verde y casillas
marcadas no son aceptación: nunca registres como aceptado lo que corresponde a QA. Lo no
comprobado se declara no comprobado.

## Prohibido

- Invocar `openspec` directamente. `forja openspec -- ARGS` existe solo para diagnóstico.
- Ejecutar `openspec init`, `openspec update` u `openspec config` en un proyecto o en el equipo.
- Instalar o regenerar skills de OpenSpec: esta skill las sustituye.
- Archivar moviendo carpetas a mano o con `--no-validate`: solo `forja change archive`.
- Editar a mano el bloque `version` de `docs/FORJA.md` o los bloques `agents` y `claude`: los
  gestiona `forja adopt`.
