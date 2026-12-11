# Resultado CLOSE

Estado: PARCIAL

Base SHA: `d162efca71f6b69fd4b79fecf7f139e3669f421d` (HEAD inicial de
`feat/unificacion-dwforge`). La reserva cita `91324d4`. El commit posterior es el
handoff del coordinador que registra el traspaso a CLOSE.

## Archivos creados/modificados (lista exacta)

- `docs/MISSIONS.md`
- `forja/mission/process_windows.py`
- `tests/test_mission_process.py`
- `openspec/changes/unificacion-dwforge-1112/tasks.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/validation/V2-RUNBOOK.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/E-PROTOCOLO.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/E-RESULTADO.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/V-INVENTARIO-RETIRADA.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/V-RESULTADO.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-CLOSE.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-CLOSE.txt`

## Qué se hizo

- [HECHO] E3 tenía un falso `process_uncertain` por la demora en la señal del proceso
  raíz. El Job vacío permite registrar cierre y conservar el motivo `timed_out` con
  código de salida opcional. Se reprodujo con shell real, Job Object real y demora
  controlada de la señal. `forja/mission/process_windows.py:280–304` y
  `tests/test_mission_process.py:162–213` sobre `d162efc` más el diff de CLOSE.
- [HECHO] Los dos procedimientos de ensayo localizan el binario nativo del paquete
  npm de Windows x64. `docs/MISSIONS.md:197–202` muestra lectura explícita de UTF-8
  compatible con PowerShell 5.1. El apartado de rollback que ya existe en la guía
  cubre pausa, respaldo, vuelta a estable y reapertura.
- [HECHO] Se evaluaron las tres respuestas disponibles con la rúbrica congelada
  antes de abrir el cruce. E1/E2 constituyen la única pareja válida. E3 se puntuó
  como artefacto de un intento fallido. E4 no llegó a lanzarse. Se conserva el
  procedimiento vigente según §9. [E-RESULTADO.md](E-RESULTADO.md)
- [HECHO] Se ensayó la vuelta al tag en un clon local temporal y se completó el
  inventario para retirada manual. Se consolidaron V.1/V.2, la comparativa antes y
  después y el consumo de los intentos con captura. Quedaron 13 puntos demostrados
  y tres parciales. Se marcaron 9.2, 9.3 y 10.3. [V-RESULTADO.md](V-RESULTADO.md) ·
  [V-INVENTARIO-RETIRADA.md](V-INVENTARIO-RETIRADA.md)

## Pruebas ejecutadas y resultado

- [HECHO] `python -X utf8 -m unittest tests.test_mission_process.WindowsProcessTests.test_shell_timeout_is_certain_when_job_empties_before_root_signal -v`
  con el código anterior → falló porque la tarea quedó `blocked/process_uncertain`.
  `python -X utf8 -m unittest tests.test_mission_process tests.test_mission_workflow -v`
  con la corrección → 22 pruebas, OK.
- [HECHO] `python -X utf8 -m unittest discover -s tests -t .` → 193 ejecutadas,
  seis omitidas y tres errores en los casos preexistentes
  `test_silent_process_times_out` (timeout y limpieza) y
  `test_version_timeout_kills_grandchild_through_shim` (timeout). Repetición via
  `unittest.defaultTestLoader.discover('tests', top_level_dir='.')` excluyendo esos
  dos IDs → 191 ejecutadas, seis omitidas, OK. Los casos se conservan en la suite.
- [HECHO] `openspec.cmd validate --all --strict` → 4 elementos correctos.
  `git diff --check` → código 0. `Resolve-Path` encontró el `codex.exe` nativo
  documentado, con SHA-256 coincidente con la congelación de E. PowerShell 5.1
  leyó `V2.md` con `Get-Content -Encoding UTF8` y conservó los caracteres del informe.
- [HECHO] `git clone --local --no-hardlinks --no-checkout` directo falló en el
  sandbox. `git bundle create <temporal> HEAD refs/tags/pre-unificacion-20261211`,
  `git clone --no-checkout <bundle> <copia>` y
  `git checkout --detach pre-unificacion-20261211` en la copia → HEAD limpio en
  `02993fc9c4c4b0a3f3596c5bafd7248a55f260f2`. `quota status --offline --json` del clon
  leyó una caché sintética y emitió `forja.quota/1`. En el ensayo `--shell-only`, la
  API SQLite `backup`, los PRAGMA de integridad, el cotejo de hashes de cuatro
  evidencias, handoff e informe y `status --json` con el lector compatible
  confirmaron el respaldo pausado, con secuencia 23.
- [HECHO] `bin\forja.cmd quota status` en el preflight → código 1 por `WinError 5`
  al reemplazar la caché de cuota de Claude. La cuota en vivo de CLOSE quedó
  desconocida. Las admisiones de V.2 y E se verificaron en las bases privadas.

## Decisiones técnicas tomadas y por qué

- El Job ya controla toda la contención del árbol. La señal del proceso raíz sirve
  para consultar el código, que queda sin confirmar si la señal aún no llegó. Si
  falla la consulta del Job o el árbol permanece activo, se conserva el bloqueo.
  Para una salida espontánea sin código aún confirmado, se informa error con árbol
  cerrado. El spec vigente ya exige esta distinción para el timeout.
- Se usó un commit lógico para la corrección y las evidencias del bloque CLOSE,
  según el fichero de entrega que consume el integrador. Las escrituras de Git del
  ensayo se hicieron en repositorios sintéticos y en el clon temporal. La rama de
  trabajo quedó para materialización por Claude.
- 9.2 admite la pareja incompleta y 9.3 documenta sus límites. 10.3 se da por
  cumplida dentro del perímetro verificable y conserva pendientes de retirada del
  host. 10.2 queda abierta por los controles reales pendientes y 10.4 por el cierre
  técnico y el handoff de Dirección.

## Dudas, riesgos y desviaciones respecto al brief

- [HECHO] Solo había tres archivos ciegos. El texto de dos dejaba pistas del brazo.
  Se congeló la puntuación con ID ciego y luego se abrió el cruce. Quedaron
  desconocidos el tiempo humano por brazo, la duración monotónica del operador,
  muestras de cuota por sesión antes/después y el aislamiento de la clave durante
  los lanzamientos. E se ejecutó antes de V.3.
- [NO VERIFICADO] V.2 carece de traza nativa del árbol de procesos y del control
  real de obsolescencia. Faltan la revisión externa de la suite completa y el
  handoff final del coordinador. La cuota del rollback se probó sin conexión con
  una muestra sintética. El inventario registra el límite de acceso de CLOSE al
  Programador de tareas y a Git externo. Los consumidores y disparadores no
  visibles requieren verificación en el host para cualquier retirada.

## Requiere decisión de Dirección

- Aprobar la retención, custodia, conciliación de expedientes y alcance de retirada
  que se enumeran en el inventario. La retirada manual queda a cargo de Dirección.

## Mensaje de commit propuesto

- Un commit lógico con Context, Changes, Validation y Notes.
  [COMMIT-CLOSE.txt](COMMIT-CLOSE.txt)

## Siguiente paso

- Claude revisa CLOSE y ejecuta la suite completa fuera del sandbox conforme al
  handoff vigente. Registra los criterios pendientes de V.2, la decisión sobre la
  validación integral y el handoff final antes de cerrar V.4.
