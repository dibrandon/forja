# Misión · Cierre fundacional y v0.5.0 (12/12/2026)

<!-- Archivo de misión que se actualiza en su sitio (handoffs/README.md). -->

<!-- forja:start mision-activa -->
## Misión activa

- Misión: `cierre-fundacional` · origen: orden definitiva de Dirección del 12/12/2026 y adenda de
  ETA, registradas en `openspec/changes/cierre-fundacional/ORDEN-DIRECCION.md`.
- Objetivo: terminar y liberar FORJA v0.5.0 estable (bloques A–H de la orden).
- Fuera de alcance: eliminar DW Forge (reservado a Dirección), funcionalidades del backlog §16,
  nuevas investigaciones de contexto, iniciar el Sprint 4 de RP2.
- Autorización de publicación: **SÍ**. Repositorio `dibrandon/forja`,
  `https://github.com/dibrandon/forja.git`, rama `main`, tag `v0.5.0` y release de GitHub, si el
  SHA supera pruebas fuera del sandbox, OpenSpec estricto, revisión de archivos publicados y
  coherencia de versión (orden §15).
- OpenSpec: `cierre-fundacional`.
- Coordinador vigente: Claude Code desde 12/12/2026 10:40.
- Base: `main` en `9684326`. Punto de recuperación: tag local `pre-cierre-20261212`.
- Rama de misión: `feat/cierre-fundacional` en `D:/dev/forja`.

### Bloques y reservas

| Bloque | Responsable | Estado | Rama · worktree | Archivos reservados | Base SHA | Liberación |
| --- | --- | --- | --- | --- | --- | --- |
| A Preflight | Claude | hecho | `feat/cierre-fundacional` · `D:/dev/forja` | este archivo | `9684326` | — |
| B Restricciones | Claude | en curso | ídem | AGENTS, CLAUDE, docs/*.md, templates/ | `9684326` | — |
| C1 A1 y enlaces | Claude | pendiente | ídem | `openspec/changes/cierre-fundacional/a1/` | `9684326` | — |
| C2 Retirada DW Forge | Codex | en curso | `docs/cierre-retirada` · `D:/dev/worktrees/forja-cierre-retirada` | `openspec/changes/cierre-fundacional/retirada/` | ver commit de apertura | — |
| D Ejecutor Claude | Claude | en curso | `feat/cierre-fundacional` | `forja/`, `tests/` | `9684326` | — |
| E Coordinación, cuota y ETA | Claude | en curso | ídem | `forja/`, `tests/` | `9684326` | — |
| F Cierre documental | Claude | pendiente | ídem | docs, openspec | — | — |
| G Publicación | Claude o Codex (§5 COLLABORATION) | pendiente | `main` | — | — | — |

### Estado

- Hecho: preflight. Git limpio en `9684326`; cuota 12/12 10:40: Claude 5 h 1 % y 7 d 2 % usado,
  Codex 0 % y 0 %. `claude -p` 2.1.346 verificado con `apiKeySource: none` (sesión OAuth de la
  suscripción, sin clave de API).
- Punto exacto de continuación: implementar ejecutor `claude` (`forja/mission/claude.py`) y
  migración de esquema v2.
<!-- forja:end mision-activa -->

## Historial

- 12/12/2026 10:40 · Claude Code asume la coordinación; tag `pre-cierre-20261212`; rama
  `feat/cierre-fundacional`.
