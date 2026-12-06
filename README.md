# FORJA

Caja de herramientas de ingeniería para el desarrollo de software asistido por Claude Code y
Codex: herramientas deterministas, metodología de colaboración y conocimiento transversal que se
trasladan a cualquier proyecto.

FORJA no es un orquestador, ni un gestor de proyectos, ni una nueva inteligencia artificial.
Dos agentes, herramientas comunes y proyectos independientes.

## Contenido (v0.3)

| Pieza | Dónde |
| --- | --- |
| Quota Monitor (`forja quota …`): Claude por `/usage`, Codex por App Server | [forja/](forja/), [docs/QUOTA-MONITOR.md](docs/QUOTA-MONITOR.md) |
| Flujo Git canónico | [docs/GIT-WORKFLOW.md](docs/GIT-WORKFLOW.md) |
| Metodología Claude–Codex | [docs/COLLABORATION.md](docs/COLLABORATION.md) |
| Prácticas OpenSpec recuperadas | [docs/OPENSPEC-PRACTICES.md](docs/OPENSPEC-PRACTICES.md) |
| Protocolo universal de adopción («Implementa FORJA en este proyecto») y plantillas | [docs/ADOPTION.md](docs/ADOPTION.md), [templates/](templates/) |
| Conocimiento transversal y decisiones | [docs/knowledge/](docs/knowledge/README.md), [docs/DECISIONS.md](docs/DECISIONS.md) |
| Especificaciones de FORJA | [openspec/](openspec/) |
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

## Estado

v0.3 del 06/12/2026. Limitaciones abiertas y siguientes pasos: [CHANGELOG.md](CHANGELOG.md) y el
handoff más reciente en [handoffs/](handoffs/).
