# Brief E2E-KIT · Recorridos integrales de FORJA v0.6.0 (Bloque I)

Misión FORJA `ingenieria-unificada`. Coordinador: Claude Code. Ejecutas una tarea automática de
FORJA (`executor: codex`). No abras ciclos de FORJA sobre la base de esta misión, no lances
agentes y no uses Git de escritura en este repositorio.

## Lee primero

`openspec/changes/ingenieria-unificada/design.md`, los informes
`coordination/RESULT-IMPL-CHANGE.md`, `coordination/RESULT-IMPL-ADOPT.md` y `RESULT-DOC.md`,
`docs/ENGINEERING.md`, `docs/MISSIONS.md` (ejemplo en PowerShell: cómo se monta una misión con
tareas `shell` y `manual`) y el código de `forja/change/`, `forja/adopt*` y `forja/mission/cli.py`.

## Archivos

Escribe **solo** en `openspec/changes/ingenieria-unificada/validation/` (tu raíz de escritura):
`e2e_v060.py` y `RESULT-E2E-KIT.md`. Puedes leer todo el repositorio.

## Qué construir

`e2e_v060.py`: script de biblioteca estándar que ejecuta la CLI real de la candidata
(`python -X utf8 -m forja …` con `cwd` en la raíz de FORJA indicada) en directorios temporales
nuevos, sin red salvo `forja setup`, y escribe un informe Markdown con una fila por recorrido
(número, recorrido, resultado `OK`/`FALLO`/`OMITIDO` con motivo, evidencia breve: comando, código,
comprobación). Argumentos: `--forja-root RUTA`, `--out INFORME.md`, `--forja-home RUTA` (por
defecto un temporal nuevo), `--openspec-from-global` (en vez de `forja setup`, define
`FORJA_OPENSPEC` con la instalación global de npm si coincide la versión: útil sin red),
`--real-project NOMBRE=RUTA` repetible (proyectos reales que se **clonan** con
`git clone --no-hardlinks` a un temporal; nunca se escribe en la ruta original; comprueba al
final que `git -C RUTA status --porcelain` y `rev-parse HEAD` del original no cambiaron) y
`--keep` (conserva los temporales). Código de salida 0 solo si no hay `FALLO`.

Recorridos mínimos (orden de Dirección §13), cada uno con su comprobación objetiva:

1. Adopción de un proyecto nuevo (repositorio Git sintético): `forja adopt` (diagnóstico,
   código 1), `--apply`, segunda `--apply` sin cambios (código 0), sin skills `openspec*`.
2. Adopción de un proyecto con OpenSpec (sintético con specs, un cambio activo y las skills que
   genera OpenSpec; y el clon de cada `--real-project` sin `docs/FORJA.md`, con
   `--allow-protected` si su nombre está protegido): specs y cambios byte a byte intactos.
3. Actualización de un proyecto con FORJA (registro de una versión anterior) y OpenSpec
   (sintético y clones con `docs/FORJA.md`): bloque `version` actualizado, una fila de historial,
   `mision-activa` intacto.
4. Creación de un cambio y su propuesta con `forja change new` y escritura de artefactos mínimos
   válidos (proposal, delta, tasks), `forja change validate` en verde.
5. Generación de la misión desde el cambio: `forja change plan --write`, `forja mission init` y
   `add` con el lote (sustituye ejecutores por `shell` que crean las salidas declaradas).
6. Ejecución: `forja mission run`. Ejecutores reales de Claude y Codex: **omitido** en el script
   (la propia misión `ingenieria-unificada` los ejerce y el informe final lo acredita); indícalo.
7. Seguimiento coherente: `forja change status` y `sync` reflejan SQLite.
8. Recuperación tras una interrupción: `pause` con trabajo pendiente, nuevo proceso, `status`,
   `resume`, `run` y finalización correcta.
9. Validación de resultados: evidencias con SHA-256 vigentes en `handoff` y `report`.
10. Sincronización: `sync` sin `--write` informa (1), con `--write` marca (0); un conflicto
    provocado (casilla marcada a mano con tarea abierta) devuelve 2 sin escribir.
11. Archivo: `forja change archive` rechaza con tareas abiertas y archiva al terminar; las specs
    del proyecto incluyen el delta.
12. Recuperación del historial: el cambio aparece en `changes/archive/`, `forja mission report`
    sigue legible y Git conserva el historial.
13. Ausencia de duplicaciones operativas: tras el ciclo, cada casilla enlazada coincide con su
    estado en SQLite, no quedan skills `openspec*` ni instrucciones que dupliquen el flujo, y no
    hay un segundo registro de estado de tareas.
14. Rollback de una migración: tras `adopt --apply` sin confirmar, `git checkout -- .` y
    `git clean -fd` devuelven el árbol al estado previo (mismo `git status` y mismos hashes);
    tras confirmar en la rama de adopción, volver a la rama anterior y borrar la de adopción deja
    `HEAD` igual que antes.

Además, comprueba `forja setup --check` y, si no usas `--openspec-from-global`, `forja setup`
real con su idempotencia.

## Pruebas

Ejecuta el script con `--openspec-from-global` si tu sandbox no tiene red. Si algo no puede
ejecutarse en tu sandbox (por ejemplo, escribir fuera de tu raíz), deja el script listo y dilo:
el motor lo ejecutará fuera del sandbox en la tarea `VAL-E2E`.

## Entrega

`RESULT-E2E-KIT.md`: cómo se usa, qué comprueba cada recorrido, la salida de tu ejecución (o por
qué no pudiste) y los defectos de la candidata que hayas encontrado (con reproducción). No corrijas
código fuera de tu raíz: informa.
