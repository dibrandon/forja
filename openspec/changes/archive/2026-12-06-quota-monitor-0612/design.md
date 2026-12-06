# Design

## Context

Comprobaciones realizadas el 06/12/2026 antes de diseñar (ver proposal.md):

- Codex CLI 0.166.0 (npm, `codex.CMD`) expone `codex app-server` (JSON-RPC por stdio, una línea
  JSON por mensaje). `generate-json-schema` documenta `account/rateLimits/read` con
  `rateLimits` (vista histórica de un cubo), `rateLimitsByLimitId` (varios cubos),
  `primary`/`secondary` con `usedPercent`, `windowDurationMins` y `resetsAt`, y
  `ordinaryUsageAllowed`, que según el propio esquema no debe deducirse de porcentajes ni fechas.
- Prueba real: `initialize` + `account/rateLimits/read` devolvió el cubo `codex` con 5 h y 7 días;
  el número de sesiones JSONL no cambió.
- Los JSONL de `~/.codex/sessions/AAAA/MM/DD/*.jsonl` contienen eventos `token_count` con
  `rate_limits` en snake_case (`used_percent`, `window_minutes`, `resets_at`).
- Claude Code entrega a la statusline `rate_limits.five_hour` y `seven_day`
  (`used_percentage`, `resets_at`), solo en planes de suscripción y tras la primera respuesta de la
  API; descarta una ventana cuando pasa su `resets_at`. La statusline se ejecuta por eventos
  locales y por `refreshInterval`, que no implican datos nuevos del servidor.

## Goals / Non-Goals

**Goals:** una herramienta pequeña, sin dependencias, que funcione igual desde PowerShell, Git Bash
y Claude Code, y cuyas decisiones sean reproducibles en pruebas.

**Non-Goals:** cachear para ahorrar latencia, medir ritmos de gasto, enrutar trabajo.

## Decisions

- **Paquete `forja` con lanzador `bin/forja.py`.** El lanzador añade la raíz del repositorio a
  `sys.path`, de modo que funciona con cualquier directorio de trabajo y con `python -I`
  descartado. `bin/forja` (Bash) y `bin/forja.cmd` (cmd y PowerShell) lo invocan con `-X utf8`,
  porque la consola de Windows usa cp1252.
- **Lista blanca de métodos en el cliente de App Server.** El cliente rechaza cualquier método que
  no sea `initialize`, `initialized` o `account/rateLimits/read`. Alternativa descartada: `codex
  exec` o sondas con un prompt, que consumen cuota.
- **Fecha de observación de Claude por cambio de contadores.** Una ejecución de la statusline solo
  se considera dato nuevo del servidor si cambia `cost.total_api_duration_ms` de la sesión. Si es
  la primera vez que se ve la sesión, se usa la fecha de modificación del transcript como
  estimación (marcada `estimated`). La ruta del transcript no se guarda.
- **Ventanas por observación.** Cada ventana conserva su propia fecha de observación. Una ventana
  que Claude Code deja de enviar se mantiene con su último valor y se evalúa como reinicio vencido
  (restante desconocido), no como restaurada.
- **Disponibilidad.** `exhausted` si una ventana vigente llega al 100 %, si
  `ordinaryUsageAllowed` es falso o si hay `rateLimitReachedType`; `unknown` sin datos o con todas
  las ventanas vencidas; `reserve` si alguna ventana vigente queda en la reserva o por debajo;
  `available` en otro caso. La frescura (`fresh`, `stale`, `unknown`) es independiente.
- **Configuración en `FORJA_HOME/config.json`** con valores por defecto en código:
  `stale_after_minutes` 30, `reserve_percent` {codex: 10, claude: 0}, `appserver_timeout_seconds` 20.

## Risks / Trade-offs

- [App Server es experimental y su protocolo puede cambiar] → respaldo JSONL, pruebas con un
  servidor simulado y `doctor` para detectarlo.
- [La extensión de VS Code puede no ejecutar `statusLine`] → se documenta como pendiente hasta
  verlo funcionar; `doctor` informa de la antigüedad de la última ejecución.
- [Varias sesiones de Claude escriben el mismo archivo] → escritura atómica (archivo temporal y
  `os.replace`); gana la última observación.
- [La fecha de observación de Claude es aproximada] → se documenta y se distingue de la fecha de
  ejecución local.

## Migration Plan

Instalar con `forja statusline install`; retirar con `forja statusline uninstall`. Ambas crean
copia de `~/.claude/settings.json`. `cuota-codex.sh` sigue funcionando en Reparto Bike 2 y no se
modifica.
