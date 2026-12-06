# Proposal

## Why

Encargo «FORJA — Lectura automática de la cuota de Claude» (06/12/2026, responsable: Alejandro).
Quota Monitor solo conoce la cuota de Claude a través de la statusline, y la extensión de VS Code
(Claude Code 2.1.337) no la ha ejecutado nunca (tarea 3.3 de `quota-monitor-0612`, K-008). Sin
intervención manual, `forja quota status` no tiene datos de Claude.

## What Changes

- Nueva fuente de Claude, `claude-usage`: lanza un proceso aislado y no interactivo de Claude Code
  (`claude -p /usage --output-format stream-json`), sin shell, sin herramientas, sin plugins, sin
  MCP y sin guardar la sesión, y lee el objeto estructurado `usage_report` que Claude Code adjunta
  al mensaje sintético del comando local `/usage`.
- Prioridad de fuentes de Claude: `/usage` bajo demanda; statusline como complemento; última
  observación válida guardada como respaldo, con su antigüedad y el error de actualización.
- Caché con intervalo mínimo entre consultas y tiempo límite; `--offline` tampoco lanza `/usage`.
- Salvaguarda: si la respuesta muestra cualquier indicio de inferencia (modelo no sintético,
  turnos, tiempo de API o coste distintos de cero), la fuente se desactiva hasta que una persona la
  reactive.
- `doctor` comprueba el ejecutable de Claude Code y la consulta `/usage`; los avisos de la
  statusline dejan de ser fallos porque pasa a ser complementaria.

Comprobado antes de proponer (06/12/2026, Claude Code 2.1.337, plan Pro, Windows 11):
- Documentación oficial: `/usage` muestra los límites del plan; el Agent SDK documenta
  `SDKUsageReport` (`usage_report`, experimental) y que `/usage` enviado como prompt llega como
  mensaje de asistente sin pasar por el bucle de consulta.
- Prueba real: respuesta en 1,9 s con `model: <synthetic>`, `num_turns: 0`, `duration_api_ms: 0`,
  `total_cost_usd: 0`, `modelUsage: {}`; ventanas `session` y `weekly_all` con valores coincidentes
  con el `rate_limit_event` del servidor un minuto antes. Ningún proceso residual.

Fuera de alcance: consultas periódicas en segundo plano, interpretación de la salida de terminal,
ConPTY, endpoints privados, extracción de credenciales, cambios en el proveedor de Codex, el resto
del informe de `/usage` (estadísticas y recomendaciones).

## Capabilities

### New Capabilities

### Modified Capabilities

- `quota-monitor`: nueva fuente principal de Claude basada en `/usage`, con caché, respaldo y
  salvaguarda de inferencia. Se añade como requisitos nuevos porque `quota-monitor-0612` aún no está
  archivado.

## Impact

- Código: `forja/quota/claude_usage.py` (nuevo), `service.py`, `config.py`, `doctor.py`, `cli.py`;
  pruebas en `tests/`; documentación en `docs/QUOTA-MONITOR.md`.
- Datos de ejecución fuera de Git: `claude-usage.json` y el directorio vacío `claude-usage-cwd/` en
  `FORJA_HOME`.
- Sin cambios en configuraciones globales ni en Codex.
- Responsable: Claude Code. Sin trabajo paralelo de Codex.
