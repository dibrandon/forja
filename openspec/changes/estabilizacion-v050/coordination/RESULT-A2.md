# Resultado A2

**Estado** COMPLETADO para el kit. La acreditación de los siete puntos corresponde a A2-RUN fuera del sandbox.

**Base SHA** `d93062b68e7cf1ea0dbc6909289bb8f735ff027e` (`HEAD` inicial del worktree). La tarea A2b declara `31efd084ac1e4535f814c4f5b96b59c027c545b7` como base de la misión de estabilización. El kit registra por separado el SHA del motor y el del repositorio sintético de cada ejecución.

## Archivos

- `openspec/changes/estabilizacion-v050/validation/a2_run.py`
- `tests/test_a2_run.py`
- `openspec/changes/estabilizacion-v050/coordination/RESULT-A2.md`
- `openspec/changes/estabilizacion-v050/coordination/COMMIT-A2.txt`

## Qué se hizo y decisiones

- [HECHO] El kit crea un Git temporal y pone su SQLite y sus capturas fuera del Git, en el mismo directorio de ejecución. Usa `bin/forja.py` del worktree. Ejecuta P en un primer ciclo y da de alta X e Y después, lo que permite guardar el handoff vigente de X antes de alterar `P.txt`. X consume los bytes de P e Y consume la salida de X. `validation/a2_run.py:69-97,144-194`, cambios A2 sobre `d93062b`.
- [HECHO] Los informes comprueban el cambio de SHA-256, la identidad de la referencia registrada, el bloqueo de X, la espera de Y sin intento y la causa visible en `status` y `report`. Conservan el código de salida, stdout y stderr de cada comando. `validation/a2_run.py:46-66,110-141,231-251`, cambios A2 sobre `d93062b`.
- [HECHO] El kit exige que `resolve` rechace los bytes alterados. Repone los bytes originales, vuelve a ejecutar `resolve`, verifica la vigencia de la misma referencia y exige que el ciclo final complete P, X e Y con un intento cada una y los contenidos esperados. El proceso devuelve 0 si los siete puntos pasan. `docs/MISSIONS.md:111-115` en `d93062b` y `validation/a2_run.py:195-228,254-275`, cambios A2.

## Pruebas ejecutadas

| Comando | Resultado |
| --- | --- |
| `python -B -X utf8 -m unittest -v tests.test_a2_run` | [HECHO] Tres pruebas en verde. La prueba de recuperación usa la CLI, SQLite y los comandos de tarea reales, con la preparación de Git y el supervisor sustituidos. Las otras dos comprueban el veto ante un arranque indebido de Y en el informe y la emisión de ambas evidencias ante un fallo de preparación. |
| `python -B -X utf8 -m unittest discover -s tests -t .` | [HECHO] 206 casos, 6 omitidos y 3 errores en los dos casos de subprocesos ya documentados en el sandbox. `test_silent_process_times_out` agotó la espera y encontró `WinError 32` al limpiar. `test_version_timeout_kills_grandchild_through_shim` agotó la espera. |
| `openspec.cmd validate --all --strict` | [HECHO] 6/6 válidos. |
| `python -B -X utf8 openspec/changes/estabilizacion-v050/validation/a2_run.py --help` | [HECHO] Salida 0 y contrato `--out` disponible. |

## Riesgos y siguiente paso

- [NO VERIFICADO] La ejecución integral con Git temporal y supervisor nativo queda pendiente de A2-RUN. Con las pruebas de este bloque no se reprodujo ningún defecto del motor para B-FIX.
- A2-RUN ejecuta `python -X utf8 openspec/changes/estabilizacion-v050/validation/a2_run.py --out <dir>` con un directorio local fuera de Git, como requiere la base de FORJA. El kit deja allí `A2-EVIDENCIA.json`, `A2-EVIDENCIA.md` y un subdirectorio nuevo por intento con el Git, la base y las capturas.
- La decisión sobre los siete puntos queda a la espera de los informes de A2-RUN. Claude verifica la suite fuera del sandbox y materializa el commit a partir de [`COMMIT-A2.txt`](COMMIT-A2.txt). Los cuatro archivos quedan en el árbol de trabajo.
