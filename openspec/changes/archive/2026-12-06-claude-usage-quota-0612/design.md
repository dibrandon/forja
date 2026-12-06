# Design

## Context

Claude Code no ofrece un subcomando ni una API documentada que devuelva la cuota del plan. Sí
documenta `/usage` y, en el Agent SDK, su forma estructurada `usage_report`. El modo `-p` con
`--output-format stream-json` emite los mismos mensajes que el SDK. ConPTY y la interpretación del
terminal quedan descartados porque existe una vía estructurada.

## Decisiones técnicas

1. **Invocación fija y sin shell.** Argumentos constantes en una lista de `subprocess`, sin shell,
   con stdin cerrado: `-p /usage --output-format stream-json --verbose --safe-mode
   --strict-mcp-config --no-session-persistence --tools "" --permission-prompts none`. La primera
   prueba, lanzada desde Git Bash, convirtió `/usage` en una ruta de Windows y produjo una
   inferencia: por eso el argumento no pasa nunca por un shell y una prueba fija la lista.
2. **Directorio de trabajo vacío** (`FORJA_HOME/claude-usage-cwd`), para no cargar CLAUDE.md ni
   ajustes de proyecto.
3. **Solo datos estructurados.** Se usa `usage_report.rate_limits.limits`. Si falta (versión antigua,
   token sin `user:profile`, facturación por uso), la consulta falla; nunca se interpreta el texto.
4. **Salvaguarda de inferencia.** Se exige `model == "<synthetic>"` en el mensaje y `num_turns`,
   `duration_api_ms` y `total_cost_usd` iguales a 0 en el resultado. Si no se cumple, se registra
   `inference_detected_at` y la fuente queda desactivada hasta borrar `claude-usage.json`.
5. **Normalización.** Una ventana por fila: `id` = `kind` (más `:modelo` o `:superficie` si la fila
   tiene `scope`), `limit_id` = `kind`, duración por `group` (`session` 300 min, `weekly`
   10 080 min; otras, desconocida), `resets_at` ISO → epoch. Las filas originales se conservan en
   `details.usage_limits`. Límites generales (`scope` nulo) y específicos (con `scope`) quedan
   distinguidos; el contexto de conversación solo procede de la statusline.
6. **Caché y respaldo.** `claude-usage.json` guarda la última observación válida, la fecha del último
   intento y su error. No se lanza otra consulta antes de `claude_usage_min_interval_seconds`
   (300 s) desde el último intento, tenga éxito o no. Se elige la observación más reciente entre
   `/usage` y statusline; los errores de actualización se añaden siempre.
7. **Localización del ejecutable.** `FORJA_CLAUDE_BIN`, `claude` en PATH, `~/.local/bin`, y el binario
   de la extensión de VS Code de versión más alta.
8. **Cierre.** Tiempo límite `claude_usage_timeout_seconds` (30 s); al vencer se mata el árbol de
   procesos con la misma función que App Server.

## Decisiones del responsable

- Si el carácter experimental de `usage_report` es aceptable a medio plazo.
- Si se archiva `quota-monitor-0612` sin la tarea 3.3, ahora que la statusline es complementaria.

## Riesgos

- `usage_report` puede cambiar de forma: la consulta fallaría y se usaría el respaldo.
- Consultas muy frecuentes pueden hacer que Claude Code no pueda volver a pedir los límites durante
  un tiempo («rate limited until…»); el intervalo mínimo lo limita.
- Dos ejecuciones simultáneas de FORJA pueden lanzar dos consultas.
