# Resultado C1

Estado: COMPLETADO
Base SHA: `3b132825be387e8717cfaa97070ec0c7dd67e872`

## Archivos creados/modificados (lista exacta)

- Creado `forja/mission/__init__.py`
- Creado `forja/mission/db.py`
- Creado `forja/mission/plan.py`
- Creado `tests/test_mission_db.py`
- Modificado `openspec/changes/unificacion-dwforge-1112/tasks.md`
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-C1.txt`
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-C1.md`

## Qué se hizo

- [HECHO] C1.1 dispone de ruta predeterminada en los datos de FORJA y permite una ruta explícita
  local fuera de Git. La inicialización valida identidad, configuración, SHA y alcance. La
  apertura de consulta usa `mode=ro` y una instantánea. El esquema versionado, los respaldos de
  migración y el rechazo de formatos incompatibles siguen el diseño.
  `forja/mission/db.py:112–405` (cambios sobre `3b13282`), `design.md:171–180` en `08e9d2c`.
- [HECHO] C1.2 valida el grafo de tareas nuevas y existentes mediante `TopologicalSorter`.
  El alta guarda tareas, secuencia, prioridad, aristas y eventos en una transacción. Un fallo
  inyectado al registrar un evento revierte los tres conjuntos de filas.
  `forja/mission/plan.py:156–195` (cambios sobre `3b13282`), `design.md:199–205` en `08e9d2c`.
- [HECHO] OpenSpec muestra las tareas 1.1 y 1.2 completadas y el cambio en 2 de 23.
  `openspec/changes/unificacion-dwforge-1112/tasks.md:18–19` (cambios sobre `3b13282`).

## Pruebas ejecutadas y resultado

- [HECHO] `python -X utf8 -m unittest tests.test_mission_db` (código 0). De 20 casos, 17 pasaron y
  3 se omitieron por permisos de creación de enlaces. Se verificaron la reapertura, los formatos
  incompatibles, el respaldo y rollback de migraciones inyectadas, la ausencia de creación en
  lectura, la persistencia del DAG, la validación del lote y el rollback de filas. El rechazo de
  escapes de ruta y enlaces duros se comprobó también con sustituciones de resolución y metadatos.
- [HECHO] `python -X utf8 -m unittest discover -s tests -t .` (código 1). La línea base
  `3b13282` ejecutó 63 pruebas y registró 3 errores en 2 casos. Con C1 hubo 83 pruebas,
  los mismos 3 errores y 3 omisiones. Los casos fueron `test_silent_process_times_out` (timeout
  y error de limpieza) y `test_version_timeout_kills_grandchild_through_shim` (timeout).
  Un pase suplementario con `unittest.defaultTestLoader.discover('tests', top_level_dir='.')`,
  excluyendo solo esos dos casos, terminó con código 0 (81 casos, 3 omisiones).
- [HECHO] `openspec.cmd validate --all --strict` (código 0, 4 elementos válidos).
  `openspec.cmd instructions apply --change unificacion-dwforge-1112 --json` confirmó ambos
  checkboxes. `git --no-optional-locks diff --check` terminó con código 0.
- [HECHO] `bin\forja.cmd quota status` encontró `WinError 5` al sustituir la caché local de
  Claude. `bin\forja.cmd quota status --offline` terminó con código 0 y devolvió una observación
  local de Codex utilizable. Claude quedó como desconocido en esa consulta.

## Decisiones técnicas tomadas y por qué

- [HECHO] Contrato de almacenamiento para C2–C7. `mission_path(id, db=None)` resuelve la base y
  `private_directory(path)` deriva el directorio adyacente de una ruta ya canónica.
  `init_mission(path, id, manifest)` valida raíz de proyecto, raíz autorizada, handoff, SHA,
  `max_parallel` (1 por defecto) y `quota_policy` (objeto JSON, vacío por defecto).
  `open_mission(path, id)` presenta una instantánea de lectura, y `write=True` deja la conexión
  en autocommit tras comprobar y migrar el esquema. `write_transaction(conn)` permite armar una
  operación corta sobre esa conexión. `mission_transaction(path, id)` confirma las migraciones
  junto con la operación, de modo que un lote inválido deja la base en la revisión anterior.
  `append_event` se ejecuta en la transacción de su llamador.
  `forja/mission/db.py:198–266,329–405` (cambios sobre `3b13282`).
- [HECHO] Contrato del lote para C7. `add_tasks(path, id, batch)` recibe un array JSON de objetos
  con `id`, `block_id`, `base_sha`, `agent` y `executor`. Los opcionales son `depends_on`,
  `priority`, `idempotent`, `max_attempts` y `config`. El estado inicial es `pending`. Cada alta
  deja el evento `task_added`. C2 gestiona elegibilidad y transiciones.
  `forja/mission/plan.py:122–195` (cambios sobre `3b13282`).
- [HECHO] `config` admite `outputs` como lista de objetos `{path, kind}`, vacía por defecto.
  Las tareas automáticas guardan `cwd` y `write_root` absolutos y canónicos, y `timeout` en
  segundos. Shell usa `argv` con ejecutable absoluto y el resto de argumentos literales. Codex
  declara `executable`, `brief`, `model` y `effort`. Las rutas de `brief` y de salidas quedan
  relativas a `scope_root` para su comprobación al consumirlas.
  `forja/mission/plan.py:45–119` (cambios sobre `3b13282`).

## Dudas / riesgos / desviaciones respecto al brief

- [HECHO] La reserva enumera `db7cc8e`. El `HEAD` efectivo, `3b13282`, añade solo el handoff
  actualizado. Se usó el `HEAD` efectivo. `handoffs/2026-12-11-unificacion-dwforge.md:50` en
  `3b13282`. Comprobado con `git diff --name-only db7cc8e HEAD`.
- [PROPUESTA] Se asumió que un `scope_root` absoluto puede autorizar un área local explícita
  distinta del directorio del proyecto. Si es relativo, se interpreta bajo `project_root`. El
  handoff queda dentro de `project_root`. El SHA de cada tarea identifica su bloque y puede
  diferir del SHA de la misión. C1 valida su sintaxis, y la comprobación de procedencia queda
  para C4. `design.md:48–50,70–81` en `08e9d2c`.
- [NO VERIFICADO] Enlaces simbólicos y duros reales, junctions y unidades de red Windows en
  el host sin restricción. `CreateJunction` devolvió acceso denegado en la comprobación con
  directorios sintéticos. Se rechazan UNC y unidades remotas con la API de Windows. La detección
  de sistemas de archivos remotos montados como directorios en otros sistemas queda sin
  caracterizar. `forja/mission/db.py:155–221` (cambios sobre `3b13282`).
- [NO VERIFICADO] Suite completa fuera del sandbox. Los dos casos de subprocesos y los tres
  casos de enlaces reales requieren ese pase durante la integración.

## Requiere decisión de Dirección

Ninguna.

## Mensaje de commit propuesto (Context/Changes/Validation/Notes)

Un commit lógico. Mensaje íntegro en [COMMIT-C1.txt](COMMIT-C1.txt).

## Siguiente paso

Claude ejecuta la suite y OpenSpec fuera del sandbox y materializa el commit de C1 tras la
validación prevista. C2 usa el esquema, la ruta canónica y las transacciones de este bloque.
