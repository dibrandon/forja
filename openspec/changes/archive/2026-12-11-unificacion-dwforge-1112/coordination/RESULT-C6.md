# Resultado C6

Estado: COMPLETADO
Base SHA: `b5217ead467cfa8b8f2358055ce0714f96cffd86` (`feat/unificacion-dwforge`)

## Archivos creados/modificados (lista exacta)

- Creado `forja/mission/runner.py`.
- Creado `tests/test_mission_runner.py`.
- Modificado `openspec/changes/unificacion-dwforge-1112/tasks.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-C6.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-C6.txt`.

## Qué se hizo

- [HECHO] C6.1 compone selección bajo lock, verificación del handoff, cuota, perfil,
  recibo persistido, permiso de un uso y cierre condicionado al par intento/run.
  Los veredictos 1 y 2 bloquean antes del claim. Cada tarea Codex recibe como máximo un
  intento por concesión en el ciclo, incluso con `all`. La prueba de cierre tardío conserva
  intacto el intento previamente cerrado.
  `forja/mission/runner.py:19,33,107`, `tests/test_mission_runner.py:54,89,190`
  sobre `b5217ea`.
- [HECHO] C6.2 recupera los huérfanos antes de admitir y mantiene el lock hasta que salen
  los ejecutores. Las pruebas ejercen límites de uno y dos, intervalos concurrentes con
  raíces disjuntas, espera por solapamiento, altas aplazadas, reintentos, espera manual
  y drenado ante pausa, bloqueo, fallo terminal e interrupción de la admisión.
  `forja/mission/runner.py:151`, `tests/test_mission_runner.py:215,236,260,285,313,340,362`
  sobre `b5217ea`.
- [HECHO] El circuito revalida insumos antes del claim y al completar. Persiste salidas
  declaradas verificadas, el estado observado del proceso, contadores Codex y metadatos
  de captura. El ensayo real de shell escribió una salida, registró su digest y acreditó
  el cierre del árbol al vencer el timeout de otra tarea.
  `forja/mission/runner.py:72,84,107`, `tests/test_mission_runner.py:150,169,393`
  sobre `b5217ea`.
- [HECHO] OpenSpec registra 6.1 y 6.2 completadas y el cambio en 12 de 23 tareas.
  `openspec/changes/unificacion-dwforge-1112/tasks.md:81,82` sobre `b5217ea`.

## Pruebas ejecutadas y resultado

- [HECHO] `python -X utf8 -m unittest tests.test_mission_runner` (0). Pasaron 20/20,
  incluido el proceso shell real en Windows y los casos sintéticos de Codex.
- [HECHO] `python -X utf8 -m unittest discover -s tests -t .` (1). 169 pruebas, cinco
  omisiones y tres errores en los dos casos de sandbox preexistentes.
  `tests.test_claude_usage.ClaudeUsageTest.test_silent_process_times_out` tuvo un timeout
  y un error de limpieza, y
  `tests.test_codex.AppServerClientTest.test_version_timeout_kills_grandchild_through_shim`
  tuvo un timeout. El pase complementario con `python -X utf8 -` y
  `unittest.defaultTestLoader.discover("tests", top_level_dir=".")` excluyó solo esos dos
  métodos y terminó con 162 aprobadas y cinco omitidas de 167 (0).
  Antecedente en `coordination/RESULT-C5.md` del cambio, en `b5217ea`.
- [HECHO] `openspec.cmd validate --all --strict` (0). Cuatro elementos válidos.
  `openspec.cmd instructions apply --change unificacion-dwforge-1112 --json` confirmó
  12/23 y el marcado de C6. PowerShell denegó el shim `.ps1`, por lo que se usó
  `openspec.cmd`.
- [HECHO] `git diff --check` (0).
- [HECHO] El `bin\forja.cmd quota status` inicial terminó con WinError 5 al reemplazar la
  caché de Claude. `bin\forja.cmd quota status --offline` devolvió 0. La lectura
  en línea quedó sin verificar. La prueba de admisión usó observaciones sintéticas.

## Decisiones técnicas tomadas y por qué

- [HECHO] `run_mission(store, *, allow_codex=(), execute=None, observe_quota=None,
  prove_end=None)` devuelve los códigos del diseño. Si conviven bloqueo y fallo
  terminal o cancelación, devuelve 2 para exponer el bloqueo persistido que exige
  resolución. El código 3 cubre el trabajo pendiente por pausa, concesión, cierre manual
  o alta durante el ciclo. `forja/mission/runner.py:141,151` sobre `b5217ea`.
- [HECHO] El coordinador del ciclo serializa las comprobaciones, el claim, el consumo
  del permiso y el envío al supervisor. El pool acotado conserva el paralelismo de
  ejecución y drena dentro del lock. Se usa una cualificación de contención por ciclo,
  obtenida al llegar a la primera admisión automática que la necesita. En Codex se
  consulta cuota antes de las sondas locales y se renueva tras preparar el perfil,
  para detectar caducidad durante las sondas. Se registra la decisión que determina el
  bloqueo o el claim. `forja/mission/runner.py:25,33,151` sobre `b5217ea`.
- [HECHO] El diagnóstico se guarda bajo `<base>.private/capture-<intento>/`, con
  `stdout.jsonl` para Codex o `stdout.log` para shell, y `stderr.log`. Se conservan
  ruta relativa al privado, SHA-256, bytes y truncado en `usage_json.captures`. Cada
  flujo tiene un límite de 1 MiB. La retención es local hasta limpieza explícita del
  operador. Si falla la escritura de capturas, el cierre registra el error y corta el
  reintento automático. `forja/mission/runner.py:84,107` sobre `b5217ea`.

## Dudas / riesgos / desviaciones respecto al brief

- [HECHO] La ejecución completa fuera del sandbox queda para el integrador por los dos
  casos de limpieza señalados en el brief común.
- [INFERENCIA] El orden garantizado es el de los claims y los envíos al supervisor.
  La planificación de Windows determina cuándo empieza a ejecutar código cada hijo
  admitido en raíces disjuntas. C3 devuelve el resultado del árbol al terminar.
- [INFERENCIA] Las referencias se comprueban en FORJA antes de entregar el encargo y
  al cerrar el intento. El ejecutable de confianza que abre directamente un archivo
  debe comprobar el digest en el momento de leerlo si necesita detectar cambios
  intermedios. `forja/mission/evidence.py:107` en `b5217ea`.
- [NO VERIFICADO] La inferencia Codex real y el circuito completo de CLI quedan para
  C7 y V. Los intervalos concurrentes se midieron con ejecutores inyectados. La
  ejecución real de shell y su timeout se ejercieron en Windows.

## Requiere decisión de Dirección

Ninguna.

## Mensaje de commit propuesto (Context/Changes/Validation/Notes)

Un commit lógico. Mensaje íntegro en [COMMIT-C6.txt](COMMIT-C6.txt).

## Siguiente paso

Claude valida la suite completa fuera del sandbox y materializa el commit. C7 puede
usar `run_mission` como entrada de `run` y mapear las causas de admisión `quota`,
`evidence`, `scope`, `profile`, `supervisor` y `process_receipt` al verificar
una resolución. Las reconciliaciones de proceso o efecto incierto siguen en C2.
