# Changelog

## v0.1.0 · 06/12/2026

Primera versión. Misión inicial ejecutada por Claude Code (Opus 5.5).

Incluye:

- Repositorio Git local con identidad del responsable, `merge.ff=false` y flujo Git canónico.
- OpenSpec 2.2.0 con configuración curada y el cambio `quota-monitor-0612` (activo: falta la
  tarea 3.3).
- Quota Monitor: `forja quota status [--json] [--offline]`, `check claude|codex [--qa]`,
  `doctor`, `forja statusline [install|uninstall|status]`. Codex por App Server
  (`account/rateLimits/read`) con respaldo JSONL; Claude por la statusline nativa.
- Metodología Claude–Codex con prácticas verificadas y propuestas diferenciadas.
- Plantillas de proyecto (AGENTS.md, CLAUDE.md, OpenSpec, brief, revisión, handoff) y guía de
  adopción.
- Conocimiento transversal (K-001…K-011) y decisiones (D-001…D-008).
- 46 pruebas automatizadas (unittest).

Limitaciones abiertas:

- La extensión de VS Code de Claude Code no ejecutó la statusline durante la misión; falta
  comprobarla en la CLI interactiva. Hasta entonces la cuota de Claude es `unknown`.
- Codex no lanza a Claude: descartado por el responsable (D-009).
- Ningún proyecto ha adoptado aún FORJA; la guía de adopción solo se probó en un proyecto
  desechable.
- Trazabilidad de agentes y modelos por commit: pendiente de investigación (K-009).
- Modelo global de Codex: era `gpt-6.2-astra` + `ultra` (causa de consumo según la auditoría del
  06/12) y pasó a `gpt-6.2-sol` + `high` el 06/12 a las 16:58, fuera de FORJA. Las delegaciones
  desde Claude heredan el valor vigente; `forja quota status` lo muestra.
