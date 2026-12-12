# P0 · Preflight y aceptación del plan (Claude Code, tarea manual, 11/12/2026 21:05)

| Comprobación | Resultado |
| --- | --- |
| Git | `main` en `15fcfd6` (20 commits locales sin push, sin cambios). Worktrees: principal (main), `forja-unificacion` (conservado) y `forja-estabilizacion` (esta misión). |
| Rollback | Tag `pre-estabilizacion-20261211` en `15fcfd6`. |
| Quota Monitor (20:51) | Claude 7 d 10 %, 5 h 82 %. Codex 7 d 59 %, 5 h 17 % (reinicio a las 21:54), reserva QA del 10 %. |
| Decisiones vigentes | D-021 (FORJA es el único sistema; sustituye a D-001). D-009/D-013 (Claude participa como tarea manual). D-019/D-020. |
| Handoff de unificación | `openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/HANDOFF-DIRECCION.md`: 13/16 demostrados, 3 parciales (puntos 10, 15 y 16); E inconclusa. |
| I09 / I10G / V1 / V2 / E | Revisados en el informe de unificación y en el expediente I10G. Las lagunas que asume esta misión son A1, A2, A3 y C. |
| OpenSpec | `openspec validate --all --strict`: 6/6. |
| Pruebas | 193 OK y 3 omitidas: `test_rejects_handoff_symlink_outside_project`, `test_rejects_actual_link_outside_task_scope` y `test_reported_obsolete_on_path_redirection`. Las tres necesitan crear enlaces simbólicos, y el entorno Windows no concede ese privilegio (sin admin ni modo desarrollador). Es una limitación del entorno, no un defecto. |
| RP2 | `615e188`, sin cambios. No se toca. |
| DW Forge | `088d77b`, sin cambios. No se toca. |
| Entorno | Sin admin: no hay Procmon ni WPR; A1 debe usar una alternativa equivalente y documentar su alcance. |

**Plan aceptado:** 32 tareas en la base de la misión. FORJA gestiona esta misión con su motor
estable (`main`) sobre el worktree. Esta misión es la «misión operativa» de la Fase E.
