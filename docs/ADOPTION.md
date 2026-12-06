# Incorporar FORJA a un proyecto

FORJA aporta herramientas, metodología y plantillas. Cada proyecto conserva sus propias
especificaciones, código, documentación y handoffs; FORJA no guarda copias de los proyectos.

**Estado (06/12/2026): ningún proyecto ha adoptado todavía FORJA.** RP2, NensGo, BrunoMath y
CallejeroCAT no se modifican hasta que el responsable lo autorice. Esta guía no se ha probado aún
en un proyecto real; el primer uso debe registrar qué sobra y qué falta.

## Qué se incorpora

| Pieza | Origen en FORJA |
| --- | --- |
| OpenSpec curado | `openspec init` oficial + [templates/project/openspec/config.yaml](../templates/project/openspec/config.yaml) |
| AGENTS.md y CLAUDE.md | [templates/project/AGENTS.md](../templates/project/AGENTS.md), [templates/project/CLAUDE.md](../templates/project/CLAUDE.md) |
| Quota Monitor | `D:\dev\forja\bin\forja.cmd` o `/d/dev/forja/bin/forja` (no se copia: se invoca) |
| Encargos, revisiones y handoffs | [templates/project/coordination/](../templates/project/coordination/), [templates/project/docs/HANDOFF.md](../templates/project/docs/HANDOFF.md) |
| Flujo Git y colaboración | Referencia a [GIT-WORKFLOW.md](GIT-WORKFLOW.md) y [COLLABORATION.md](COLLABORATION.md) |

## Pasos

1. **Rama** en el proyecto: `git switch -c chore/forja-adoption`.
2. **Identidad Git** según [GIT-WORKFLOW.md](GIT-WORKFLOW.md) §1, configurada en el repositorio.
3. **OpenSpec**: si el proyecto no lo tiene,
   `openspec init --tools claude,codex --language es --scope project`; después sustituir
   `openspec/config.yaml` por la plantilla y completar los `{{…}}`. Si ya lo tiene, fusionar a mano
   solo las reglas que falten.
4. **AGENTS.md / CLAUDE.md**: si existen, **no sobrescribir**; incorporar las secciones de la
   plantilla que falten (fuentes de verdad, reglas Git, modelo de colaboración, cuota). Si no,
   copiar las plantillas y completarlas. Mantener AGENTS.md normativo y breve.
5. **Handoff**: crear `docs/HANDOFF.md` desde la plantilla o adaptar el existente.
6. **Coordinación**: decidir dónde viven los briefs e informes (dentro de Git o en una carpeta de
   coordinación fuera de Git, sin datos personales) y copiar `BRIEF.md` y `REVIEW.md`.
7. **Cuota**: `forja quota doctor` en el equipo. La cuota de Claude se lee con `/usage` sin
   instalar nada; la statusline es opcional y se instala una sola vez por equipo, no por proyecto.
8. **Validar**: `openspec validate --all --strict`, la verificación propia del proyecto y un commit
   `chore(forja): adopt FORJA v0.2 conventions` con Validation real. Integrar con `--no-ff` solo
   con autorización.

## Qué se queda en cada proyecto

Especificaciones (`openspec/specs`, cambios), código, documentación de producto, evidencias,
handoffs operativos y su carpeta de coordinación. Las mejoras reutilizables que surjan se proponen
en FORJA `docs/knowledge/` con su evidencia.
