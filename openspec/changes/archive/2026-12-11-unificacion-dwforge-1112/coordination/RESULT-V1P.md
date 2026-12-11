# Resultado V1P

Estado: COMPLETADO

Base SHA: `0a29d9d115ee9b25b18b9af684c9ffb0c41d70ec`

Archivos creados/modificados (lista exacta):

- `tests/test_mission_workflow.py`
- `tests/fixtures/mission_validation.py`
- `openspec/changes/unificacion-dwforge-1112/tasks.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/validation/v2_setup.py`
- `openspec/changes/unificacion-dwforge-1112/coordination/validation/V2-RUNBOOK.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/validation/e_setup.py`
- `openspec/changes/unificacion-dwforge-1112/coordination/E-PROTOCOLO.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-V1P.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-V1P.txt`

Qué se hizo:

- [HECHO] V.1 prueba los 16 puntos de Dirección con CLI, SQLite y Git efímero reales,
  cuota y ejecutores sintéticos, controles negativos y un runner que se termina en
  ejecución para provocar su recuperación. La guardia combina auditoría de Python,
  normalización de rutas y alias y revisión de literales e importaciones del paquete.
  Los controles intentan leer, importar y lanzar un sentinela sintético.
  `tests/test_mission_workflow.py:232` y `:409`, `:471` sobre `0a29d9d`.
- [HECHO] V.2 prepara el mismo corpus y DAG en un Git nuevo con base adyacente fuera de
  Git, comandos reproducibles y matriz de evidencia por criterio. El ensayo shell
  verifica pausa, reintento 23 → 0, interrupción, recibo de cierre, recuperación de
  R idempotente y bloqueo del control no idempotente. El relevo manual se probó en
  la variante íntegramente local, que finaliza con W y el informe.
  `tests/fixtures/mission_validation.py:126`, `coordination/validation/v2_setup.py:63` y
  `coordination/validation/V2-RUNBOOK.md:39` sobre `0a29d9d`.
- [HECHO] E congela siete blobs del SHA indicado, el encargo y la clave privada con
  hash. El plan usa cuatro directorios de sesión nuevos, orden ABBA y puertas manuales.
  Los handoffs B se forman con referencias verificadas por FORJA. El kit genera un
  paquete ciego y guarda el cruce en el área del operador.
  `coordination/E-PROTOCOLO.md:9` y `coordination/validation/e_setup.py:106`, `:202`
  sobre `0a29d9d`.
- [HECHO] OpenSpec registra 9.1 y 10.1 completas. El cambio pasa a 17 de 23 tareas.
  `tasks.md:119` y `:167` sobre `0a29d9d`.

Pruebas ejecutadas y resultado (comando + salida resumida):

- [HECHO] `python -B -X utf8 -m unittest tests.test_mission_workflow -v` → 8 pruebas, OK.
- [HECHO] `python -X utf8 -m unittest discover -s tests -t .` → 192 ejecutadas,
  6 omitidas y 3 errores en los dos casos de cierre de subprocesos ya descritos
  en `coordination/BRIEF-C-COMUN.md`. Fallaron
  `test_silent_process_times_out` (timeout y error de limpieza) y
  `test_version_timeout_kills_grandchild_through_shim` (timeout).
- [HECHO] Repetición mediante `unittest.defaultTestLoader.discover("tests", top_level_dir=".")`
  filtrando únicamente esos dos IDs → 190 ejecutadas, 6 omitidas, OK.
- [HECHO] `openspec.cmd validate --all --strict` → 4 elementos correctos, 0 fallos.
  `openspec.cmd instructions apply --change unificacion-dwforge-1112 --json` confirmó
  las casillas de 9.1 y 10.1. `git diff --check` → código 0.
- [HECHO] `python -B -X utf8 …/v2_setup.py --out <temporal>` y recorrido por la CLI
  real con `--shell-only`, con `--shell-only --non-idempotent` y con el plan normal
  sin concesiones. Los tres recorridos llegaron a su estado esperado. En el plan normal
  se usó la ruta de Python como marcador del ejecutable y se comprobó que A, B y C
  conservaron cero intentos. El ensayo de shell registró `ended` para el intento
  interrumpido y validó el informe.
- [HECHO] `python -B -X utf8 …/e_setup.py --out <temporal> --review-out <temporal>`
  y `…/e_setup.py --out <temporal> --blind --review-out <temporal>` con recorrido de
  la CLI y ejecutores/cuota sintéticos. Se comprobaron los siete hashes por sesión,
  el hash de rúbrica, un lanzamiento sintético por ciclo, cinco referencias vigentes
  en cada B, informe y cuatro salidas ciegas.
- [HECHO] `bin\forja.cmd quota status` → código 1 por `WinError 5` al reemplazar la
  caché de uso de Claude en el sandbox. La cuota real de esta sesión quedó desconocida.

Decisiones técnicas tomadas y por qué:

- Se conservó C como tercera tarea Codex, dependiente de M. El brief pide dos tareas
  Codex independientes y la matriz de §10 exige además C. Cada tarea tiene un solo
  intento, de modo que el plan completo queda dentro del tope de tres lanzamientos.
- V.1 y V.2 comparten el corpus y el plan. El modo `--shell-only` mantiene el caso
  y sustituye los ejecutores de A/B/C para que el ensayo del coordinador pueda
  reproducirse localmente sin usar cuota.
- En E las puertas manuales conservan el orden y permiten tomar una observación
  posterior a cada ejecución antes de habilitar la siguiente. La salida de una sesión
  queda fuera del handoff de la siguiente. Se eligió el SHA de entrada del bloque
  para congelar los blobs y una raíz nueva por sesión para el perfil del runner.
- Los setups requieren una ruta nueva fuera de un Git existente. Las escrituras Git
  se limitaron a los repositorios sintéticos temporales. El worktree de FORJA se
  consultó en lectura.

Dudas / riesgos / desviaciones respecto al brief:

- [NO VERIFICADO] V.2 con sesiones reales, su solapamiento, uso de cuota observado y
  trazado de E/S nativa de todos los descendientes en laboratorio sin DW Forge/RP2.
  El Job Object se ensayó con shell local. La guardia de V.1 observa el perímetro
  Python y no sustituye la traza nativa.
- [NO VERIFICADO] Sesiones reales y puntuación comparativa de E. El sandbox admite
  lectura fuera del cwd y la separación de la clave debe comprobarse en el entorno
  de ejecución. El límite de 8 KiB se comprueba sobre el archivo de salida.
- El handoff canónico de misión conserva el estado de la cadena C1–C8. El brief V1P
  en HEAD y la orden recibida fijaron el alcance ejecutado. El coordinador mantiene
  ese handoff.
- La suite completa requiere repetición fuera del sandbox conforme al brief común.

Requiere decisión de Dirección:

- Ninguna adicional para entregar V1P. Los lanzamientos posteriores dependen de la
  autorización y de los límites de cuota vigentes y el coordinador congela la clave
  evaluadora antes de usarlos.

Mensaje de commit propuesto (Context/Changes/Validation/Notes):

- Un commit lógico, `COMMIT-V1P.txt`.

Siguiente paso:

- Claude revisa y materializa el commit tras la validación externa. Ejecuta V.2
  siguiendo el runbook y registra las comprobaciones reales. Ejecuta E tras V.3
  según el orden de `tasks.md`.
