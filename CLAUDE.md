# CLAUDE.md

@AGENTS.md

Las instrucciones comunes están en AGENTS.md (importado arriba). Flujo Git:
[docs/GIT-WORKFLOW.md](docs/GIT-WORKFLOW.md). Estado: el handoff más reciente en `handoffs/`.

Particularidades de Claude Code:

- Skills de OpenSpec en `.claude/skills/` (`openspec-propose`, `openspec-apply-change`, …).
- Codex es un par con la misma responsabilidad. Delegación disponible: plugin `codex`
  (`codex:rescue`) o `codex exec` fijando modelo y esfuerzo. Antes de delegar:
  `bin/forja quota check codex`. Lánzalo en su propio worktree y rama, con archivos reservados; su
  sandbox no puede hacer commit en un worktree, así que revisa y haz tú el commit con
  `Implemented by Codex, reviewed and committed by Claude.`
- Tu cuota llega por la statusline (`forja statusline`); si `forja quota check claude` devuelve 2,
  el dato es desconocido o antiguo, no disponible.
- En Windows, ejecuta Python con `-X utf8`.
