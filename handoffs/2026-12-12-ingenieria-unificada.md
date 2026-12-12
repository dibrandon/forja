# Misión · Ingeniería unificada · FORJA v0.6.0 (12/12/2026)

<!-- Archivo de misión que se actualiza en su sitio (handoffs/README.md). -->

<!-- forja:start mision-activa -->
## Misión activa

- **Misión:** `ingenieria-unificada` · origen: orden de Dirección «FORJA v0.6.0 · Un sistema, una
  metodología, un ciclo de ingeniería» y hoja de ruta ([ROADMAP](../docs/ROADMAP.md)), 12/12/2026.
- **Objetivo:** absorber OpenSpec en FORJA: una metodología, una interfaz, una adopción y un ciclo
  de ingeniería. **Fuera de alcance:** v0.7.0 y orden §15; Sprint 4 de RP2; modificar proyectos
  reales (solo copias aisladas y datos sintéticos).
- **Autorización de publicación:** SÍ (orden §16, Dirección, 12/12/2026): integración en `main`,
  push a `github.com/dibrandon/forja`, tag `v0.6.0` y release estable, sobre el SHA revisado y con
  pruebas en verde. Sin servicios ni costes nuevos.
- **Coordinador vigente:** Claude Code desde 12/12/2026 14:59 (registrado también en SQLite).
- **Base:** `main` en `b6f69ca` (v0.5.1) · recuperación: tag `pre-ingenieria-20261212`.
- **Rama · worktree:** `feat/ingenieria-unificada` · `D:\dev\worktrees\forja-v060`.
- **Motor:** FORJA estable v0.5.1 en `D:\dev\forja` (`main`, sin cambios durante la misión); la
  candidata se desarrolla en el worktree.
- **Cola:** misión `ingenieria-unificada`, base privada
  `D:\dev\forja-misiones\ingenieria-unificada\mission.sqlite3` (fuera de Git). Plan, dependencias,
  responsables y estado de cada tarea: `forja mission --db <base> status ingenieria-unificada`.
- **OpenSpec:** cambio `ingenieria-unificada` (sus casillas se sincronizan desde SQLite).

### Bloques y reservas

Las tareas y su estado viven en SQLite; aquí, solo la reserva de archivos por bloque.

| Bloque | Responsable | Archivos reservados | Liberación |
| --- | --- | --- | --- |
| P, B (DIS), REL | Claude (coordinador) | `handoffs/2026-12-12-ingenieria-unificada.md`, `docs/ROADMAP.md`, `AGENTS.md`, `CLAUDE.md`, `openspec/changes/ingenieria-unificada/` salvo lo reservado abajo | — |
| A0 | motor (`shell`) | `openspec/changes/ingenieria-unificada/evidence/A0-*` | — |
| A1 | Claude automático | `openspec/changes/ingenieria-unificada/audit/` | — |

### Estado

- **ETA inicial del coordinador** (el motor no tiene histórico comparable): 5–7 h, fin estimado
  entre las 20:00 y las 22:00 del 12/12. Supuestos: Codex en reserva QA hasta las 15:45; bloques
  de implementación en serie por sus raíces de escritura.
- **Cuota observada** 14:56: Claude 49 % 5h (reinicio 15:40), 8 % 7d; Codex 91 % 5h (solo
  reserva QA, reinicio 15:45), 14 % 7d.
- **Punto exacto de continuación:** `forja mission --db <base> status ingenieria-unificada`.
<!-- forja:end mision-activa -->

## Historial

- 12/12/2026 14:59 · Claude Code asume la coordinación. v0.5.1 verificado (tag, release y
  `origin/main` en `b6f69ca`); misión anterior cerrada sin reservas. Tag
  `pre-ingenieria-20261212`, rama y worktree creados. Hoja de ruta en `docs/ROADMAP.md`.
