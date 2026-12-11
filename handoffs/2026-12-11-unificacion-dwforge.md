# Misión · Unificación FORJA ← DW Forge (11/12/2026)

<!-- Archivo de misión que se actualiza en su sitio (handoffs/README.md). «Misión activa» es el
     punto de entrada para «Continúa la misión» y «Asume la coordinación». -->

<!-- forja:start mision-activa -->
## Misión activa

**Ninguna.** La misión de unificación FORJA ← DW Forge se cerró el 11/12/2026 a las 18:45.
Coordinó Claude Code. Integrada en `main` local con `--no-ff` y sin push.

- Resultado para Dirección:
  `openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/HANDOFF-DIRECCION.md`.
- Todas las reservas están liberadas.
- Decisiones pendientes de Dirección: retirada de DW Forge, push y versión, `claude -p`,
  capacidades de categoría 6 y repetición de E (ver el handoff).
- Rollback: tag `pre-unificacion-20261211` (`02993fc`) y `docs/MISSIONS.md`.
- Cuota al cierre (18:31): Claude 7 d 11 %, 5 h 91 %; Codex 7 d 59 %, 5 h 17 %.

<details><summary>Estado de trabajo al cierre (histórico)</summary>

- **Misión:** descongelación, consolidación y evolución de FORJA como sistema único.
  - Origen: «ORDEN DE DIRECCIÓN — Descongelación, consolidación y evolución de FORJA»
    (11/12/2026), adjunta en la conversación. Copia íntegra en
    `openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/ORDEN-DIRECCION.md`.
  - Antecedentes: I09 (expediente 05/09) e I10G
    (`D:\dev\forja-investigaciones\FORJA-INV-GRAFOS-MEMORIA-2026-12-11-i10g\`).
- **Objetivo:** FORJA será el único sistema de orquestación, coordinación, continuidad y
  ejecución de agentes. Integrar, sustituir o declarar obsoletas, con justificación, las
  capacidades útiles de DW Forge (`D:\dev\central-agentes-lab`). Incorporar las mejoras de I09 e
  I10G. Validar con una misión representativa de principio a fin, sin DW Forge.
- **Fuera de alcance:**
  - borrar o modificar DW Forge, ni su repositorio, bases de datos, backups o recursos (la
    retirada es exclusiva de Dirección);
  - cambios funcionales en RP2 o interferir con su QA;
  - LangGraph, Neo4j o GraphRAG;
  - inventar requisitos del Sprint 4.
- **Autorización de publicación:** NO. Sin push ni release. La integración en `main` se hace en
  local con `--no-ff` tras la validación.
- **Cuota (Dirección):** la autorización extraordinaria de Claude sigue vigente hoy, 11/12, con
  una reserva semanal mínima del 3 % y reinicio el 12/12 a las 03:00. Codex mantiene sus límites
  vigentes: reserva QA del 10 %, y por prudencia no se lanzan ejecuciones nuevas por debajo del
  30 % semanal.
- **OpenSpec:** `unificacion-dwforge-1112` (lo crea el bloque B).
- **Coordinador vigente:** Claude Code (Opus 5.5) desde el 11/12/2026 13:15.
- **Base:** `main` en `02993fc` (v0.4.0-rc.1). Punto de rollback: tag local
  `pre-unificacion-20261211`.
- **Topología:**
  - `D:\dev\forja` se queda en `main` como versión estable y supervisora (cuota, lanzador);
  - el desarrollo va en el worktree `D:\dev\worktrees\forja-unificacion`, rama
    `feat/unificacion-dwforge`;
  - Codex escribe sin commits y Claude los materializa (contingencia de GIT-WORKFLOW §8).
  - Desviación anotada: el handoff canónico vive en este worktree y no en el principal, porque
    la orden exige que la versión estable no se modifique a sí misma (§11).

### Bloques y reservas

| Bloque | Responsable | Estado | Depende de | Rama · worktree | Archivos reservados | Base SHA | Liberación |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P · preflight | Claude | hecho | — | feat/unificacion-dwforge · worktrees/forja-unificacion | este archivo | 02993fc | Liberado 11/12 13:25 |
| A · auditoría comparativa | Codex | hecho | P | idem | `openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/A-*` | 02993fc | Liberado 11/12 13:32 (`cb408fe`) |
| B · diseño + OpenSpec | Codex (Claude aprueba) | hecho | A | idem | `openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/**` | cb408fe | Liberado 11/12 13:44 (`08e9d2c`); aprobado por Claude con 2 ajustes (BRIEF-C-COMUN) |
| C1…C8 · implementación | Codex (Claude integra) | hecho | B | idem | módulos `forja/mission/*`, `tests/test_mission_*`, docs | db7cc8e | Liberado 11/12 17:45 (`c67e6db`…`00e6747`, 184 pruebas OK) |
| V1P · V.1 + kits | Codex | hecho | C | idem | `tests/test_mission_workflow.py`, `coordination/validation/*`, `E-PROTOCOLO.md` | 0a29d9d | Liberado 11/12 18:05 (`8312736`, 192 pruebas OK) |
| V.2 + E · ejecución real | Claude (operador, tarea manual M) | hecho | V1P | runner `8312736`; zona privada `D:\dev\forja-misiones\unificacion-dwforge-1112\` | `coordination/V2-EJECUCION.md`, `E-EJECUCION.md` | 8312736 | Liberado 11/12 18:20 (`91324d4`) |
| CLOSE · fix de timeout, E 9.3, V.3, V.4 | Codex | en curso | V.2, E | idem | según BRIEF-CLOSE | 91324d4 | — |

### Estado

- **Hecho:** preflight (11/12 13:15–13:18); auditoría A y diseño B integrados (`cb408fe`, `08e9d2c`).
  - FORJA `main` = `origin/main` = `02993fc`, limpio; 63/63 pruebas OK.
  - DW Forge `088d77b` limpio; ningún proceso ni tarea programada de DW Forge.
  - Procesos ajenos activos: piloto reparto-ia (no se toca).
  - Identidad `dibrandon` verificada (`git var`, `gh auth status`).
- **Pendiente:** A → B → revisión de Claude → implementación (C…) → validación integral → I09 e
  I10G → inventario de retirada, rollback y handoff final.
- **Evidencias:** línea base de pruebas: 63 OK en `02993fc`, 11/12 13:15.
- **Decisiones:** la unificación sustituye a D-001 (Dirección, 11/12/2026); se registrará como
  decisión nueva sin reescribir D-001.
- **Pendiente de decisión:** ninguna.
- **Bloqueos:** ninguno.
- **Punto exacto de continuación:** bloque CLOSE en marcha (`COMMIT=1 bash run-blocks.sh CLOSE`).
  Después, la revisión final de Claude, la actualización de este archivo, el merge `--no-ff` en
  `main` (local) y HANDOFF-DIRECCION.
- **Integración por bloque:** el script ejecuta la suite y OpenSpec fuera del sandbox. Si salen
  en verde, hace el commit con `Review: pending`; si salen en rojo, se detiene sin commit.
- **Cuota observada (11/12 13:15):** Claude 7 d 14 %, 5 h 93 %; Codex 7 d 80 %, 5 h 58 %
  (reinicio a las 16:49).

</details>
<!-- forja:end mision-activa -->

## Historial

- 11/12/2026 18:45 · CLOSE integrado (`118658d`, 193 pruebas OK). Handoff para Dirección. Cambio OpenSpec archivado. Merge local en `main`. Misión cerrada.

- 11/12/2026 18:20 · V.2 real completada (7/7 tareas, 3 Codex, M manual por Claude). E con una pareja válida y la segunda incompleta (timeout de E3 → defecto que se corrige en CLOSE).
- 11/12/2026 17:45 · C1–C8 integrados; prueba de humo de MISSIONS.md OK.

- 11/12/2026 13:50 · A y B entregados e integrados; diseño aprobado; arranca la implementación.
- 11/12/2026 13:15 · Claude Code asume la coordinación. Preflight hecho; worktree y tag de
  rollback creados.
