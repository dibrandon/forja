# CLAUDE.md

@AGENTS.md

Las instrucciones comunes están en AGENTS.md (importado arriba). Flujo Git:
[docs/GIT-WORKFLOW.md](docs/GIT-WORKFLOW.md). Estado: el handoff más reciente en `handoffs/`.

Particularidades de Claude Code:

- Skill única `forja` en `.claude/skills/forja/` (ciclo de ingeniería, `forja change`,
  `forja mission`, `forja adopt`). OpenSpec es interno: no invoques `openspec` ni sus skills.
- Codex es un par con la misma responsabilidad. Delegación disponible: cola de FORJA
  (`executor: codex`), plugin `codex` (`codex:rescue`) o `codex exec` fijando modelo y esfuerzo
  (con stdin cerrado: `< /dev/null`). Codex lanza a Claude con `executor: claude` (D-023). Antes de delegar:
  `bin/forja quota check codex`. Lánzalo en su propio worktree y rama, con archivos reservados y
  modelo y esfuerzo explícitos. Sus capacidades Git por superficie y la contingencia (Codex
  entrega los cambios y el integrador materializa el commit con el párrafo de trazabilidad) están
  en [docs/GIT-WORKFLOW.md](docs/GIT-WORKFLOW.md) §1 y §8.
- Tu cuota se lee sin inferencia con `/usage` (`forja quota status`, `forja quota check claude`);
  la statusline es complementaria. Si `check` devuelve 2, el dato es desconocido o antiguo, no
  disponible.
- En Windows, ejecuta Python con `-X utf8`.
