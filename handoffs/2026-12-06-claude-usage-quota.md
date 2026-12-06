# Handoff · Lectura automática de la cuota de Claude · Claude Code · 06/12/2026

Para: el responsable y cualquier agente que continúe Quota Monitor. Sustituye al handoff de v0.1
solo en lo relativo a la cuota de Claude; el resto de ese handoff sigue vigente.

## Estado

- Rama `feat/claude-usage-quota` (sin integrar, sin publicar). Cambio OpenSpec
  `claude-usage-quota-0612`, todas las tareas con evidencia.
- Resultado: **GO CON LIMITACIONES**. `forja quota status` obtiene la cuota de Claude con
  `claude -p /usage --output-format stream-json` (objeto `usage_report`) y la de Codex con App
  Server, sin intervención humana y sin inferencia.
- Incidente: la primera prueba, lanzada desde Git Bash, convirtió `/usage` en una ruta de Windows y
  produjo **una inferencia** (un turno de Opus y una llamada auxiliar de Haiku). Origen de K-013
  y de la invocación sin shell.
- Las pruebas de la CLI lanzaron una vez el binario real de Claude Code antes de fijar
  `FORJA_CLAUDE_BIN`, con un `CLAUDE_CONFIG_DIR` temporal vacío, es decir, sin autenticación (no
  podía inferir). Hoy todas las pruebas usan un Claude simulado.

## Verificación

```powershell
python -X utf8 -m unittest discover -s tests -t .   # 63 OK
openspec validate --all --strict
bin\forja.cmd quota status
bin\forja.cmd quota doctor                          # solo avisa de la statusline (complementaria)
```

## Pendiente de decisión del responsable

| Tema | Detalle |
| --- | --- |
| Integración | `git merge --no-ff feat/claude-usage-quota` cuando se autorice |
| `usage_report` experimental | Aceptar el riesgo o buscar alternativa si cambia de forma |
| Archivo de cambios | `quota-monitor-0612` (tarea 3.3 de statusline sin cerrar) y después `claude-usage-quota-0612` |

## Cambios fuera del repositorio

- `%LOCALAPPDATA%\forja\claude-usage.json` (última observación de `/usage`) y el directorio vacío
  `claude-usage-cwd\`. Configuración global sin cambios.
