# Brief IMPL-CHANGE · Interfaz `forja change` sobre OpenSpec gestionado

Misión FORJA `ingenieria-unificada` (v0.6.0). Coordinador: Claude Code. Ejecutas una tarea
automática de FORJA (`executor: codex`) en el worktree `D:\dev\worktrees\forja-v060`, rama
`feat/ingenieria-unificada`. No abras ciclos de FORJA, no lances agentes y no hagas operaciones
Git de escritura (el coordinador confirma tu entrega).

## Lee primero

`openspec/changes/ingenieria-unificada/design.md` (D2, D3 y D4 son tu especificación),
`openspec/changes/ingenieria-unificada/specs/engineering-lifecycle/spec.md`,
`openspec/changes/ingenieria-unificada/audit/MATRIZ.md` (R1, R4, R5, R9, R10),
`openspec/changes/ingenieria-unificada/validation/a0_inventario.py` (cómo invocar OpenSpec con
`node` + `bin/openspec.js`), `forja/cli.py`, `forja/quota/config.py` (`forja_home`),
`forja/mission/db.py` y `forja/mission/cli.py` (cómo se abre la base y su opción `--db`), y un
par de pruebas existentes en `tests/` para seguir su estilo.

## Archivos

- **Puedes crear o modificar:** `forja/change/` (paquete nuevo; ya existen
  `forja/change/vendor/package.json` y `package-lock.json`, que no debes cambiar), `forja/cli.py`
  (solo para registrar los comandos nuevos), pruebas nuevas `tests/test_change_*.py` y tu informe
  `openspec/changes/ingenieria-unificada/coordination/RESULT-IMPL-CHANGE.md`.
- **No toques:** `forja/mission/` ni sus pruebas (reservados por el coordinador, que los modifica
  en paralelo), `docs/`, `templates/`, `openspec/specs/`, `openspec/config.yaml`, skills ni
  ningún otro archivo de la carpeta del cambio.

## Qué construir

1. **Adaptador** (`forja/change/openspec.py` o similar): versión fijada leída del lockfile;
   resolución por orden `FORJA_OPENSPEC` (raíz del paquete) → `<forja_home()>/openspec/<versión>/
   node_modules/@fission-ai/openspec` → raíz global de npm (`%APPDATA%\npm\node_modules` en
   Windows; en otros sistemas, la de `npm root -g` solo si es barato y determinista, o
   omitir) aceptada solo si su `package.json` declara exactamente la versión fijada. `node`
   absoluto con `shutil.which` o `FORJA_NODE`; comprobación de Node ≥ 22.20 (de `engines`).
   Ejecución con `subprocess` sin shell, `stdin=DEVNULL`, UTF-8, timeout, y entorno con
   `OPENSPEC_TELEMETRY=0`, `DO_NOT_TRACK=1`, `OPENSPEC_NO_UPDATE_CHECK=1`,
   `OPENSPEC_NO_ANIMATION=1`, `OPENSPEC_NO_COMPLETIONS=1`, `NO_COLOR=1`. Errores claros que
   indiquen `forja setup`.
2. **`forja setup [--check] [--json]`**: `--check` informa sin escribir (Node, versión fijada,
   instalación resuelta y su origen). Sin `--check`, copia `package.json` y `package-lock.json` a
   `<forja_home()>/openspec/<versión>/` y ejecuta `node <npm-cli.js> ci --ignore-scripts
   --no-audit --no-fund` (npm-cli.js junto a la instalación de Node, sin el shim `npm.cmd`);
   idempotente: si ya está instalada y coincide, no hace nada.
3. **`forja change`** con los subcomandos de D3: `new`, `list [--specs]`, `show`,
   `instructions`, `status`, `validate` (siempre `--strict`), `plan`, `sync`, `archive`. Opciones
   comunes `--root` (proyecto; por defecto, el directorio actual o la raíz Git que lo contiene),
   `--mission ID` (por defecto, el nombre del cambio) y `--db PATH` (por defecto
   `<forja_home()>/missions/<id>/mission.sqlite3`). `status` combina `openspec status --json`
   con, si hay base, el recuento de estados de la cola y la deriva de `tasks.md`; si no hay base y
   no hay enlaces, informa nivel «cambio» (sin cola).
4. **`tasks.md`** (`forja/change/tasks.py`): parser que conserva bytes y finales de línea;
   reconoce casillas `- [ ]`/`- [x]` con la semántica de OpenSpec (hecha si la caja contiene solo
   `x`/`X` con espacios opcionales) y el enlace final `(forja: ID[, ID…])`. Reglas de `sync`,
   `plan` y `archive` exactamente como en D4. Lectura de SQLite en solo lectura
   (`file:…?mode=ro`, tabla `task`, columnas `id` y `state`); no importes la escritura del motor.
   Escritura atómica (archivo temporal + `os.replace`). `sync` sin `--write` solo informa.
   Códigos: 0 sin cambios pendientes, 1 cambios pendientes (sin `--write`), 2 conflictos, 3 error
   de entrada (enlace inexistente, base no encontrada cuando hay enlaces, archivo ausente).
5. **`forja openspec -- ARGS`**: passthrough de diagnóstico con el binario fijado.
6. **`archive`**: comprueba en orden validación estricta, base y tareas enlazadas completadas,
   sincronización (aplica `sync --write` si solo falta eso) y ninguna casilla abierta; después
   `openspec archive <cambio> -y`. Nunca `--no-validate`.

## Pruebas (obligatorias)

Biblioteca estándar, sin red y sin la instalación real de npm en las pruebas unitarias: simula el
paquete con un directorio temporal (`package.json` + un `bin/openspec.js` mínimo ejecutado por el
`node` real si existe; si no hay `node`, `skipUnless`). Cubre: resolución y rechazo por versión,
entorno sin telemetría, `setup --check` sin escrituras, parser (bytes y CRLF preservados),
`sync` (marca, conflicto sin escritura, ID inexistente, casillas sin enlace intactas,
idempotencia), `plan` (IDs, enlaces, repetición sin duplicados, lote aceptado por
`forja.mission.plan` si puedes validarlo sin escribir en una base real; si no, una base temporal),
y las puertas de `archive`. Ejecuta toda la suite:
`python -X utf8 -m unittest discover -s tests -t .` y deja el resultado literal en tu informe.

## Entrega

`RESULT-IMPL-CHANGE.md`: archivos creados o modificados, decisiones que tomaste dentro del
diseño, comandos con su ayuda resumida, resultado literal de la suite, limitaciones y lo que no
comprobaste (por ejemplo, `npm ci` real si tu sandbox no tiene red).
