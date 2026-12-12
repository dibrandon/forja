# CLAUDE.md

<!-- Plantilla FORJA. Solo lo exclusivo de Claude Code; lo común está en AGENTS.md. Si el proyecto
     ya tiene CLAUDE.md, forja adopt añade solo el bloque claude, que incluye la importación
     @AGENTS.md. El bloque no lleva datos del proyecto: van en docs/FORJA.md. -->

<!-- forja:start claude · bloque de FORJA: forja adopt lo sustituye completo; los datos del proyecto van en docs/FORJA.md -->
@AGENTS.md

Particularidades de Claude Code (FORJA):

- Skill `forja` en `.claude/skills/forja/`: ciclo, niveles y comandos `forja change` y
  `forja mission`. No hay skills de OpenSpec ni se invoca `openspec` directamente.
- Codex es el otro desarrollador, par y con la misma responsabilidad. Delegación: cola de FORJA,
  plugin `codex` (`codex-companion task --model … --effort …`) o `codex exec` fijando modelo y
  esfuerzo; si no, hereda los globales de `~/.codex/config.toml`. Antes:
  `forja quota check codex`. Sus capacidades Git y la contingencia: FORJA
  `docs/GIT-WORKFLOW.md` §8.
- La normativa común está en AGENTS.md (importado arriba). Este bloque solo recoge lo propio de
  Claude Code.
- Tu cuota la lee FORJA sin inferencia con `/usage` (`forja quota check claude`); la statusline
  (`forja statusline install`, una vez por equipo) es opcional y complementaria.
- Herramientas, skills propias, conectores y particularidades de Windows del proyecto: en
  docs/FORJA.md.
<!-- forja:end claude -->
