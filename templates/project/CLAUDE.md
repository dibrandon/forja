# CLAUDE.md

<!-- Plantilla FORJA. Solo lo exclusivo de Claude Code; lo común está en AGENTS.md. Si el proyecto ya
     tiene CLAUDE.md, se añade solo el bloque claude, que incluye la importación @AGENTS.md. -->

<!-- forja:start claude -->
@AGENTS.md

Particularidades de Claude Code (FORJA):

- Skills de OpenSpec en `.claude/skills/`.
- Codex es el otro desarrollador, par y con la misma responsabilidad. Delegación: plugin `codex`
  (`codex-companion task --model … --effort …`) o `codex exec` fijando modelo y esfuerzo; si no,
  hereda los globales de `~/.codex/config.toml`. Antes: `forja quota check codex`. Sus
  capacidades Git y la contingencia: FORJA `docs/GIT-WORKFLOW.md` §8.
- La normativa común está en AGENTS.md (importado arriba). Este archivo solo recoge lo propio de
  Claude Code.
- Tu cuota la lee FORJA sin inferencia con `/usage` (`forja quota check claude`); la statusline
  (`forja statusline install`, una vez por equipo) es opcional y complementaria.
- {{Herramientas o skills propias del proyecto, conectores, particularidades de Windows.}}
<!-- forja:end claude -->
