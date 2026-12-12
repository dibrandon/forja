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
| A Preflight | Claude | hecho | `feat/cierre-fundacional` · `D:/dev/forja` | este archivo | `9684326` | Liberada 12/12 |
| B Restricciones | Claude | hecho | ídem | AGENTS, CLAUDE, docs, plantillas | `9684326` | Liberada 12/12 |
| C1 A1 | Claude | hecho con límite (UAC pendiente de Dirección) | ídem | `openspec/changes/cierre-fundacional/a1/` | — | Liberada 12/12 |
| C2 Retirada DW Forge | Codex | hecho, integrado `3fcc91f` | `docs/cierre-retirada` | `…/retirada/` | `afa9e8a` | Liberada 12/12 |
| D Ejecutor Claude | Claude (revisión Codex) | hecho `9b224b7`, `d3107d0` | ídem | `forja/`, `tests/` | — | Liberada 12/12 |
| E Coordinación, cuota y ETA | Claude | hecho `9b224b7`, `ab4d65d` | ídem | `forja/`, `tests/` | — | Liberada 12/12 |
| F Cierre documental | Claude | hecho | ídem | docs, openspec | — | Liberada 12/12 |
| G Publicación | Claude (Codex sin impedimento, pero no necesario: D-015 no bloquea) | en curso | `main` | — | — | — |

### Estado

- Hecho: motor (ejecutor `claude`, coordinador CAS, `drive`, política de reserva, ETA, esquema
  v2), revisión de Codex con correcciones, relevo real Codex→Claude, A1 con DW Forge denegado
  por ACL y los tres ejecutores, procedimiento de retirada, decisiones D-022–D-029, inventario de
  restricciones, backlog, notas de v0.5.0. Suite 235 OK (3 omitidas); OpenSpec 10/10.
- Pendiente de Dirección: una UAC para `a1/a1_admin.ps1` (A1 integral); ejecución de la retirada
  de DW Forge (`retirada/PROCEDIMIENTO-RETIRADA.md`) tras A1.
- Registros privados: `D:\dev\forja-misiones\cierre-fundacional\` (e2e-claude, e2e-relay, a1*, logs).
- Punto exacto de continuación: integrar en `main`, push, tag `v0.5.0`, release e informe final.
<!-- forja:end mision-activa -->

## Historial

- 12/12/2026 11:40 · Bloques A–F terminados; preparación de la publicación.
- 12/12/2026 11:05 · UAC de A1 cancelada; A1 sin elevar con ACL de usuario.
- 12/12/2026 10:40 · Claude Code asume la coordinación; tag `pre-cierre-20261212`; rama
  `feat/cierre-fundacional`.
