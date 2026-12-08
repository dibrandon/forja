# Brief Codex 2 · Segunda revisión del saneamiento y de las correcciones (solo lectura)

- **Base:** `feat/fix-unico-v0.3.1` en `D:\dev\forja`, `HEAD` actual (`git rev-parse HEAD`). Tu
  revisión 1 está en `coordination/REVIEW-CODEX-1.md`.
- **Modo:** solo lectura, sin contactar remotos. **Papel:** revisor independiente (tarea 2.4).

## B · Saneamiento v3

Archivos en `%LOCALAPPDATA%\forja\backups\`:

- `codex-default.rules.20261208T2035.bak`: copia original;
- `….sanitized-v3`: archivo saneado;
- `….manifest-v3.md`: manifiesto.

El archivo vivo es `~/.codex/rules/default.rules`. Comprueba:

1. Que el archivo vivo es idéntico a la v3 y que la v3 es la copia original sin las líneas
   listadas en el manifiesto, sin otros cambios.
2. Que ninguna de las 38 reglas conservadas permite escribir, publicar, desplegar, tocar
   credenciales o ejecutar código variable con ningún argumento posterior al prefijo. Busca
   opciones de escritura o ejecución que se me hayan escapado, como hice yo con `rg --pre`,
   `--output` o `--upload-pack`.
3. La restauración que describe el manifiesto.

Veredicto: aprobado, aprobado con cambios o rechazado, con los casos de
`codex execpolicy check` que ejecutes.

## A · Correcciones del plan

Comprueba que tus hallazgos de la revisión 1 quedan resueltos en el `HEAD` actual:

- `design.md`: D3, D4 (resultado del debate O05), D5 y D8;
- `specs/forja-adoption` y `specs/mission-continuity`: liberación explícita;
- `docs/COLLABORATION.md` §3;
- `tasks.md`: 2.4, 5.0, 5.3, 6.3 y 9.2.

Indica cuáles siguen abiertos y por qué. Revisa también, con una ronda acotada, la normativa del
bloque B (`docs/COLLABORATION.md`, `docs/GIT-WORKFLOW.md`, `docs/DECISIONS.md` D-014–D-020 y
`docs/knowledge/README.md` K-017–K-022). Busca contradicciones con los doce puntos o reglas que
aparezcan como norma sin estar aprobadas.

## Entregable

Respuesta final de 80 líneas como máximo. Cada hallazgo con gravedad, evidencia (archivo y línea)
y propuesta.
