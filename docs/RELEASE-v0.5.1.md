# FORJA v0.5.1 · versión estable

Dirección aceptó el cierre de la retirada de DW Forge el 12/12/2026. Esta versión incorpora
el cierre de DEF-09 y el archivo de OpenSpec `cierre-fundacional`. La actualización del
ejecutable se limita a declarar `forja 0.5.1`. [D-031](DECISIONS.md) · [Changelog](../CHANGELOG.md).

## DEF-09 · Cierre aceptado

La recuperación de A1 retiró 76.248 ACE Deny residuales y comprobó los 87.978 objetos.
Se cotejaron las cuatro DACL raíz con el respaldo anterior al incidente. Las instantáneas de la
reparación acreditan que se conservaron los propietarios, el grupo, los indicadores de la DACL
y las demás ACE observadas. El estado original de los descendientes queda indeterminado donde
A1 carecía de evidencia previa. El expediente conserva las comprobaciones y el resultado de la
retirada física posterior. [Auditoría de recuperación](../openspec/changes/archive/2026-12-12-cierre-fundacional/a1/AUDITORIA-RECUPERACION.md) ·
[Informe de retirada](../openspec/changes/archive/2026-12-12-cierre-fundacional/retirada/INFORME-RETIRADA.md).

## Instalación

Desde un checkout del repositorio autorizado, ejecuta `git fetch --tags origin` y
`git checkout v0.5.1`. Comprueba la versión con `bin\forja.cmd --version` en PowerShell o
`bin/forja --version` en Git Bash. Ambos lanzadores devuelven `forja 0.5.1`.
[Guía de instalación y actualización](ADOPTION.md#instalación-y-actualización-del-ejecutable).

## Mejoras futuras

El [backlog](BACKLOG.md#mejoras-de-eficiencia-cierre-de-i09-e-i10g-10) recoge la medición del
trabajo efectivo del coordinador cuando ejecuta tareas directamente y la mejora del ETA inicial
cuando todavía no hay histórico comparable.
