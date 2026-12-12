# Resultado B-FIX

**Estado** COMPLETADO para los ocho FIX aprobados. Quedan la validación externa y el commit del integrador.

**Base SHA** `31efd084ac1e4535f814c4f5b96b59c027c545b7` en la referencia de la tarea. El trabajo partió de su descendiente `bbd83a74fba18f6a44261cf414cd7ac85e1f1ad8` en `feat/estabilizacion-v050`. Los SHA-256 de `research/B/APROBACION.md` y `evidence/INTEGRACION-A2-RUN.txt` coinciden con la referencia.

## Archivos creados o modificados

- `docs/MISSIONS.md`
- `forja/mission/cli.py`
- `forja/mission/db.py`
- `forja/mission/handoff.py`
- `forja/mission/plan.py`
- `forja/mission/process_windows.py`
- `forja/mission/quota.py`
- `forja/mission/report.py`
- `forja/mission/runner.py`
- `forja/mission/state.py`
- `forja/mission/store.py`
- `openspec/changes/estabilizacion-v050/.openspec.yaml`
- `openspec/changes/estabilizacion-v050/coordination/COMMIT-B-FIX.txt`
- `openspec/changes/estabilizacion-v050/coordination/RESULT-B-FIX.md`
- `openspec/changes/estabilizacion-v050/specs/mission-execution/spec.md`
- `openspec/changes/estabilizacion-v050/specs/mission-handoff/spec.md`
- `openspec/changes/estabilizacion-v050/tasks.md`
- `openspec/changes/estabilizacion-v050/validation/A1.md`
- `openspec/changes/estabilizacion-v050/validation/a1_run.py`
- `openspec/changes/estabilizacion-v050/validation/a1_trace.py`
- `openspec/changes/estabilizacion-v050/validation/a1_workload.py`
- `openspec/changes/estabilizacion-v050/validation/a2_run.py`
- `tests/test_a1_trace.py`
- `tests/test_a2_run.py`
- `tests/test_mission_db.py`
- `tests/test_mission_evidence.py`
- `tests/test_mission_process.py`
- `tests/test_mission_report.py`
- `tests/test_mission_runner.py`

## Correcciones y evidencia

Las referencias de código con cambios corresponden al worktree B-FIX sobre `bbd83a7`.

| FIX | Cambio | Regresión observada antes y después |
| --- | --- | --- |
| FIX-01 | El informe materializa SQLite y abre los archivos después de soltar la lectura. `forja/mission/report.py:135,252` | `test_slow_report_does_not_prevent_attempt_commit_or_cause_reexecution`. Antes, `database is locked` al confirmar el cierre. Después, el intento idempotente queda completado y un segundo ciclo conserva una sola invocación. |
| FIX-02 | Revalidación tras preparar el recibo, justo antes del ejecutor y después de recoger las salidas. Se registra la ruta y el motivo del bloqueo `evidence`. `forja/mission/runner.py:27,106` | Tres regresiones cambian el archivo en esos puntos. Antes, los dos primeros casos invocaban el ejecutor y el tercero completaba la tarea. Después, los tres bloquean. También se comprobó la resolución de un bloqueo previo a la ejecución con el archivo restaurado y margen de intentos. |
| FIX-03 | Un timeout no idempotente con árbol cerrado bloquea por `effect_uncertain`. El ciclo pasa de 1 a 2. `forja/mission/runner.py:142` | `test_ended_non_idempotent_timeout_blocks_for_reconciliation` observa el cambio de código, el estado persistido y una sola ejecución. El caso real confirma el recibo de cierre. |
| FIX-04 | Con Job vacío en salida normal, el supervisor espera hasta 250 ms la señal de la raíz. `forja/mission/process_windows.py:299` | `test_normal_exit_waits_briefly_for_root_signal_after_job_empties` observaba error ante una señal tardía. Después comprueba tanto la salida 0 como el vencimiento de la espera. El caso real del timeout de `118658d` pasó. |
| FIX-05 | `init` comprueba las reglas de todos los proveedores antes de crear la base. `forja/mission/db.py:348` | `test_invalid_quota_policy_leaves_no_database_and_allows_corrected_init` falla con el alta anterior y pasa con rechazo previo, seguido de alta corregida. |
| FIX-06 | `all` se reserva en altas nuevas de Codex. `forja/mission/plan.py:131` | `test_rejects_all_as_codex_task_id_without_rejecting_other_executors` falla con el alta anterior. Después rechaza el alta Codex y acepta ese ID para una tarea manual. |
| FIX-A2KIT | `--out` recibe los informes. La base, las capturas y el Git sintético usan un temporal independiente. El lector del informe admite CRLF. `validation/a2_run.py:110,266` | Antes, SQLite bajo Git abortaba `init`. Tras moverla, el recorrido real detectó un fallo del punto 5 al leer CRLF, reproducido en una segunda regresión. Después las dos regresiones y los siete criterios originales pasan. |
| FIX-A1TRIP | `denied` aplica el hook también a los controles sobre DW Forge y emite una conclusión funcional propia. `validation/a1_trace.py:136,176`, `validation/a1_run.py:308` | Antes faltaba el modo de denegación para controles y su criterio de cobertura. Después los casos sobre ambos árboles devuelven `PermissionError`, y una denegación en fase de misión invalida la conclusión funcional del fixture. |

## Pruebas ejecutadas

| Comando | Resultado |
| --- | --- |
| `python -B -X utf8 -m unittest -v <12 métodos de regresión indicados arriba>` | [HECHO] Fallo previo en los 12 casos antes de sus respectivos cambios. Después, 12/12. Se repitió FIX-01 con la versión del informe en `HEAD` cargada en memoria y reprodujo el bloqueo de cierre. |
| `python -B -X utf8 -m unittest -v tests.test_mission_process.WindowsProcessTests.test_shell_timeout_is_certain_when_job_empties_before_root_signal tests.test_mission_runner.MissionProcessIntegrationTest tests.test_mission_report tests.test_mission_evidence tests.test_a1_trace tests.test_a2_run` | [HECHO] 33 casos, 2 omitidos por permisos de enlaces, salida 0. |
| `python -B -X utf8 openspec/changes/estabilizacion-v050/validation/a2_run.py --out <temporal en el worktree>` | [HECHO] CLI real de la rama y supervisor Windows real. Salida 0, 7/7 criterios y 21 comandos observados. |
| `python -B -X utf8 openspec/changes/estabilizacion-v050/validation/a1_run.py --out <temporal en el worktree>` | [HECHO] Kit del worktree, motor exportado de `bbd83a7`. `clean` y `denied` completaron. En `denied`, 19/19 procesos Python auditados, ocho denegaciones deliberadas en controles y cero en fase de misión. El kit devolvió 2, con `WinError 87` en ambos arranques restringidos. |
| `python -B -X utf8 -m unittest discover -s tests -t .` | [HECHO] 218 casos, 6 omitidos y 3 errores en los dos casos de subprocesos ya documentados en el sandbox. `test_silent_process_times_out` agotó la espera y encontró `WinError 32` al limpiar. `test_version_timeout_kills_grandchild_through_shim` agotó la espera. |
| `openspec.cmd validate --all --strict` y `git diff --check` | [HECHO] Ambas salidas 0. OpenSpec validó 6 de 6 elementos. La tarea 1.4 quedó marcada y el progreso del cambio es 1/10. |
| `bin\forja.cmd quota status` | [HECHO] Salida 1. El reemplazo de la caché encontró `PermissionError: [WinError 5]` dentro del sandbox. Cuota actual desconocida. |

## Decisiones, riesgos y desviaciones

- El cotejo de archivos ocurre fuera de la transacción SQLite. Sigue existiendo un intervalo entre la última comprobación del archivo y el lanzamiento o el cierre. Si la comprobación previa al ejecutor falla con un intento ya reclamado, se conserva su número y se aplica su límite habitual.
- La espera de raíz de 250 ms se aplica en salida normal. El timeout conserva la confirmación de cierre con Job vacío incluso si falta la señal de raíz. Se documentaron estos comportamientos, los cambios de alta y los bloqueos en los deltas de OpenSpec. Se retiró `skip_specs`.
- [HECHO] A1 demuestra independencia funcional de los procesos Python del recorrido bajo denegación de las operaciones auditadas contra DW Forge. [NO VERIFICADO] El aislamiento de SO y la E/S nativa de `codex.exe`. Los fallos de arranque `WinError 87` y `WinError 2` del expediente siguen documentados en `validation/A1.md`. El `WinError 2` corresponde a la ejecución anterior.
- Los ensayos locales usaron temporales. Las entradas preexistentes del expediente A2 y la aprobación siguen en el árbol. Los cambios de B-FIX quedan disponibles para integración.

**Requiere decisión de Dirección** Ninguna para estos FIX. La aceptación de aislamiento a nivel de SO sigue pendiente.

**Mensaje de commit propuesto** [COMMIT-B-FIX.txt](COMMIT-B-FIX.txt).

**Siguiente paso** I-BFIX2 ejecuta la suite fuera del sandbox e integra el cambio. A1-RUN3 y A2-RUN3 registran las ejecuciones oficiales con el resultado integrado.
