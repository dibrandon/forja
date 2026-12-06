# Handoff · Lectura automática de la cuota de Claude · Claude Code · 06/12/2026

Para: el responsable y cualquier agente que continúe Quota Monitor. Sustituye al handoff de v0.1
solo en lo relativo a la cuota de Claude; el resto de ese handoff sigue vigente.

## Estado

- Rama `feat/claude-usage-quota`, integrada en `main` con `--no-ff` por autorización del
  responsable (06/12/2026). Cambios OpenSpec `quota-monitor-0612` y `claude-usage-quota-0612`
  archivados; especificación vigente en `openspec/specs/quota-monitor/spec.md` (D-010).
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

## Decisiones tomadas (D-010)

- Integración en `main` autorizada.
- Se acepta que `usage_report` sea experimental: si cambia de forma, la consulta falla de forma
  visible y se usa el respaldo.
- Archivados `quota-monitor-0612` (tarea 3.3 sin cerrar, anotada) y `claude-usage-quota-0612`.

## Pendiente

- Publicar `main` en el remoto (push), si el responsable lo autoriza.
- Si `usage_report` cambia de forma en una versión futura de Claude Code, adaptar
  `forja/quota/claude_usage.py` y sus pruebas.

## Cambios fuera del repositorio

- `%LOCALAPPDATA%\forja\claude-usage.json` (última observación de `/usage`) y el directorio vacío
  `claude-usage-cwd\`. Configuración global sin cambios.
