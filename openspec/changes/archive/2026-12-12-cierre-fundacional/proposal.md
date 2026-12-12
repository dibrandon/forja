## Why

La orden definitiva de Dirección del 12/12/2026 ([ORDEN-DIRECCION.md](ORDEN-DIRECCION.md)) cierra
la construcción fundacional de FORJA y lo libera para trabajo real. Pide resolver la asimetría
Claude–Codex, permitir la coordinación bidireccional y el relevo sin Dirección, flexibilizar la
cuota por misión, estimar el fin de las misiones (adenda ETA), cerrar A1, preparar la retirada
de DW Forge y publicar v0.5.0.

## What Changes

- Ejecutor automático `claude` (`claude -p` bajo el supervisor común), con suscripción verificada
  antes de cada lanzamiento y perfil de permisos restringido (D-023).
- Coordinador único registrado en SQLite con transferencia compare-and-swap (D-024).
- `drive`: ciclos finitos encadenados que esperan la renovación de cuota.
- Política de recursos por misión (`reserve_percent`, `reserve_priority`); un bloqueo por cuota
  detiene solo su tarea (D-025).
- ETA determinista en `status` y `report` (D-029). Esquema SQLite v2.
- Normativa: auditoría de restricciones, decisiones D-022–D-029, backlog, A1 y retirada.

## Impact

`forja/mission/*`, `forja/quota/service.py`, `tests/`, `docs/`, `AGENTS.md`, `CLAUDE.md`,
`templates/project/AGENTS.md`, `CHANGELOG.md`, versión 0.5.0. Sin dependencias nuevas.
