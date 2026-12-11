# D · Investigación: Claude Code como ejecutor automático (solo lectura)
Lee primero `openspec/changes/estabilizacion-v050/coordination/REGLAS-CODEX.md` y la sección de la orden (`coordination/ORDEN-DIRECCION.md`) citada. Trabaja de forma autónoma; sin preguntas. Orden §7 completa. Escribe solo en `openspec/changes/estabilizacion-v050/research/D/`.

Usa documentación oficial de Anthropic/Claude Code (web) y lo observable localmente sin lanzar
sesiones de Claude (`claude --help`, `claude -p --help` están permitidos: no consumen
cuota; **no** ejecutes `claude -p` con un prompt). Cubre todos los puntos de §7, incluidos
suscripción vs API (sin costes adicionales), lectura de cuota (Quota Monitor ya lee `/usage`),
salida estructurada (`--output-format json`), permisos/allowedTools, timeouts, cancelación,
continuidad (`--resume`), anti-bucles de delegación, supervisión desde móvil, y encaje con
D-009/D-013 y con el ejecutor `manual`/`codex` de `forja/mission`. Entrega
`research/D/PROPUESTA.md` (alternativas, riesgos, recomendación, qué autorizaría Dirección) y
`research/D/RESULT.md` con registro de fuentes (URL + fecha).
