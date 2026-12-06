# Proposal

## Why

Encargo FORJA v0.1 (06/12/2026, responsable: Alejandro). Claude Code y Codex deben conocer sus
recursos antes de aceptar o delegar un encargo. Hoy solo existe `cuota-codex.sh` (Reparto Bike 2),
que lee el último `rate_limits` de las sesiones JSONL de Codex y asume exactamente dos ventanas; de
Claude no se registra nada. La auditoría de cuota del 06/12/2026 mostró que un encargo puede
agotar la ventana de 5 h en minutos, así que la consulta tiene que ser fiable, local y gratuita.

## What Changes

- Nueva herramienta `forja quota` (Python, biblioteca estándar) con `status`, `status --json`,
  `check <proveedor>` y `doctor`, utilizable desde cualquier repositorio.
- Codex: consulta oficial `account/rateLimits/read` de Codex App Server como fuente principal
  (solo `initialize` y la lectura de cuota; nunca hilos ni turnos) y los registros JSONL de
  sesiones como respaldo.
- Claude: comando `forja statusline` para el mecanismo nativo `statusLine` de Claude Code, que
  persiste solo los metadatos necesarios; instalación y retirada reversibles en
  `~/.claude/settings.json` con copia de seguridad.
- Contrato común normalizado para ambos proveedores, con frescura (reciente, antiguo,
  desconocido) y disponibilidad (disponible, reserva, agotado, desconocido).
- Reserva configurable de Codex para QA (10 % por defecto) en todas sus ventanas.

Comprobado antes de proponer: la consulta de App Server funciona con Codex CLI 0.166.0 en Windows
y no crea sesiones. Pendiente de comprobar: que la extensión de VS Code ejecute la statusline.

Fuera de alcance: selección automática de modelos, agentes o razonamiento; hooks que bloqueen
delegaciones; dashboards; analítica de consumo; endpoints no documentados.

## Capabilities

### New Capabilities

- `quota-monitor`: consulta determinista y local de la cuota de Claude Code y Codex, contrato
  normalizado, estados de frescura y disponibilidad, reserva de QA y diagnóstico.

### Modified Capabilities

## Impact

- Código nuevo en `forja/` y lanzadores en `bin/`; pruebas en `tests/`.
- Datos de ejecución fuera de Git: `%LOCALAPPDATA%\forja` (Windows) o `~/.local/state/forja`, o
  `FORJA_HOME`.
- Configuración global: `statusLine` en `~/.claude/settings.json`, solo con `forja statusline
  install` y con copia previa. No se modifica la configuración de Codex.
- Responsable del bloque: Claude Code (misión inicial). Sin trabajo paralelo de Codex.
