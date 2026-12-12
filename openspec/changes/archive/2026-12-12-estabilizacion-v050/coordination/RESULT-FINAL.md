# Resultado FINAL

**Estado** COMPLETADO para el borrador solicitado. Integración y aceptación a cargo de `I-FINAL2` y `Q2`.

**Base SHA** `31efd084ac1e4535f814c4f5b96b59c027c545b7` en la referencia de FINAL2. HEAD inspeccionado `b6c2ba5cb4c71b716914641ccf57be5d12754105`, rama `feat/estabilizacion-v050`.

## Archivos creados

- `openspec/changes/estabilizacion-v050/validation/MATRIZ-VALIDACION.md`
- `openspec/changes/estabilizacion-v050/INFORME-FINAL.md`
- `openspec/changes/estabilizacion-v050/coordination/RESULT-FINAL.md`
- `openspec/changes/estabilizacion-v050/coordination/COMMIT-FINAL.txt`

## Qué se hizo

- [HECHO] Cotejé los 16 puntos con la orden original, V.1/V.2, A1 y A2. Los puntos 1–15 tienen evidencia de ejecución real en los alcances indicados. El punto 15 queda acreditado por el informe de V.2 y el handoff de Claude en `19a51af`. Queda registrada la salvedad del formato ejecutivo frente a §14. El punto 16 sigue pendiente de prueba integral de independencia. [Matriz](../validation/MATRIZ-VALIDACION.md)
- [HECHO] Agregué SQLite con `mode=ro` y `driver.log` hasta la admisión de FINAL2. El informe incluye tiempo total y efectivo, espera, tokens, fallos, recuperaciones, intervenciones, comparación y criterios de aceptación. [Borrador](../INFORME-FINAL.md)

## Pruebas ejecutadas

| Comando o comprobación | Resultado |
| --- | --- |
| `python -B -X utf8 -m unittest discover -s tests -t .` | 218 casos en 86,378 s, 6 omitidos y 3 errores en `test_silent_process_times_out` y `test_version_timeout_kills_grandchild_through_shim`, ya documentados en el sandbox. `TimeoutExpired` en ambos y `WinError 32` al limpiar el primer fixture. |
| `python -B -X utf8 -` con `unittest.defaultTestLoader.discover('tests', top_level_dir='.')`, excluyendo esos dos métodos | 216 casos en 61,491 s, 6 omitidos, salida 0. |
| `openspec.cmd validate --all --strict` | 6 aprobados, 0 fallos, salida 0. |
| `python -X utf8 -` con `sqlite3.connect(..., uri=True)` y URI `mode=ro` | `quick_check` dio `ok`; `foreign_key_check` dio cero filas. Se cotejaron 16 filas de la matriz, enlaces relativos y agregados de intentos, evidencias, dependencias y eventos. |
| `Get-FileHash -Algorithm SHA256` sobre `evidence/INTEGRACION-F.txt` | Coincide con la referencia nativa de FINAL2. F registró 218 casos con 3 omitidos y salida 0 en el integrador. |
| `bin\forja.cmd quota status` | Salida 1, `PermissionError [WinError 5]` al reemplazar la caché dentro del sandbox. Se usaron observaciones de cuota registradas, con su alcance temporal. |

## Decisiones y límites

- Usé el evento 180 para una instantánea reproducible. El tiempo efectivo automático usa la unión de intervalos cerrados para contar una sola vez el paralelismo. Los dos cierres manuales carecen de duración de trabajo registrada. Las acciones de operador tienen atribución por rol cuando la secuencia lo permite; faltan identidades autenticadas para varias acciones.
- El expediente histórico de V.2 y las evidencias A1/A2 se examinaron como registros versionados. FINAL ejecutó las comprobaciones de la tabla y deja la aceptación técnica de la misión a Claude.
- La inspección de estado en RP2 y DW Forge devolvió `Permission denied`. La evidencia de preflight de ambos se conserva con su fecha. El gitlink de A2 ya aparecía con archivos sin rastrear en el repositorio anidado al comenzar. Su SHA coincide con el árbol y queda fuera de este bloque.

## Dirección e integración

**Decisión propuesta** GO CON CONDICIONES para un piloto supervisado, con aceptación en Q2, autorización expresa, alcance reversible y rollback ensayado. La retirada está condicionada a la prueba integral de A1 y a la conciliación del inventario.

**Mensaje de commit propuesto** [COMMIT-FINAL.txt](COMMIT-FINAL.txt).

**Siguiente paso** `I-FINAL2` valida e integra los cuatro entregables. Claude registra en `Q2` la aceptación, el SHA y su recomendación final.
