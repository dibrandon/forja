# Brief FIX-ADOPT · Correcciones de la revisión en `forja adopt`

Misión `ingenieria-unificada`. Coordinador: Claude Code. Tarea automática (`executor: claude`).
No abras ciclos, no lances agentes, sin Git de escritura en este repositorio.

## Lee primero

`openspec/changes/ingenieria-unificada/review/REVIEW-CODEX.md` (hallazgos 2, 6, 7, 9 y 15),
`coordination/RESULT-FIX-CHANGE.md` (el adaptador ya aísla la configuración y los datos globales
de OpenSpec), `evidence/VAL-E2E.md` y `validation/RESULT-E2E-KIT.md` si existen,
`coordination/RESULT-IMPL-ADOPT.md` y `forja/adopt.py`.

## Archivos

Puedes modificar `forja/adopt.py`, `tests/test_adopt*.py` y crear
`openspec/changes/ingenieria-unificada/coordination/RESULT-FIX-ADOPT.md`. No toques
`forja/change/`, `forja/mission/`, `docs/`, `templates/` ni otros archivos.

## Correcciones decididas por el coordinador

1. **Destinos ignorados (6).** Si algún archivo que la adopción debe crear o modificar está
   ignorado por Git (incluidos `docs/FORJA.md` y lo que generaría `init`), es conflicto
   **bloqueante**: no se escribe nada. Una sustitución de bloque cuya copia preservada no puede
   escribirse no se aplica.
2. **`mision-activa` intacto (7).** La búsqueda de títulos e historiales en `docs/FORJA.md` ignora
   los intervalos de cualquier bloque `forja:start … forja:end`. Comprueba, tras planificar, que
   cada bloque `mision-activa` es idéntico byte a byte antes y después; si no, detente con 3.
3. **Repetición de `--apply` (15).** Si el árbol tiene cambios pero el plan no tiene acciones,
   `--apply` devuelve 0 («al día») sin escribir; el árbol limpio solo se exige cuando hay acciones.
4. **Revalidación al aplicar (9).** Justo antes de escribir o eliminar cada archivo, comprueba que
   sus bytes siguen siendo los que se leyeron al planificar; si cambiaron, detente con 3 sin seguir
   escribiendo e informa la recuperación con Git.
5. **Sin escrituras globales (2).** Con el adaptador corregido, añade una prueba con el OpenSpec
   real (opcional como las de `test_adopt_openspec_real.py`) que redirija `LOCALAPPDATA`,
   `APPDATA` y `HOME` a temporales y verifique que una adopción `nuevo` y una de `openspec` no
   crean ni modifican nada fuera del proyecto salvo el directorio aislado de FORJA.

Añade pruebas para cada corrección y ejecuta la suite completa
(`python -X utf8 -m unittest discover -s tests -t .`) y las opcionales con
`FORJA_ADOPT_REAL_OPENSPEC=1`; pega los resultados literales.

## Entrega

`RESULT-FIX-ADOPT.md`: corrección por hallazgo con su prueba, resultados literales y lo no
comprobado.
