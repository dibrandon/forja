# Proposal · dev-mode-i15

## Why

Dirección amplió el 14/12/2026 la investigación DEV-MODE con I15 ([orden literal](ORDEN-DIRECCION.md)).
Pide tres cosas:
- analizar una guía de posinstalación de Ubuntu Server 24.04 para IA local;
- contrastarla con nuestro hardware (ASUS ROG G513QR), Ubuntu 26.04 LTS y el expediente;
- diseñar cuatro perfiles de funcionamiento para un uso de estación de trabajo y servidor 24/7.

El expediente ([archivado](../archive/2026-12-14-dev-mode/RESUMEN-EJECUTIVO.md), D-037) tenía tres
perfiles (I10) y un protocolo (I13), pero no trataba la persistencia frente al reposo de la GPU, la
transición segura entre perfiles, la recuperación ni el consumo.

## What Changes

- `research/I15.md`: dictamen de cada recomendación de la guía (adoptar, adaptar, descartar o
  probar), contrastado con documentación oficial. Incluye los trece temas de la orden y los cuatro
  perfiles.
- `plan/MANIFIESTO.md` (versión 2) y `plan/PROTOCOLO-RENDIMIENTO.md` (versión 2): sustituyen a la
  versión 1 del manifiesto y al protocolo de I13 del expediente archivado. Los originales se
  conservan, con una nota que remite a la nueva versión.
- `plan/borradores/40-perfiles.sh`: borrador **no ejecutable** sin `DEVMODE_AUTORIZADO=si`.
- Ningún cambio de comportamiento de FORJA (`skip_specs: true`). Nada se instala ni se ejecuta.
  v0.7.0 sigue congelada.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

Ninguna.

## Impact

- Archivos nuevos en `openspec/changes/dev-mode-i15/`.
- Una nota de sustitución en el manifiesto y en I13 del expediente archivado.
- El handoff de DEV-MODE.
- Nivel 1 de FORJA (cambio sin cola). Integración en `main`: solo con autorización de Dirección.
