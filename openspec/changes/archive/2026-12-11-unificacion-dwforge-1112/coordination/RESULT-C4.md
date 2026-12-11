# Resultado C4

Estado: COMPLETADO

Base SHA: `244f86d13294b5c695744c504ffb877eba729258`

## Archivos creados/modificados (lista exacta)

- Creado `forja/mission/evidence.py`.
- Creado `forja/mission/handoff.py`.
- Creado `forja/mission/report.py`.
- Creado `tests/test_mission_evidence.py`.
- Creado `tests/test_mission_report.py`.
- Modificado `openspec/changes/unificacion-dwforge-1112/tasks.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-C4.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-C4.txt`.

## Qué se hizo

- [HECHO] C4.1 registra tipo, ruta relativa, SHA-256, SHA base y autoridad de las salidas
  declaradas. El handoff JSON `forja.mission-handoff/1` liga cada referencia a misión, tarea,
  bloque, intento productor y secuencia SQLite. Distingue referencias vigentes, obsoletas y
  salidas declaradas sin registro. Conserva el digest original. Se probó el vínculo en
  `attempt_input` con un cierre manual y la revalidación posterior. Evidencia en
  `forja/mission/evidence.py:87,107`, `forja/mission/handoff.py:18,59,69` y
  `tests/test_mission_evidence.py:40,74,114,141` sobre la base indicada.
- [HECHO] C4.2 genera Markdown desde una instantánea SQLite de lectura. Incluye fecha UTC,
  secuencia, estados y causas, precedencias, intentos, metadatos de evidencias, tokens y
  observaciones de cuota históricas. Escapa metadatos y redacta los detalles libres de intentos.
  La exportación reemplaza un Markdown en el directorio privado adyacente a SQLite y protege
  el archivo canónico de misión. Evidencia en `forja/mission/report.py:73,90,135,209,247` y
  `tests/test_mission_report.py:56,86,99,128,134` sobre la base indicada.
- [HECHO] Las tareas 4.1 y 4.2 están marcadas. El cambio pasa de 6/23 a 8/23 según
  `openspec.cmd instructions apply --change unificacion-dwforge-1112 --json`.
  Tareas en `openspec/changes/unificacion-dwforge-1112/tasks.md:55–56` sobre la base indicada.

## Pruebas ejecutadas y resultado

- [HECHO] `python -X utf8 -m unittest -v tests.test_mission_evidence tests.test_mission_report`
  ejecutó 14 pruebas, con 12 aprobadas y 2 omisiones por permisos de enlaces en Windows.
  El desvío de ruta también se comprobó con una resolución inyectada y un control que falla
  si se abre el archivo redirigido. La prueba de exportación ejecutó el reemplazo real e
  inyectó un fallo para comprobar que la versión anterior se conserva.
- [HECHO] `python -X utf8 -m unittest discover -s tests -t .` ejecutó 132 pruebas con
  3 errores y 5 omisiones. Los errores corresponden a los dos casos de cierre de subprocesos
  registrados en la base C3, `test_silent_process_times_out` (timeout y limpieza) y
  `test_version_timeout_kills_grandchild_through_shim` (timeout).
- [HECHO] La ejecución complementaria con `python -X utf8 -` y
  `unittest.defaultTestLoader.discover("tests", top_level_dir=".")` excluyó únicamente
  esos dos casos. Ejecutó 130 pruebas con 125 aprobadas y 5 omisiones, sin errores.
- [HECHO] `openspec.cmd validate --all --strict` validó 4/4 elementos con OpenSpec 2.2.0.
  `git diff --check` pasó.

## Decisiones técnicas tomadas y por qué

- [HECHO] Se reutilizaron el tipo `Evidence`, la consulta de predecesoras y los vínculos de C2,
  y la resolución de rutas y la instantánea de lectura de C1. El hash se calcula sobre los
  bytes del archivo abierto. Se compara identidad, tamaño y modificación antes y después,
  con un límite de 16 MiB por evidencia y rechazo de enlaces duros. El SHA base identifica
  el plan del productor y la autoridad procede del llamador autorizado. El archivo
  referenciado se trata como datos.
- [HECHO] El informe usa campos explícitos y excluye configuración, payloads, recibos de
  proceso y detalles libres. La cuota se presenta como instantánea histórica y los datos
  ausentes aparecen como desconocidos. Las rutas de salida relativas se resuelven desde
  el directorio privado de la base. El destino debe ser Markdown y carecer de alias.

## Dudas / riesgos / desviaciones respecto al brief

- [NO VERIFICADO] El sandbox denegó los enlaces duros y simbólicos de dos pruebas de C4.
  El control inyectado acredita el rechazo del desvío antes de abrir el archivo. Queda
  pendiente repetir los dos casos con enlaces reales y la suite completa fuera del sandbox.
- [INFERENCIA] SQLite fija la secuencia del informe. Los archivos se comprueban al generar
  el handoff o informe y pueden cambiar después. El consumidor debe comprobarlos al abrir,
  y el runner debe volver a comprobar los vínculos al cerrar. Las raíces aprobadas requieren
  los permisos de escritura del entorno previstos en `design.md:243–248` en `08e9d2c`.
- [PROPUESTA] C5 debe conservar en `usage_json` los campos `source`, `input_tokens`,
  `cached_input_tokens`, `output_tokens` y `reasoning_output_tokens`. La decisión de cuota
  usa `code` y un objeto normalizado `observation` (también se aceptan sus campos planos).
  Se lee desde `quota_json` o desde `quota`/`details` de un evento `task_blocked` por cuota.
- [HECHO] La consulta inicial del supervisor estable con `bin\forja.cmd quota status`
  llegó a `/usage` y falló con `WinError 5` al guardar la caché. `bin\forja.cmd quota status
  --offline` terminó correctamente. Las observaciones de cuenta quedan fuera de la entrega.
  `forja/quota/service.py:114–134` en la base indicada.

## Requiere decisión de Dirección

Ninguna.

## Mensaje de commit propuesto

Un commit lógico en [COMMIT-C4.txt](COMMIT-C4.txt), con Context, Changes, Validation y Notes.

## Siguiente paso

Claude ejecuta la suite fuera del sandbox y materializa el commit. C6 construye el handoff en
una instantánea, usa `verified_input_ids` para el claim y `bound_inputs_current` para el cierre.
C7 conecta `build_handoff` a la consulta JSON y `mission_report` a stdout o a la exportación.
