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
| A0 | motor (`shell`) | `openspec/changes/ingenieria-unificada/evidence/A0-*` | Entregado 15:05 (`f1c6550`) |
| A1 | Claude automático | `openspec/changes/ingenieria-unificada/audit/` | Entregado 15:05 (`f1c6550`) |
| MEAS | Claude (coordinador) | `forja/mission/`, `tests/test_mission_claude.py`, `tests/test_mission_measure.py` | Entregado 15:11 (`bb20773`); `forja/mission/` sigue reservado al coordinador |
| IMPL-CHANGE | Codex automático | `forja/change/` (salvo `vendor/`), `forja/cli.py`, `tests/test_change_*.py`, `coordination/RESULT-IMPL-CHANGE.md` | — |
| IMPL-ADOPT | Claude automático | `forja/adopt*`, `forja/cli.py` (tras IMPL-CHANGE), `templates/`, `tests/test_adopt*.py`, `coordination/RESULT-IMPL-ADOPT.md` | — |
| DOC | Claude automático | `docs/` (salvo ROADMAP, RELEASE-*, PILOTO-GIT, QUOTA-MONITOR), `openspec/config.yaml`, `coordination/RESULT-DOC.md` | — |
| E2E-KIT | Codex automático | `openspec/changes/ingenieria-unificada/validation/` | — |
| REV | Codex automático (solo lectura) | `openspec/changes/ingenieria-unificada/review/` | — |
| VAL-* | motor (`shell`) | `openspec/changes/ingenieria-unificada/evidence/VAL-*` | — |

### Estado

- **ETA inicial del coordinador** (el motor no tiene histórico comparable): 5–7 h, fin estimado
  entre las 20:00 y las 22:00 del 12/12. Supuestos: Codex en reserva QA hasta las 15:45; bloques
  de implementación en serie por sus raíces de escritura.
- **Cuota observada** (cualitativa; sin cifras de uso en Git): 14:56 Claude disponible, Codex solo
  reserva QA hasta su renovación de las 15:45; 16:23 ambos disponibles.
- **Punto exacto de continuación:** `forja mission --db <base> status ingenieria-unificada`.
<!-- forja:end mision-activa -->

## Historial

- 12/12/2026 14:59 · Claude Code asume la coordinación. v0.5.1 verificado (tag, release y
  `origin/main` en `b6f69ca`); misión anterior cerrada sin reservas. Tag
  `pre-ingenieria-20261212`, rama y worktree creados. Hoja de ruta en `docs/ROADMAP.md`.
