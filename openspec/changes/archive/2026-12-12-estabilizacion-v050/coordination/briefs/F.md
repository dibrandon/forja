# F · Preparación de v0.5.0-rc.1 (código y documentación)
Lee primero `openspec/changes/estabilizacion-v050/coordination/REGLAS-CODEX.md` y la sección de la orden (`coordination/ORDEN-DIRECCION.md`) citada. Trabaja de forma autónoma; sin preguntas. Orden §9 completa.

Resuelve la discrepancia de versión (`forja/__init__.py` dice 0.3.0; la historia habla de
v0.4.0-rc.1): fija `0.5.0rc1` (PEP 440) donde corresponda y explica la historia en el changelog.
Crea/actualiza: `CHANGELOG.md`, instalación y actualización (en `docs/ADOPTION.md` o
`docs/INSTALL.md`/`docs/UPGRADE.md`, lo más simple), guía de operación (`docs/MISSIONS.md`),
rollback, limitaciones conocidas, matriz de capacidades verificadas (usa A1/A2 evidence,
B, C, D, CAP si están), estado de pruebas, deuda técnica, inventario de retirada actualizado
(de CAP). No hagas push, tag ni release. Entrega RESULT/COMMIT de F.
