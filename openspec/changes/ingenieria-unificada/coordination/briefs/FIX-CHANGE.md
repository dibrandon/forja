# Brief FIX-CHANGE · Correcciones de la revisión en `forja change` y el adaptador

Misión `ingenieria-unificada`. Coordinador: Claude Code. Tarea automática (`executor: codex`).
No abras ciclos, no lances agentes, sin Git de escritura.

## Lee primero

`openspec/changes/ingenieria-unificada/review/REVIEW-CODEX.md` (tu revisión: hallazgos 2, 3, 4,
5, 8, 9, 10, 11 y la parte de `plan` del 13), `evidence/VAL-E2E.md` y
`validation/RESULT-E2E-KIT.md` si existen (defectos observados en los recorridos), `design.md`
(D2–D4) y el código de `forja/change/`.

## Archivos

Puedes modificar `forja/change/` (salvo `vendor/`), `tests/test_change_*.py` y crear
`openspec/changes/ingenieria-unificada/coordination/RESULT-FIX-CHANGE.md`. No toques
`forja/adopt.py`, `forja/mission/`, `docs/`, `templates/` ni otros archivos del cambio: otra tarea
corrige `adopt` después de ti con tu adaptador.

## Correcciones decididas por el coordinador

1. **Aislamiento global de OpenSpec (hallazgos 2 y 4).** Toda ejecución del adaptador fija
   `XDG_CONFIG_HOME` y `XDG_DATA_HOME` en directorios propiedad de FORJA
   (`<forja_home()>/openspec/xdg/config` y `…/xdg/data`, creados si faltan), de modo que OpenSpec
   no lee ni escribe `%APPDATA%\openspec`, `%LOCALAPPDATA%\openspec` ni sus equivalentes, ni hereda
   un `defaultStore`. Prueba con el paquete real (si hay `node` y la versión fijada; si no,
   `skipUnless`): un `init --tools none` en un temporal no modifica el `projects.json` global del
   usuario (compara bytes o ausencia antes y después, redirigiendo `LOCALAPPDATA`/`APPDATA`/`HOME`
   del proceso de prueba a temporales) y sí escribe bajo el directorio aislado.
2. **Raíz canónica (4).** Antes de delegar, exige que `<raíz>/openspec/` exista (salvo en las
   operaciones que lo crean) y rechaza un `openspec/config.yaml` con `store:`. Tras `new`,
   comprueba que el cambio quedó en `<raíz>/openspec/changes/<nombre>`.
3. **Passthrough acotado (4).** `forja openspec --` solo admite subcomandos de lectura:
   `--version`, `--help`, `help`, `list`, `show`, `validate`, `status`, `instructions`,
   `schemas`, `templates`. El resto se rechaza con un mensaje que remite a `forja change`.
4. **Identidad de la cola (3).** Antes de usar estados de SQLite, abre la base en solo lectura y
   comprueba que la misión registrada tiene el ID esperado (`--mission` o el nombre del cambio) y
   que su `project_root` resuelto coincide con la raíz del proyecto (o la contiene el worktree del
   cambio). Si no coinciden: error de entrada (3), sin escribir.
5. **`archive` (5).** Si existe base de la misión, todas sus tareas deben estar `completed` o
   `cancelled` (cola drenada), no solo las enlazadas. Rechaza los cambios cuyo esquema no sea
   `spec-driven` (FORJA solo proyecta `tasks.md`).
6. **`plan` (8 y 13).** Nunca sobrescribe un `--output` existente salvo `--force`; si no hay
   tareas nuevas, no escribe el archivo y lo dice. No enlaza las casillas ya marcadas `[x]` (son
   trabajo de nivel 1 ya hecho; siguen rigiéndose por `tasks.md`).
7. **`sync` (9 y 10).** Rechaza un `tasks.md` que sea enlace simbólico. Trata `-->` y cierres de
   comentario como fin del elemento. Un `(forja: …)` que no esté al final del elemento (enlace
   desplazado) es error de entrada en `plan`, `sync` y `archive`.
8. **`status` (11).** Si hay enlaces y no hay proyección disponible, la deriva es «desconocida»
   (texto) y `null` con `error` (JSON), con código 3 para un solo cambio.

Mantén el resto del comportamiento. Añade pruebas para cada corrección y ejecuta la suite
completa (`python -X utf8 -m unittest discover -s tests -t .`); pega el resultado literal.

## Entrega

`RESULT-FIX-CHANGE.md`: corrección por hallazgo con su prueba, resultado literal de la suite y lo
que no comprobaste.
