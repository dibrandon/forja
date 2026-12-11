# Resultado C2

Estado: COMPLETADO
Base SHA: `c67e6db6992443dad07facdab208554fd02b7616`

## Archivos creados/modificados (lista exacta)

- Creado `forja/mission/lock.py`
- Creado `forja/mission/state.py`
- Creado `forja/mission/store.py`
- Creado `tests/test_mission_claim.py`
- Creado `tests/test_mission_state.py`
- Modificado `openspec/changes/unificacion-dwforge-1112/tasks.md`
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-C2.txt`
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-C2.md`

## Qué se hizo

- [HECHO] C2.1 adquiere un bloqueo no bloqueante de SO por base canónica y conserva el archivo
  adyacente. El claim revalida pausa, bloqueos, precedencias, prioridad y secuencia, límite de
  intentos, plazas y raíces disjuntas dentro de `BEGIN IMMEDIATE`. El intento, los insumos y los
  eventos se confirman juntos. Las altas posteriores al inicio esperan el siguiente ciclo.
  `forja/mission/lock.py:54`, `forja/mission/store.py:287,351` sobre `c67e6db`.
- [HECHO] C2.2 cierra por UUID de intento y de ciclo vigentes. Completar exige confirmación del
  fin del árbol y evidencias requeridas. La recuperación conserva los intentos interrumpidos,
  distingue fin incierto y efecto no repetible, y limita la readmisión automática a tareas
  idempotentes con margen y prueba positiva. Se verificaron también la pausa tras reabrir,
  la reconciliación, el descarte de resultados tardíos y la unicidad del cierre manual.
  `forja/mission/state.py:80,128,139`, `forja/mission/store.py:180,213,230,405` sobre `c67e6db`.
- [HECHO] OpenSpec registra 2.1 y 2.2 completadas y el cambio en 4 de 23 tareas.
  `openspec/changes/unificacion-dwforge-1112/tasks.md:30–31` sobre `c67e6db`.

## Pruebas ejecutadas y resultado

- [HECHO] `python -X utf8 -m unittest tests.test_mission_state tests.test_mission_claim` (código 0).
  22 pruebas pasaron en Windows con Python 3.14.0. Los procesos independientes comprobaron
  exclusión por ruta alternativa y liberación al salir el dueño con `os._exit`. Los fallos
  inyectados al escribir eventos confirmaron rollback de tarea, intento, insumos y evidencias.
  `tests/test_mission_claim.py:48,68,116`, `tests/test_mission_state.py:237,252` sobre `c67e6db`.
- [HECHO] `python -X utf8 -m unittest discover -s tests -t .` (código 1). 105 casos, 3 omisiones
  por permisos de creación de enlaces y 3 errores en los dos casos de limpieza de procesos
  preexistentes: `test_silent_process_times_out` (timeout y error de limpieza) y
  `test_version_timeout_kills_grandchild_through_shim` (timeout). El pase suplementario con
  `unittest.defaultTestLoader.discover('tests', top_level_dir='.')`, excluyendo esos dos casos,
  terminó con código 0, 100 aprobados y 3 omitidos de 103. La línea base está documentada en
  `coordination/RESULT-C1.md` en `c67e6db`.
- [HECHO] `openspec.cmd validate --all --strict` (código 0, 4 elementos válidos).
  `openspec.cmd instructions apply --change unificacion-dwforge-1112 --json` confirmó los dos
  checkboxes. PowerShell denegó el shim `.ps1`, por lo que usé el lanzador `.cmd` de OpenSpec 2.2.0.
  `git --no-optional-locks diff --check` terminó con código 0.
- [HECHO] `bin\forja.cmd quota status` terminó con código 1 por `WinError 5` al sustituir la
  caché de Claude. `bin\forja.cmd quota status --offline` terminó con código 0. La lectura
  en línea quedó sin verificar.

## Decisiones técnicas tomadas y por qué

- [HECHO] C2 reutiliza el esquema y las transacciones de C1. La pausa, un bloqueo o un fallo
  terminal durante el ciclo cierran admisiones para ese ciclo aunque se reanude o resuelva
  antes de drenar. El evento y el estado inicial conservan esa decisión sin agregar un campo
  al esquema. Los cierres manuales con dependencias cumplidas se pueden registrar en pausa.
  `design.md:207–226,272–277` en `08e9d2c`, `forja/mission/store.py:168,213,290,305` sobre `c67e6db`.
- [HECHO] C6 puede usar `MissionStore(path, id).runner(allow_codex=...)`, con una colección de
  IDs o el valor `"all"`. El lock ocupado se comunica con `RunnerBusy`. Dentro del contexto,
  `recover(prove_end)` recibe un `Attempt` con su recibo. `candidate()` permite comprobar
  insumos, ejecutor y cuota fuera de la transacción. `claim(task_id, input_ids=..., quota=...)`
  compara de nuevo la candidata y devuelve un `LaunchPermit` o `None`. Un cambio en la próxima
  candidata exige volver a seleccionarla. Para Codex, la cuota normalizada lleva `code: 0` y la
  concesión se consume al confirmar el claim. `block_candidate` registra una precondición
  fallida sin consumir intento. `forja/mission/store.py:157,345,351,379,405` sobre `c67e6db`.
- [HECHO] El recibo se puede aportar al reclamar o persistir con `record_process_receipt` antes
  de consumir el permiso, que es local y de un uso. `finish(attempt_id, run_id, Outcome(...))`
  devuelve el estado final de la tarea o `None` si el resultado ya no es vigente. Solo
  `process_ended is True` permite completar o considerar el reintento. Un resultado positivo
  con insumos registrados requiere también `inputs_current=True`.
  `forja/mission/store.py:230,265,394` sobre `c67e6db`.
- [HECHO] `input_evidence(conn, task_id)` entrega las referencias declaradas de predecesoras
  directas e `unmet_dependencies(conn, task_id)` muestra el estado de cada requisito pendiente.
  C4/C7 aportan las referencias `Evidence` ya verificadas con el par `(kind, path)` del plan,
  el SHA base y la autoridad. C2 valida cobertura y metadatos y conserva los vínculos. La
  resolución comprueba su causa fuera de la transacción y contrasta el evento del bloqueo al
  confirmar. Conciliar un proceso incierto exige prueba de fin y referencias de reconciliación.
  `forja/mission/store.py:33,47,133,180,213`, `forja/mission/state.py:150` sobre `c67e6db`.

## Dudas / riesgos / desviaciones respecto al brief

- [HECHO] El punto de partida efectivo incluye C1 en `c67e6db`. La reserva agrupada de C1–C8
  indica `db7cc8e`. `handoffs/2026-12-11-unificacion-dwforge.md:50` en `c67e6db`.
- [PROPUESTA] C6 debe serializar admisiones dentro del contexto de ejecución y drenar los
  intentos antes de liberarlo. C7 puede derivar la disponibilidad manual de las dependencias
  desde una instantánea. El estado `ready` se materializa cuando se admite, bloquea o cierra
  una tarea elegible, de forma transaccional con el paso siguiente.
  `forja/mission/store.py:74,157,213,351,379` sobre `c67e6db`.
- [NO VERIFICADO] Prueba de fin de un árbol real con C3, comprobación de archivos y cuota real
  con C4/C5, circuito CLI y runner integrado con C6/C7, y rama portable `fcntl.flock`.
  La exclusión de runners se probó con procesos reales Windows y la prueba de fin fue inyectada.
  El pase completo de la suite y los enlaces reales siguen pendientes fuera del sandbox.

## Requiere decisión de Dirección

Ninguna.

## Mensaje de commit propuesto (Context/Changes/Validation/Notes)

Un commit lógico. Mensaje íntegro en [COMMIT-C2.txt](COMMIT-C2.txt).

## Siguiente paso

Claude verifica la suite completa fuera del sandbox y materializa el commit. C3 aporta la
prueba de fin por recibo, y C6 combina recuperación, admisión y drenado.
