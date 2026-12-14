# Proposal · dev-mode-i14

## Why

Dirección amplió el 14/12/2026 la investigación DEV-MODE con I14 ([orden literal](ORDEN-DIRECCION.md)):
estudiar el ecosistema oficial de Ubuntu y Canonical para ingeniería agéntica e IA local, y decidir
con criterio qué partes previstas de FORJA podrían reutilizarse, simplificarse o delegarse en él. El
expediente DEV-MODE ([archivado](../archive/2026-12-14-dev-mode/RESUMEN-EJECUTIVO.md), D-037) no
evaluó estas tecnologías.

## What Changes

- Un informe, `research/I14.md`, que separa **hecho comprobado** [H], **estimación** [E] e
  **hipótesis** [Hip] y cita fuentes consultadas el 14/12/2026. Lo componen:
  - una matriz de evaluación (madurez, licencia, recursos, seguridad, dependencia, coste y
    alternativas);
  - un contraste con I04, I05, I06, I07, I08, I09, I12 e I13;
  - una tabla que clasifica cada pieza en reutilizar, simplificar, delegar o descartar;
  - la revisión de las estimaciones de portabilidad.
- Ningún cambio de comportamiento de FORJA (`skip_specs: true`). Nada se instala ni se ejecuta.
- v0.7.0 sigue congelada y no se lee su worktree.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

Ninguna.

## Impact

- Archivos nuevos: solo en `openspec/changes/dev-mode-i14/`. También se actualiza el handoff de
  la misión DEV-MODE.
- Nivel 1 de FORJA (cambio sin cola). Un solo agente, Claude Code, y lectura de fuentes públicas.
- Integración en `main`: solo con autorización de Dirección.
