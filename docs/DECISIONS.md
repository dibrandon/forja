# Decisiones técnicas transversales

Una fila por decisión, con fecha y quién la tomó. Las decisiones del responsable prevalecen.

| Id | Fecha | Decisión | Quién | Motivo |
| --- | --- | --- | --- | --- |
| D-001 | 06/12/2026 | FORJA es caja de herramientas, no orquestador ni gestor de proyectos. DW Forge (`central-agentes-lab`) queda fuera y sin modificar | Responsable | Encargo v0.1 |
| D-002 | 06/12/2026 | Herramientas deterministas en Python 3.11+ con biblioteca estándar, sin paquetes instalados | Responsable | Encargo v0.1; Windows, PowerShell y Git Bash |
| D-003 | 06/12/2026 | Codex App Server (`account/rateLimits/read`) es la fuente principal de cuota de Codex; JSONL como respaldo e histórico | Claude, tras la prueba real | El encargo lo pedía si la prueba funcionaba; funcionó |
| D-004 | 06/12/2026 | Datos de ejecución en `FORJA_HOME` (por defecto `%LOCALAPPDATA%\forja`), nunca en el repositorio | Claude | No publicar datos de uso de las cuentas |
| D-005 | 06/12/2026 | No modificar el PATH del usuario; lanzadores por ruta absoluta | Claude | Evitar cambios globales no pedidos; se documenta cómo añadirlo |
| D-006 | 06/12/2026 | Flujo Git canónico en docs/GIT-WORKFLOW.md: identidad del responsable, ramas con prefijo, `--no-ff`, commits con Context/Changes/Validation/Notes | Responsable (enmienda) | Preservar autoría y el árbol Git |
| D-007 | 06/12/2026 | Identidad Git de FORJA a nivel de repositorio: `dibrandon <diazbrandonalejandro@gmail.com>` | Claude, comprobado | Correo público del perfil GitHub autenticado; misma identidad que RP2. Si el responsable prefiere su nombre completo como `user.name`, cambiarlo para los commits futuros (no reescribir los existentes) |
| D-008 | 06/12/2026 | La metodología Claude–Codex se documenta en docs/ (no en un directorio `collaboration/` aparte) | Claude | Estructura más sencilla, como permitía el encargo |
| D-009 | 06/12/2026 | Codex no lanza a Claude y no se construye un canal para ello. FORJA se trabaja desde FORJA; el resto, desde Claude. Codex coordina por archivos | Responsable | Ya conocido y descartado antes por sobreingeniería |
| D-010 | 06/12/2026 | La cuota de Claude se lee con `/usage` (`usage_report`, experimental) como fuente principal; la statusline queda complementaria. Se archivan `quota-monitor-0612` (con la tarea 3.3 de statusline sin cerrar) y `claude-usage-quota-0612` | Responsable | Mejor una lectura automática con riesgo de cambio de formato que ninguna; si cambia, se usa el respaldo |
