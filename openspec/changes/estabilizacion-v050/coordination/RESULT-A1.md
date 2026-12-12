# Resultado A1

Estado: COMPLETADO como kit. El veredicto de independencia corresponde a A1-RUN.

Base SHA: `77f9f3473d0dd36efd761a13c8d6670632e31e5d` observado en el worktree y
exportado en el ensayo. La referencia P0 declara `31efd084ac1e4535f814c4f5b96b59c027c545b7`
como base y ambos SHA pertenecen al historial de la rama. El kit registra el HEAD efectivo
de cada ejecución.

## Archivos creados

- `openspec/changes/estabilizacion-v050/validation/a1_run.py`
- `openspec/changes/estabilizacion-v050/validation/a1_trace.py`
- `openspec/changes/estabilizacion-v050/validation/a1_windows.py`
- `openspec/changes/estabilizacion-v050/validation/a1_workload.py`
- `openspec/changes/estabilizacion-v050/validation/a1_inventory.ps1`
- `openspec/changes/estabilizacion-v050/validation/A1.md`
- `tests/test_a1_trace.py`
- `openspec/changes/estabilizacion-v050/coordination/RESULT-A1.md`
- `openspec/changes/estabilizacion-v050/coordination/COMMIT-A1.txt`

## Qué se hizo

- [HECHO] `a1_run.py --out <dir>` ejecuta la misión con el motor exportado y escribe
  `A1-EVIDENCIA.json` y `A1-EVIDENCIA.md`, con códigos 0, 1 y 2 documentados.
  La misión encadena shell, cierre manual por el script y validación shell.
  El kit incluye inventario en lectura y controles de acceso al legado.
  `validation/a1_run.py:341,385` y `validation/a1_workload.py:52`, cambios de A1.
- [HECHO] El aviso de `a1.ready` se emite desde el propio hook y se coteja
  con cada arranque Python observado por Win32. La comprobación exige concordancia con
  el total del Job y su cierre. `validation/a1_run.py:139`, `validation/a1_trace.py:199`
  y `validation/a1_windows.py:186`, cambios de A1.

## Pruebas ejecutadas

| Comprobación | Resultado observado |
| --- | --- |
| `python -B -X utf8 -m unittest -v tests.test_a1_trace` | [HECHO] 8 de 8. Incluye aperturas correctas y fallidas en un hijo Python, detección y bloqueo, cobertura y veredictos. |
| Ensayo sintético de `run_case` con `git archive`, el CLI real y dos controles temporales propios (directorio y handle de archivo) | [HECHO] Pasada limpia completa, con `S`, `M` y `V` en `completed`. Python 19/19, 19 `conhost.exe` de System32, 38 procesos en el Job y cero activos al finalizar. 2.326 eventos `open`, 34 `sqlite3.connect` y 14 `subprocess.Popen`. |
| Mismo ensayo, intentos LPAC y AppContainer | [HECHO] `CreateProcessW` devolvió WinError 87 en el sandbox de Codex en ambos casos. Se observaron cero arranques aislados. |
| `inspect_windows` en temporal propio | [HECHO] El script devolvió diagnósticos estructurados. `Get-ScheduledTask` devolvió `MethodInvocationException` y la consulta CIM `CimException` en el sandbox. |
| Ensayo de `main --out` con medición simulada como inconclusa | [HECHO] Se crearon ambos archivos del contrato y coincidieron con el código de salida 2. |
| `openspec.cmd validate --all --strict` | [HECHO] 6 válidos de 6. |
| `python -B -X utf8 -m unittest discover -s tests -t .` | [HECHO] 201 casos, 6 omitidos y 3 errores de 2 casos. Ambos casos se reprodujeron en la suite base de 193 casos, antes de añadir las pruebas de A1. |
| `git diff --check` | [HECHO] Código 0 para cambios rastreados. Los archivos de A1 permanecen sin stage. |

Los casos existentes son `test_silent_process_times_out` de `tests.test_claude_usage`
(timeout y error adicional de limpieza con WinError 32) y
`test_version_timeout_kills_grandchild_through_shim` de `tests.test_codex` (timeout).
La suite completa sigue pendiente de confirmación en el entorno del integrador.

## Decisiones técnicas

- El guardián de FORJA arranca con `-E -s`, así que la copia privada de la biblioteca de
  CPython contiene el `sitecustomize` que instala el hook. Ver
  `forja/mission/process_windows.py:138-156` en `77f9f34`.
- Los eventos Win32 identifican incluso procesos de consola efímeros y las imágenes que
  cargan. La contabilidad del Job sirve de contraste. Las sondas de lectura se marcan
  como controles y se ejecutan sin leer contenido.
- Se prueba primero LPAC y después AppContainer si procede, con un SID sin perfil y
  permisos únicamente en el temporal propio. El resultado exige rechazo del sistema
  operativo y outputs idénticos entre pasadas.
- Se omite la tarea Codex opcional para mantener la prueba sin credenciales, sesión,
  red ni consumo de cuota. La cobertura se limita al recorrido shell y manual.

## Dudas, riesgos y desviaciones

[NO VERIFICADO] El ensayo usó controles sintéticos. Quedan pendientes el inventario del
host y la denegación del DW Forge original durante una ejecución completa de A1-RUN.
La parte nativa cubre procesos e imágenes. La E/S nativa de datos, el IPC, los alias
fuera de los controles y los objetos invisibles para la cuenta quedan fuera de la
observación. El kit emite 2 cuando sus controles obligatorios fallan.

## Requiere decisión de Dirección

Ninguna para entregar el código. A1-RUN aporta la evidencia para decidir sobre la
independencia del recorrido probado.

## Mensaje de commit propuesto

`test(mission): add the A1 DW Forge independence kit`. Cuerpo completo con
Context, Changes, Validation y Notes en [COMMIT-A1.txt](COMMIT-A1.txt).
El árbol contiene además `evidence/P0-PREFLIGHT.md`, preexistente a este bloque.

## Siguiente paso

El integrador repite la suite fuera del sandbox y materializa el commit. A1-RUN ejecuta
el [contrato documentado](../validation/A1.md) y registra el veredicto del host.
