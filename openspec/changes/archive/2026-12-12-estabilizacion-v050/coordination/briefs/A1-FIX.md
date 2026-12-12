# A1-FIX · Completar el entorno sin DW Forge del kit A1 (código)
Lee primero `openspec/changes/estabilizacion-v050/coordination/REGLAS-CODEX.md`, tu
`coordination/RESULT-A1.md` y la evidencia real `openspec/changes/estabilizacion-v050/evidence/A1/A1-EVIDENCIA.md`
(+ `.json`, solo lo necesario). Orden §4 A1.

La ejecución real (fuera del sandbox, sin admin) dio **veredicto 2**: el escenario `clean`
completó (0 indicios), pero `lpac` y `appcontainer` fallaron antes de arrancar con
`CreateProcessW` → `FileNotFoundError` winerror 2 en «native capture». Diagnostica la causa
(ruta del ejecutable o de la aplicación, ACL del intérprete/DLLs para el SID del contenedor,
directorio actual, variables, etc.) y corrígela **sin admin y sin modificar nada fuera del
directorio temporal de la prueba** (si hace falta conceder acceso a un intérprete, usa una
copia en el temporal en lugar de tocar ACL de `C:\Python314`). Si es imposible sin admin,
demuéstralo con el error exacto y deja el veredicto de entorno restringido como limitación
documentada; el escenario `clean` sigue contando. Mantén el contrato de `a1_run.py`. Pruebas.
Entrega `coordination/RESULT-A1-FIX.md` y `coordination/COMMIT-A1-FIX.txt`.
