# FORJA

Sistema común de ingeniería para el desarrollo asistido por Claude Code y Codex. Reúne
herramientas deterministas, metodología de colaboración y conocimiento transversal. La
orquestación local usa una cola SQLite por misión y ciclos finitos. Claude y Codex son
ejecutores automáticos y coordinadores intercambiables, con relevo registrado
([D-021–D-029](docs/DECISIONS.md)). FORJA v0.5.0 es una herramienta operativa: cuando Dirección
lo invoca en un proyecto, se usa sin pilotos ([notas de versión](docs/RELEASE-v0.5.0.md)).

«Misión activa» rige alcance, autorizaciones, decisiones, bloques y reservas. SQLite registra el
estado de tareas, intentos y coordinador, y `forja mission status` muestra el ETA.

## Contenido

| Pieza | Dónde |
| --- | --- |
| Quota Monitor (`forja quota …`): Claude por `/usage`, Codex por App Server | [forja/](forja/), [docs/QUOTA-MONITOR.md](docs/QUOTA-MONITOR.md) |
| Cola local, ejecución, evidencias e informes (`forja mission …`) | [docs/MISSIONS.md](docs/MISSIONS.md) |
| Flujo Git canónico | [docs/GIT-WORKFLOW.md](docs/GIT-WORKFLOW.md) |
| Metodología Claude–Codex | [docs/COLLABORATION.md](docs/COLLABORATION.md) |
| Prácticas OpenSpec recuperadas | [docs/OPENSPEC-PRACTICES.md](docs/OPENSPEC-PRACTICES.md) |
| Protocolo universal de adopción («Implementa FORJA en este proyecto») y plantillas | [docs/ADOPTION.md](docs/ADOPTION.md), [templates/](templates/) |
| Conocimiento transversal y decisiones | [docs/knowledge/](docs/knowledge/README.md), [docs/DECISIONS.md](docs/DECISIONS.md) |
| Especificaciones de FORJA | [openspec/](openspec/) |
| Backlog, defectos conocidos y funcionalidades futuras | [docs/BACKLOG.md](docs/BACKLOG.md) |
| Continuidad entre agentes | [handoffs/](handoffs/) |
| Instrucciones para agentes | [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md) |

## Uso rápido

Requiere Python 3.11 o superior; sin dependencias.

```powershell
D:\dev\forja\bin\forja.cmd quota status          # PowerShell / cmd
D:\dev\forja\bin\forja.cmd quota check codex     # 0 sí · 1 insuficiente · 2 desconocido o antiguo
D:\dev\forja\bin\forja.cmd quota check claude    # lectura con /usage, sin inferencia
D:\dev\forja\bin\forja.cmd quota doctor
```

```bash
/d/dev/forja/bin/forja quota status --json       # Git Bash
```

Pruebas: `python -X utf8 -m unittest discover -s tests -t .`

En una versión que incluya `mission`, consulta `forja mission --help` y sigue el
[ejemplo de alta, ejecución e informe](docs/MISSIONS.md#ejemplo-en-powershell).

## Estado

Consulta [CHANGELOG.md](CHANGELOG.md) para el historial de versiones y
[handoffs/](handoffs/) para el estado y la validación de la misión en curso.
