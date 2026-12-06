# Tasks

## 1. Contrato y evaluación

- [x] 1.1 Modelo normalizado de proveedor y ventana con frescura y disponibilidad; verificado por pruebas de sin datos, antiguo, reinicio vencido, agotado y reserva.
- [x] 1.2 Configuración con valores por defecto y `FORJA_HOME/config.json`; verificado por prueba de configuración parcial y archivo inválido.

## 2. Codex

- [x] 2.1 Cliente de App Server con lista blanca de métodos, tiempo límite y cierre del proceso; verificado con un servidor simulado (respuesta correcta, error, silencio).
- [x] 2.2 Lector de JSONL de respaldo con varios `limit_id`, líneas corruptas y ventanas variables; verificado con fixtures sintéticos.
- [x] 2.3 Prueba real con el perfil autenticado; verificada comparando el número de sesiones antes y después.

## 3. Claude

- [x] 3.1 `forja statusline`: ingesta, persistencia mínima y línea de estado; verificado por pruebas de ejecución repetida sin cambio de contadores y ventana desaparecida.
- [x] 3.2 `forja statusline install` y `uninstall` reversibles con copia; verificado con un `settings.json` temporal.
- [ ] 3.3 Instalación real en `~/.claude/settings.json` y comprobación de ejecución por Claude Code. Instalada el 06/12/2026 con copia; pendiente: la extensión de VS Code no la ejecutó durante la misión, falta verla en la CLI de Claude Code. Se archiva sin cerrar por decisión del responsable (06/12/2026, D-010): la statusline pasa a ser complementaria porque `claude-usage-quota-0612` lee la cuota con `/usage`.

## 4. Interfaz

- [x] 4.1 `forja quota status` y `--json`, `check claude|codex` con códigos 0/1/2 y `--qa`; verificado por pruebas de la CLI.
- [x] 4.2 `forja quota doctor`; verificado por prueba con componentes ausentes y ejecución real.
- [x] 4.3 Lanzadores `bin/forja`, `bin/forja.cmd`; verificados desde PowerShell y Git Bash fuera del repositorio.

## Workflow follow-up

- Archivar el cambio con `openspec archive quota-monitor-0612` cuando las tareas tengan evidencia.
