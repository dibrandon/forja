# Tasks

## 1. Contrato y evaluación

- [ ] 1.1 Modelo normalizado de proveedor y ventana con frescura y disponibilidad; verificado por pruebas de sin datos, antiguo, reinicio vencido, agotado y reserva.
- [ ] 1.2 Configuración con valores por defecto y `FORJA_HOME/config.json`; verificado por prueba de configuración parcial y archivo inválido.

## 2. Codex

- [ ] 2.1 Cliente de App Server con lista blanca de métodos, tiempo límite y cierre del proceso; verificado con un servidor simulado (respuesta correcta, error, silencio).
- [ ] 2.2 Lector de JSONL de respaldo con varios `limit_id`, líneas corruptas y ventanas variables; verificado con fixtures sintéticos.
- [ ] 2.3 Prueba real con el perfil autenticado; verificada comparando el número de sesiones antes y después.

## 3. Claude

- [ ] 3.1 `forja statusline`: ingesta, persistencia mínima y línea de estado; verificado por pruebas de ejecución repetida sin cambio de contadores y ventana desaparecida.
- [ ] 3.2 `forja statusline install` y `uninstall` reversibles con copia; verificado con un `settings.json` temporal.
- [ ] 3.3 Instalación real en `~/.claude/settings.json` y comprobación de ejecución por Claude Code.

## 4. Interfaz

- [ ] 4.1 `forja quota status` y `--json`, `check claude|codex` con códigos 0/1/2 y `--qa`; verificado por pruebas de la CLI.
- [ ] 4.2 `forja quota doctor`; verificado por prueba con componentes ausentes y ejecución real.
- [ ] 4.3 Lanzadores `bin/forja`, `bin/forja.cmd`; verificados desde PowerShell y Git Bash fuera del repositorio.

## Workflow follow-up

- Archivar el cambio con `openspec archive quota-monitor-0612` cuando las tareas tengan evidencia.
