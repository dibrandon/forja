# RESULT-E2E-KIT · Recorridos integrales de FORJA v0.6.0

## Uso

Desde `validation/`, en PowerShell:

```powershell
python -X utf8 -B .\e2e_v060.py --forja-root ..\..\..\.. --out "$env:TEMP\forja-v060.md" --openspec-from-global
```

El kit usa la biblioteca estándar y ejecuta `python -X utf8 -B -m forja` desde la raíz
de la candidata. Cada ejecución crea repositorios temporales y una misión con ID propio.
Devuelve 1 si hay algún `FALLO` y 0 si no lo hay. Cada `OMITIDO` lleva su motivo.

- `--openspec-from-global` usa el paquete que devuelve `npm root -g` si coincide con la versión del lockfile y comprueba `setup --check`. Sin la opción, ejecuta `setup` y comprueba que la segunda instalación deja el runtime intacto.
- `--forja-home RUTA` elige el área de trabajo de FORJA. Por defecto se crea dentro del temporal. `--keep` conserva los temporales y muestra su ubicación.
- `--real-project "NOMBRE=RUTA"` se puede repetir. Usa `git clone --no-hardlinks` local, parte del HEAD del original y clasifica el clon por la presencia de `docs/FORJA.md`. Usa `--allow-protected` para nombres protegidos y coteja `status --porcelain` y `rev-parse HEAD` del original al final, también si falla la adopción.

## Comprobaciones

| Recorrido | Aserción |
| --- | --- |
| 0 | Versión exacta, Node compatible y origen de la instalación. En modo gestionado, segundo `setup` sin cambios en hashes. |
| 1 | Diagnóstico 1 sin escrituras, aplicación 0, repetición inmediata 0 y solo las skills de FORJA. Se comprueba también la repetición tras confirmar la primera aplicación. |
| 2 | Conservación byte a byte de specs, cambios activos e historial archivado, y retirada de skills generadas en el caso sintético. |
| 3 | Bloque `version` actualizado y una fila por cambio de versión. Las specs, los cambios y los bloques `mision-activa` coinciden con la instantánea inicial. |
| 4 | `change new` crea el directorio, con propuesta, delta y plan validados en modo estricto. |
| 5 | `plan --write` genera tres enlaces y un lote. Al repetir el plan, el lote queda vacío. `init` y `add` registran dos tareas `shell` y un cierre manual intermedio. |
| 6 y 6a | `run` produce el primer archivo y devuelve 3 por espera manual. La acreditación de los ejecutores Claude y Codex corresponde al informe final de la misión. |
| 7 | Estados y recuentos de `change status` y deriva de `sync` coinciden con una consulta SQLite de solo lectura. |
| 8 | La pausa persiste entre procesos. Tras el cierre manual, `run` pausado no admite el último `shell`. Después de `resume`, el siguiente `run` devuelve 0 y deja la salida esperada. |
| 9 | Dos referencias de entrada en `handoff` y tres salidas en `report` cotejadas con el SHA-256 de los archivos. |
| 10 | `sync` devuelve 1 y conserva el archivo. Con `--write` devuelve 0 y solo cambia la primera casilla. Una casilla marcada con tarea abierta fuerza código 2 sin escritura parcial. |
| 11 | `archive` devuelve 2 con tareas abiertas y 0 al cerrar la cola. Comprueba el traslado, el propósito, el requisito y el escenario del delta, y valida todas las specs. |
| 12 | El informe sigue legible con la cola completada. Git conserva la propuesta activa en el commit base y la propuesta archivada en HEAD. |
| 13 | Cada casilla archivada coincide con su estado SQLite. Busca una segunda lista de casillas, bases adicionales, skills OpenSpec e instrucciones directas de OpenSpec en las guías aplicadas al caso sintético. |
| 14 | `git checkout -- .` y `git clean -fd` restauran hashes, `status` y HEAD. Tras confirmar la migración, volver a `main` y borrar la rama de prueba restaura los mismos valores. |

## Hallazgo reproducido

**La segunda aplicación inmediata devuelve 3 frente al 0 exigido por el recorrido 1.** En un
repositorio Git sintético limpio, `adopt RUTA` devolvió 1 y el primer `adopt RUTA --apply`
devolvió 0. Al repetir `adopt RUTA --apply` antes de confirmar, la CLI informó que había 11
cambios sin confirmar. Los hashes y el estado de Git quedaron iguales a los de la primera
aplicación. Tras confirmar esa adopción en la rama sintética, otro `--apply` devolvió 0,
modo `al-dia`, sin acciones ni escrituras. La precondición de árbol limpio se aplica antes
de calcular el plan.

## Ejecución en esta sesión

**Salida 1 · 7 OK · 1 FALLO · 8 OMITIDO.** Se usó OpenSpec global 2.2.0 y Node 24.11.1.
La referencia de la rama del worktree se leyó como `4343755f52a719abec07567a872ab12008f7d79d`.
`git -C` devolvió permiso denegado sobre la candidata, por lo que queda sin verificar la
limpieza del worktree durante la ejecución.

El intento automático traía `FORJA_MISSION_ATTEMPT`. El motor impide abrir ciclos desde un
intento, incluso sobre una cola sintética. Para que `VAL-E2E` cubra los ciclos se requiere
un lanzamiento desde una sesión de operador independiente. Ejecutar una tarea `shell` fuera
del sandbox sigue sujeto a esa protección si hereda el marcador.

En una segunda cola sintética, con tres cierres manuales y la CLI real, se verificaron la
deriva con trabajo completado, `sync` 1 → 0 y conflicto 2, evidencias vigentes, archivo,
validación global, historial Git y proyección final. Esa ejecución complementaria terminó
con código 0. La ejecución supervisada y la recuperación con `run` siguen pendientes.

La ejecución principal recibió cero proyectos reales. Una prueba adicional de
`git clone --no-hardlinks --no-checkout` sobre un original sintético devolvió 128
al invocar `git-upload-pack` en este entorno. Queda pendiente comprobar las migraciones
de clones con el ejecutor de validación.

## Informe emitido por el kit

- Candidata: D:\dev\worktrees\forja-v060
- Proyectos reales solicitados: 0.
- Temporales: limpieza al salir.
- Totales: 7 OK, 1 FALLO, 8 OMITIDO.

| Nº | Recorrido | Resultado | Evidencia |
| --- | --- | --- | --- |
| 0 | Instalación y diagnóstico | OK | OpenSpec 2.2.0, Node 24.11.1, origen FORJA_OPENSPEC. Instalación real omitida por --openspec-from-global.<br>npm root -g → 0<br>forja setup --check --json → 0 |
| 1 | Adopción de un proyecto nuevo | FALLO | Segunda aplicación inmediata devolvió 3 en vez de 0. El árbol tiene 11 cambios sin confirmar: --apply exige el árbol limpio. Hashes intactos y tras el commit devolvió 0.<br>git init --initial-branch=main → 0<br>git add -A → 0<br>git -c user.name=FORJA E2E -c user.email=forja-e2e@example.invalid commit -m Estado previo → 0<br>git rev-parse HEAD → 0<br>git switch -c chore/forja-adoption → 0<br>forja adopt &lt;TEMP&gt;\nuevo --json → 1<br>git status --porcelain → 0<br>forja adopt &lt;TEMP&gt;\nuevo --json --apply → 0<br>git status --porcelain → 0<br>forja adopt &lt;TEMP&gt;\nuevo --json --apply → 3<br>git status --porcelain → 0<br>git add -A → 0<br>git -c user.name=FORJA E2E -c user.email=forja-e2e@example.invalid commit -m Adopción FORJA → 0<br>git rev-parse HEAD → 0<br>forja adopt &lt;TEMP&gt;\nuevo --json --apply → 0<br>git status --porcelain → 0 |
| 2 | Adopción de un proyecto con OpenSpec | OK | 7 archivos de specs y cambios intactos, 15 skills retiradas.<br>git init --initial-branch=main → 0<br>forja openspec -- init --tools claude,codex --language es --scope project --profile core --no-animation &lt;TEMP&gt;\con-openspec → 0<br>git add -A → 0<br>git -c user.name=FORJA E2E -c user.email=forja-e2e@example.invalid commit -m Estado previo → 0<br>git rev-parse HEAD → 0<br>git switch -c chore/forja-adoption → 0<br>forja adopt &lt;TEMP&gt;\con-openspec --json --apply → 0 |
| 3 | Actualización de FORJA con OpenSpec | OK | 7 archivos de specs y cambios intactos, 15 skills retiradas. Bloque version v0.6.0. Filas nuevas de historial: 1. Bloques mision-activa intactos: 1.<br>git init --initial-branch=main → 0<br>forja openspec -- init --tools claude,codex --language es --scope project --profile core --no-animation &lt;TEMP&gt;\forja-anterior → 0<br>git add -A → 0<br>git -c user.name=FORJA E2E -c user.email=forja-e2e@example.invalid commit -m Estado previo → 0<br>git rev-parse HEAD → 0<br>git switch -c chore/forja-adoption → 0<br>forja adopt &lt;TEMP&gt;\forja-anterior --json --apply → 0 |
| 4 | Creación y validación del cambio | OK | Propuesta, delta y tres tareas escritos. OpenSpec validó el cambio.<br>forja change new e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo --description "Comprobantes locales sintéticos" → 0<br>forja change validate e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo --json → 0 |
| 5 | Generación y alta de la misión | OK | Tres enlaces, plan repetido vacío, dos tareas shell y una revisión manual dependiente.<br>git add -A → 0<br>git -c user.name=FORJA E2E -c user.email=forja-e2e@example.invalid commit -m Cambio propuesto → 0<br>git rev-parse HEAD → 0<br>forja change plan e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo --base-sha 3e11b347c7458ecc7c6ee07049072ba8acfdc7e6 --write --output &lt;TEMP&gt;\lote.json → 0<br>forja change plan e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo --base-sha 3e11b347c7458ecc7c6ee07049072ba8acfdc7e6 --write → 0<br>forja mission init e2e-v060-33c51db6 --manifest &lt;TEMP&gt;\mision.json → 0<br>forja mission add e2e-v060-33c51db6 --file &lt;TEMP&gt;\lote.json → 0<br>forja mission status e2e-v060-33c51db6 --json → 0 |
| 6 | Ejecución de la misión | OMITIDO | FORJA_MISSION_ATTEMPT está presente. Los ciclos requieren un operador fuera del intento. |
| 6a | Ejecutores automáticos de Claude y Codex | OMITIDO | La acreditación de Claude y Codex corresponde al informe final de ingenieria-unificada. Este recorrido usa shell y un cierre manual. |
| 7 | Seguimiento de la cola | OK | SQLite y change status coinciden. Tareas completadas: 0. Misma deriva en sync.<br>forja change status e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo --json → 0<br>forja change sync e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo → 0 |
| 8 | Pausa y recuperación en un proceso nuevo | OMITIDO | Pausa y reapertura persistieron en procesos nuevos. Los ciclos requieren un operador externo.<br>forja mission pause e2e-v060-33c51db6 --reason "Interrupción sintética" → 0<br>forja mission status e2e-v060-33c51db6 --json → 0<br>forja mission resume e2e-v060-33c51db6 --reason "Reapertura de la prueba" → 0<br>forja mission status e2e-v060-33c51db6 --json → 0 |
| 9 | Evidencias vigentes | OMITIDO | La cola no completó las evidencias del recorrido. |
| 10 | Sincronización y conflicto | OMITIDO | Conflicto 2 sin escritura verificado. La proyección 1 → 0 requiere una tarea completada.<br>forja change sync e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo → 0<br>forja change sync e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo --write → 0<br>forja change sync e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo --write → 2 |
| 11 | Archivo y aplicación del delta | OMITIDO | Archivo con tareas abiertas rechazado (2). Falta terminar la cola para archivar y cotejar el delta.<br>forja change archive e2e-v060-33c51db6 --root &lt;TEMP&gt;\nuevo → 2 |
| 12 | Recuperación del historial | OMITIDO | Falta completar y archivar el cambio de prueba. |
| 13 | Autoridad única del avance | OMITIDO | Falta completar y archivar el cambio de prueba. |
| 14 | Rollback de la migración | OK | Ambos rollbacks restauraron hashes, status y HEAD 157a42eb0216. Rama de adopción borrada.<br>git init --initial-branch=main → 0<br>forja openspec -- init --tools claude,codex --language es --scope project --profile core --no-animation &lt;TEMP&gt;\rollback → 0<br>git add -A → 0<br>git -c user.name=FORJA E2E -c user.email=forja-e2e@example.invalid commit -m Estado previo → 0<br>git rev-parse HEAD → 0<br>git switch -c chore/forja-adoption → 0<br>git status --porcelain → 0<br>forja adopt &lt;TEMP&gt;\rollback --json --apply → 0<br>git checkout -- . → 0<br>git clean -fd → 0<br>git status --porcelain → 0<br>git rev-parse HEAD → 0<br>forja adopt &lt;TEMP&gt;\rollback --json --apply → 0<br>git add -A → 0<br>git -c user.name=FORJA E2E -c user.email=forja-e2e@example.invalid commit -m Migración FORJA descartable → 0<br>git rev-parse HEAD → 0<br>git switch main → 0<br>git branch -D chore/forja-adoption → 0<br>git status --porcelain → 0<br>git rev-parse HEAD → 0<br>git branch --list chore/forja-adoption → 0 |
