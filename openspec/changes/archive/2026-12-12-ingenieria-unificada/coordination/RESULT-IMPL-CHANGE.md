# RESULT-IMPL-CHANGE · Interfaz de especificaciones de FORJA

Tarea `IMPL-CHANGE` de `ingenieria-unificada`, ejecutada por Codex en
`feat/ingenieria-unificada`. La confirmación de la entrega corresponde al coordinador.

## Archivos

| Archivo | Cambio |
| --- | --- |
| `forja/change/__init__.py` | Paquete de la interfaz de especificaciones |
| `forja/change/openspec.py` | Resolución de la versión fijada, diagnóstico de Node, instalación gestionada y ejecución |
| `forja/change/tasks.py` | Parser de casillas, proyección SQLite, lotes y reemplazo atómico |
| `forja/change/cli.py` | Comandos y puertas de archivo |
| `forja/cli.py` | Registro de los tres comandos en el router |
| `tests/test_change_cli.py` | Contrato de CLI con Node y OpenSpec simulado, instalación y puertas de archivo |
| `tests/test_change_tasks.py` | Preservación de bytes, sincronización y alta real de un lote en una cola temporal |
| `coordination/RESULT-IMPL-CHANGE.md` | Informe de entrega |

## Ayuda resumida

| Comando | Uso |
| --- | --- |
| `forja setup [--check] [--json]` | Instala el OpenSpec fijado. `--check` diagnostica Node, versión, instalación y origen sin escribir |
| `forja change new NOMBRE [--description TEXTO]` | Crea un cambio |
| `forja change list [--specs]` | Lista cambios o especificaciones |
| `forja change show NOMBRE [--type change\|spec]` | Muestra un cambio o una especificación |
| `forja change instructions ARTEFACTO --change NOMBRE` | Obtiene la guía del artefacto con las reglas del proyecto |
| `forja change status [NOMBRE] [--json]` | Consulta uno o todos los cambios, con artefactos, estados de cola y deriva de casillas |
| `forja change validate NOMBRE\|--all` | Valida siempre en modo estricto |
| `forja change plan NOMBRE --base-sha SHA [--write] [--output PATH]` | Genera un lote de misión. `--write` añade enlaces a las casillas |
| `forja change sync NOMBRE [--write]` | Informa de la deriva. `--write` marca las casillas enlazadas cuyas tareas se completaron |
| `forja change archive NOMBRE` | Valida, comprueba los enlaces y las casillas abiertas, sincroniza y archiva con OpenSpec |
| `forja openspec -- ARGS` | Ejecuta el OpenSpec fijado para diagnóstico |

`change` admite `--root PATH`, `--mission ID` y `--db PATH` antes o después del
subcomando. La raíz por defecto es el worktree Git más cercano o el directorio actual.
Por defecto, la misión toma el nombre del cambio y la base es
`<FORJA_HOME>/missions/<id>/mission.sqlite3`. Para `status` sobre varios cambios,
los selectores de base o misión requieren indicar el nombre del cambio.
`new`, `list`, `show`, `instructions` y `validate` también admiten `--json`.

## Decisiones de implementación

- `setup` prepara la instalación en un directorio temporal adyacente y publica la versión
  gestionada tras un `npm ci` correcto. Una instalación global compatible sirve para ejecutar
  y comprobar OpenSpec. El `setup` explícito instala su propia copia en `FORJA_HOME`.
  La resolución global se limita a Windows. Se lee `engines.node` del lockfile.
- API para IMPL-ADOPT en `forja.change.openspec`. `resolve_openspec()` devuelve un
  `OpenSpec`. Su método `run(args, cwd=Path(...))` devuelve
  `subprocess.CompletedProcess[str]` con salida UTF-8 y código de retorno.
  Los fallos de resolución y ejecución usan `OpenSpecError`; los códigos de salida
  de OpenSpec se entregan al llamador. El proceso tiene stdin cerrado, entorno acotado
  para telemetría y actualizaciones, y timeout.
- `status --json` conserva la salida de OpenSpec y añade `forja` a cada cambio.
  La cola contiene recuentos por estado. La deriva contiene líneas pendientes o en
  conflicto y, si falta información de la cola, el error de proyección. Un cambio
  recién creado puede consultarse antes de que exista `tasks.md`.
- `plan` y `sync` son operaciones nativas. Los IDs de `plan` se basan en los números
  de encabezado o en su orden cuando carecen de número. Se cuentan todas las casillas
  de cada sección en orden de aparición y se reservan los IDs ya enlazados. Una
  segunda planificación tras `--write` produce `[]` si no quedan casillas nuevas.
  Si la descripción ocupa varias líneas, el enlace se añade al final del párrafo.
- `sync` devuelve `0` al día o tras aplicar la escritura, `1` si hay cambios
  pendientes en la consulta, `2` ante un conflicto y `3` ante un error de entrada.
  Los conflictos y los IDs ausentes bloquean la escritura del archivo completo.
  La lectura de SQLite se limita a `task.id` y `task.state` con `mode=ro`.
- Tras la validación estricta, `archive` identifica tareas enlazadas incompletas
  y casillas manuales abiertas antes de tocar `tasks.md`. Si solo falta proyectar
  tareas completadas, aplica el mismo reemplazo atómico de `sync` y llama a
  `archive NOMBRE -y`.

## Comprobaciones

- Las 17 pruebas nuevas pasaron. Usaron paquetes simulados, Node local compatible y
  bases temporales. El lote se registró con `forja.mission.plan.add_tasks`.
- `forja change validate --all --json` con OpenSpec 2.2.0 devolvió código 0 y
  10/10 elementos válidos en el worktree.
- `forja setup --json` ejecutó `npm ci` con Node 24.11.1 en un `FORJA_HOME`
  temporal. La instalación quedó resuelta como `managed`; `setup --check` y
  un segundo `setup` devolvieron código 0 y este último informó `installed: false`.
- En un proyecto temporal con OpenSpec 2.2.0, `archive` devolvió 2 con una tarea
  enlazada abierta. Tras completar la tarea en SQLite, `status` detectó la casilla
  pendiente de sincronizar y `archive` devolvió 0. Se verificaron la casilla en
  el cambio archivado y el delta fusionado en la especificación vigente.

## Suite completa

Resultado literal de `python -X utf8 -m unittest discover -s tests -t .`
(código de salida 1).

```text
----------------------------------------------------------------------
Ran 261 tests in 126.323s

FAILED (failures=17, errors=32, skipped=6)
```

La suite se ejecutó dentro del intento de FORJA. Las pruebas que abren ciclos
encontraron la protección de intentos anidados («no puede abrir ciclos de misión»).
También hubo errores de pruebas Windows al terminar procesos de prueba y al
limpiar sus temporales. Las 17 pruebas de `test_change_*` pasaron.

La misma suite sobre una copia temporal de `f1467af`, el SHA de partida, devolvió
código 1. Coincidieron por nombre los 17 fallos y los 32 errores de ambas ejecuciones.

```text
----------------------------------------------------------------------
Ran 244 tests in 119.449s

FAILED (failures=17, errors=32, skipped=6)
```

## Alcance de la comprobación

Pruebas efectuadas en Windows. El archivo, la instalación y las escrituras de cola
se comprobaron en áreas temporales, con datos sintéticos. Quedan fuera de esta
evidencia la ejecución en otros sistemas y las referencias históricas de SQLite
tras archivar una misión real.
