## Why

Dirección (11/12/2026) acepta la unificación (D-021) pero no considera FORJA estabilizada para un
proyecto de producción. Hay que cerrar la validación pendiente (independencia de DW Forge,
bloqueo por información obsoleta, handoff de Dirección), auditar y corregir el motor de
misiones, medir el consumo de contexto, investigar la automatización de Claude y preparar
v0.5.0-rc.1, usando el propio motor de FORJA para gestionar la misión.

## What Changes

- Evidencias reales de independencia (A1) y de bloqueo por referencia obsoleta (A2).
- Correcciones de defectos reales del motor `forja mission` (B), con pruebas.
- Documentación de versión v0.5.0-rc.1 (changelog, instalación, actualización, operación,
  rollback, limitaciones, matriz de capacidades).
- Sin cambios de arquitectura ni nuevas dependencias.

## Impact

`forja/mission/*`, `tests/`, `docs/`, `CHANGELOG.md`, `forja/__init__.py`. Deltas de
especificación solo si B cambia comportamiento especificado.
