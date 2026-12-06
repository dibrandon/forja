# Quota Monitor

Consulta local y determinista de la cuota de Claude Code y Codex. No consume inferencia.
Especificación vigente: `openspec/specs/quota-monitor/spec.md` (cambios archivados
`quota-monitor-0612` y `claude-usage-quota-0612`).

## Uso

```text
forja quota status            # todos los proveedores, texto
forja quota status --json     # contrato forja.quota/1
forja quota status --offline  # sin lanzar consultas (App Server, /usage): solo datos guardados
forja quota check codex       # 0 suficiente · 1 agotada o solo reserva · 2 desconocida o antigua
forja quota check codex --qa  # permite usar la reserva de QA
forja quota check claude
forja quota doctor            # diagnóstico; 0 solo si todo está bien
forja statusline install      # integra la statusline en ~/.claude/settings.json (con copia)
forja statusline uninstall    # la retira (con copia)
```

Lanzadores, desde cualquier directorio:

- PowerShell o cmd: `D:\dev\forja\bin\forja.cmd quota status`
- Git Bash: `/d/dev/forja/bin/forja quota status`

Para escribir solo `forja`, añadir `D:\dev\forja\bin` al PATH del usuario (no se ha hecho
automáticamente). Requiere Python 3.11 o superior; `FORJA_PYTHON` permite elegir el intérprete.

## Fuentes

| Proveedor | Fuente principal | Respaldo |
| --- | --- | --- |
| Codex | Codex App Server: `initialize` → `initialized` → `account/rateLimits/read`. El cliente rechaza cualquier otro método | Última consulta guardada y `rate_limits` de `~/.codex/sessions/**/*.jsonl` con su marca temporal original |
| Claude | `/usage` bajo demanda: proceso aislado `claude -p /usage --output-format stream-json`, que devuelve el objeto estructurado `usage_report` | Statusline nativa (complementaria) y última observación válida de `/usage` |

Si hay varias observaciones de Claude se usa la más reciente; los errores de actualización se
informan siempre.

Comprobado el 06/12/2026 con Codex CLI 0.166.0 en Windows: respuesta en 0,8–2 s, ventanas de 5 h
y 7 días, y ningún archivo de sesión nuevo.

## Claude: `/usage`

`/usage` es un comando local de Claude Code: no pasa por el bucle de consulta del modelo. En modo
no interactivo, Claude Code lo entrega como mensaje de asistente sintético con un gemelo
estructurado `usage_report` (Agent SDK, `SDKUsageReport`, experimental). FORJA:

- Lanza `claude -p /usage --output-format stream-json --verbose --safe-mode --strict-mcp-config
  --no-session-persistence --tools "" --permission-prompts none` **sin shell** (lista de
  argumentos de `subprocess`), con stdin cerrado y en el directorio vacío
  `FORJA_HOME/claude-usage-cwd`. Usa la autenticación existente; no lee credenciales.
- Solo lee `usage_report.rate_limits.limits`; nunca interpreta el texto del terminal.
- Una ventana por fila del servidor: `session` (5 h), `weekly_all` (7 días) y, si existen, filas
  con `scope` (límites de un modelo o superficie), con id `weekly_scoped:model=<nombre>`. Las filas
  originales quedan en `details.usage_limits`. El contexto de una conversación no forma parte de
  `/usage`: solo lo da la statusline.
- **Salvaguarda de inferencia:** exige `model: <synthetic>` y `num_turns`, `duration_api_ms` y
  `total_cost_usd` a 0. Si no se cumple, la fuente se desactiva (`inference_detected_at` en
  `claude-usage.json`) hasta que una persona lo revise y borre el archivo. La evidencia de la última
  consulta queda en `details.inference_evidence`.
- **Caché:** no se relanza antes de `claude_usage_min_interval_seconds` desde el último intento,
  haya salido bien o mal; entretanto se devuelve la última observación válida
  (`claude-usage-cache`) con el error del último intento. Tiempo límite:
  `claude_usage_timeout_seconds`; al vencer se mata el árbol de procesos.
- Ejecutable: `FORJA_CLAUDE_BIN`, `claude` en PATH, `~/.local/bin/claude`, o el binario de la
  extensión de VS Code de versión más alta
  (`~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude.exe`).

Comprobado el 06/12/2026 con Claude Code 2.1.337 (binario de la extensión), plan Pro, Windows 11:
respuesta en 1,8–3,6 s, `num_turns 0`, `duration_api_ms 0`, `total_cost_usd 0`, `modelUsage {}`,
sin transcript guardado y sin procesos residuales. Valores coincidentes con el `rate_limit_event`
del servidor.

## Contrato `forja.quota/1`

Por proveedor: `provider`, `source`, `observed_at`, `age_seconds`, `freshness`
(`fresh`/`stale`/`unknown`), `availability` (`available`/`reserve`/`exhausted`/`unknown`),
`reserve_percent`, `plan`, `blocked`, `windows`, `details`, `notes`, `errors`.

Por ventana: `id`, `limit_id`, `label`, `duration_minutes`, `used_percent`, `remaining_percent`,
`resets_at`, `reset_passed`, `observed_at`, `observed_at_estimated`, `state`.

Reglas:

- Sin observación → `unknown`; los porcentajes restantes son `null`, nunca 100.
- Observación más antigua que `stale_after_minutes` → `stale`; `check` devuelve 2.
- Reinicio vencido sin observación posterior → `reset_passed: true`, restante `null`; no se
  supone restaurada.
- 100 % usado, `ordinaryUsageAllowed: false` o `rateLimitReachedType` → `exhausted`.
- Restante ≤ reserva en alguna ventana → `reserve`.
- Se informan todas las ventanas recibidas, sean una, dos o más.

## Configuración

`FORJA_HOME/config.json` (por defecto `%LOCALAPPDATA%\forja` en Windows o
`~/.local/state/forja`):

```json
{
  "stale_after_minutes": 30,
  "reserve_percent": {"codex": 10, "claude": 0},
  "appserver_timeout_seconds": 20,
  "jsonl_max_files": 30,
  "claude_usage_timeout_seconds": 30,
  "claude_usage_min_interval_seconds": 300
}
```

Variables: `FORJA_HOME`, `CODEX_HOME`, `CLAUDE_CONFIG_DIR`, `FORJA_CODEX_BIN`, `FORJA_CLAUDE_BIN`,
`FORJA_PYTHON`.

En `FORJA_HOME` solo se guardan `claude-statusline.json`, `claude-usage.json`, `codex-appserver.json`
y el directorio vacío `claude-usage-cwd/`, fuera de Git.

## Statusline de Claude

- Se distingue la **ejecución local** (`statusline_last_run_at`) de la **observación del
  servidor** (`observed_at` de cada ventana). Una ventana solo se actualiza cuando cambia
  `cost.total_api_duration_ms` de la sesión, es decir, tras una respuesta de la API. En la primera
  ejecución de una sesión se toma la fecha del transcript como estimación
  (`observed_at_estimated: true`).
- Claude Code descarta una ventana cuando pasa su `resets_at`; FORJA conserva el último valor y la
  marca como reinicio vencido.
- Se persisten modelo, `effort`, uso de contexto, versión, ventanas y fechas. No se guardan ruta de
  trabajo, transcript, identificador de sesión ni coste.
- `rate_limits` solo existe en planes de suscripción (Pro, Max, Ultra) y tras la primera respuesta
  de la API de la sesión.
- Si ya hay una statusline ajena, `install` se niega. Para combinarlas, llamar a
  `forja statusline` desde el script propio pasando el mismo JSON por stdin.

Cambio aplicado el 06/12/2026: `statusLine` añadida a `C:\Users\kuro\.claude\settings.json`, copia
en `settings.json.forja-backup-20261206T165438`. Retirada: `forja statusline uninstall`.

## Limitaciones

- `usage_report` es experimental: si cambia de forma, la consulta falla y se usa el respaldo.
  Solo existe con autenticación de claude.ai con plan conocido o alcance `user:profile` y sin
  facturación por uso; un token de `claude setup-token` no basta.
- `/usage` pide los límites al servidor a través de Claude Code: consultas muy seguidas pueden
  provocar «rate limited until…» en Claude Code; por eso hay intervalo mínimo. `doctor` lanza
  siempre una consulta real y no usa la caché.
- La ausencia de cambio en los porcentajes no demuestra consumo cero; la evidencia de que no hay
  inferencia son los campos del resultado (modelo sintético, 0 turnos, 0 ms de API, coste 0).
- Dos ejecuciones simultáneas de FORJA pueden lanzar dos consultas.
- Con plan Pro el servidor solo informa `session` y `weekly_all`; las filas por modelo
  (`weekly_scoped`) no se han observado en real.
- **La extensión de VS Code de Claude Code (2.1.337) no ejecutó la statusline durante la misión
  del 06/12.** Con `/usage` ya no es necesaria; queda como fuente complementaria.
- La fecha de observación de Claude es aproximada (debounce de 300 ms y estimación en la primera
  ejecución).
- Codex App Server está marcado como experimental; su protocolo puede cambiar.
- Los registros JSONL solo reflejan el uso de este equipo; el consumo desde la web, el móvil u
  otros equipos no aparece hasta la siguiente consulta a App Server.
- Se evalúan todos los cubos de Codex (`limit_id`); hoy solo existe `codex`.
- Sin selección automática de modelos, agentes ni razonamiento (fuera de alcance).
