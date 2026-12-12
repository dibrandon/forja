# Brief REV · Revisión técnica independiente de FORJA v0.6.0

Misión FORJA `ingenieria-unificada`. Coordinador: Claude Code. Eres el revisor técnico
independiente (`executor: codex`). No abras ciclos, no lances agentes, no modifiques código ni
documentos: solo lees y escribes tu informe.

## Alcance

Todo lo que la rama `feat/ingenieria-unificada` cambia respecto a `b6f69ca` (v0.5.1): consulta
`git diff b6f69ca -- .` y `git log b6f69ca..HEAD` si tu sandbox lo permite; si no, lee los
archivos que enumeran los informes `coordination/RESULT-*.md` y el diseño. Incluye los cambios
aún sin confirmar del árbol de trabajo.

Contrasta con `openspec/changes/ingenieria-unificada/design.md`, sus deltas en `specs/` y la orden
de Dirección resumida en `proposal.md`.

## Qué revisar

1. **Corrección:** `forja/change/` (resolución y ejecución de OpenSpec, parser de `tasks.md`,
   `plan`, `sync`, `archive`), `forja adopt` (modos, precondiciones, idempotencia, retirada de
   skills, bloques delimitados), `forja mission start` y el desglose del ETA.
2. **Seguridad y privacidad:** subprocess sin shell, rutas fuera del proyecto, escritura atómica,
   telemetría de OpenSpec desactivada, ninguna escritura global, ninguna red salvo `forja setup`,
   sin datos privados en pruebas.
3. **Preservación:** que `adopt` y `sync` no puedan destruir modificaciones legítimas
   (skills personalizadas, casillas, specs, cambios activos, `mision-activa`).
4. **Coherencia documental:** contradicciones restantes entre AGENTS.md, CLAUDE.md, `docs/`,
   plantillas y skill `forja`, y con las decisiones D-032–D-035.
5. **Cumplimiento** de la definición de terminado de la orden (§17) y de los deltas.

## Entrega

Un único archivo: `openspec/changes/ingenieria-unificada/review/REVIEW-CODEX.md` con hallazgos
numerados, gravedad P0 (bloquea la publicación) a P3 (menor), archivo y línea, reproducción o
razonamiento verificable y corrección sugerida. Termina con un veredicto: «publicable», «publicable
tras corregir P0/P1» o «no publicable», y lo que no pudiste comprobar.
