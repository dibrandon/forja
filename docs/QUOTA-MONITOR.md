# Quota Monitor

Consulta local y determinista de la cuota de Claude Code y Codex. No consume inferencia. Cambio
OpenSpec: `quota-monitor-0612`.

## Uso

```text
forja quota status            # todos los proveedores, texto
forja quota status --json     # contrato forja.quota/1
forja quota status --offline  # sin consultar Codex App Server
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
| Claude | Statusline nativa: Claude Code pasa `rate_limits.five_hour` / `seven_day`, modelo, `effort` y `context_window` | Ninguno |

Comprobado el 06/12/2026 con Codex CLI 0.166.0 en Windows: respuesta en 0,8–2 s, ventanas de 5 h
y 7 días, y ningún archivo de sesión nuevo.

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
  "jsonl_max_files": 30
}
```

Variables: `FORJA_HOME`, `CODEX_HOME`, `CLAUDE_CONFIG_DIR`, `FORJA_CODEX_BIN`, `FORJA_PYTHON`.

En `FORJA_HOME` solo se guardan `claude-statusline.json` y `codex-appserver.json`, fuera de Git.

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

- **La extensión de VS Code de Claude Code (2.1.337) no ejecutó la statusline durante la misión
  del 06/12.** Falta verla en una sesión interactiva de la CLI de Claude Code; hasta entonces
  Claude aparece como `unknown`. `forja quota doctor` lo indica.
- La fecha de observación de Claude es aproximada (debounce de 300 ms y estimación en la primera
  ejecución).
- Codex App Server está marcado como experimental; su protocolo puede cambiar.
- Los registros JSONL solo reflejan el uso de este equipo; el consumo desde la web, el móvil u
  otros equipos no aparece hasta la siguiente consulta a App Server.
- Se evalúan todos los cubos de Codex (`limit_id`); hoy solo existe `codex`.
- Sin selección automática de modelos, agentes ni razonamiento (fuera de alcance).
