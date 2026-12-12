# Plantillas

Lo que FORJA incorpora a un proyecto. `forja adopt` instala y actualiza la parte determinista;
el agente completa lo que exige criterio según [../docs/ADOPTION.md](../docs/ADOPTION.md).

| Plantilla | Destino en el proyecto | Quién la gestiona |
| --- | --- | --- |
| `skills/forja/SKILL.md` | `.claude/skills/forja/SKILL.md` y `.agents/skills/forja/SKILL.md` | `forja adopt` (copia literal; sustituye a las skills de OpenSpec) |
| `project/AGENTS.md` | `AGENTS.md` | Bloque `agents`: `forja adopt`. Resto: el agente rellena los `{{…}}` en la adopción inicial |
| `project/CLAUDE.md` | `CLAUDE.md` | Bloque `claude`: `forja adopt` |
| `project/docs/FORJA.md` | `docs/FORJA.md` | `forja adopt` lo crea con lo que sabe y `PENDIENTE: …` en el resto, y gestiona el bloque `version` y el historial. El agente completa los datos |
| `project/openspec/config.yaml` | `openspec/config.yaml` | `forja adopt`, solo en un proyecto sin `openspec/`. El agente completa los `{{…}}` |
| `project/docs/HANDOFF.md` | `docs/HANDOFF.md` | `forja adopt`, solo si no hay ningún bloque `mision-activa` ni carpeta de coordinación |
| `project/coordination/` | `docs/coordination/` | Igual que el handoff. Plantillas de encargo (BRIEF) y revisión (REVIEW) |
| `global/forja-discovery.md` | Archivo global de instrucciones de cada agente | El agente, una vez por equipo ([ADOPTION.md](../docs/ADOPTION.md#descubrimiento-instalación-una-vez-por-equipo)) |

Lo que FORJA añade a un archivo existente va entre `<!-- forja:start <id> -->` y
`<!-- forja:end <id> -->`. Los bloques `agents`, `claude` y `version` no llevan datos del
proyecto ni marcadores `{{…}}`: se sustituyen completos en cada actualización y los datos del
proyecto se leen en `docs/FORJA.md`. `mision-activa` es estado vivo y `forja adopt` nunca lo
modifica.

Las plantillas `project/.codex/rules/forja-git.rules` y
`project/codex/forja-permissions.config.toml` son candidatas rechazadas por la revisión de
seguridad 5: se conservan como historia y no se instalan ([../docs/PILOTO-GIT.md](../docs/PILOTO-GIT.md)).
