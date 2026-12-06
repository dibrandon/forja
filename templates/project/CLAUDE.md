# CLAUDE.md

@AGENTS.md

<!-- Plantilla FORJA v0.1. Solo lo exclusivo de Claude Code; lo común está en AGENTS.md. -->

Particularidades de Claude Code:

- Skills de OpenSpec en `.claude/skills/`.
- Codex es el otro desarrollador, con la misma responsabilidad. Delegación: plugin `codex`
  (`codex:rescue`) o `codex exec` fijando modelo y esfuerzo; si no, hereda los globales de
  `~/.codex/config.toml`. Antes: `forja quota check codex`.
- Tu cuota llega por la statusline de FORJA (`forja statusline install`, una vez por equipo).
- {{Herramientas o skills propias del proyecto, conectores, particularidades de Windows.}}
