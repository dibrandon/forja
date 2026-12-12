# Respuesta del coordinador a REVIEW-CODEX (12/12/2026)

| Hallazgo | Decisión | Dónde |
| --- | --- | --- |
| 1 · P0 datos de uso en Git | **Reclasificado P2 (contradicción normativa), sin reescribir historial.** La plantilla oficial `templates/project/docs/HANDOFF.md` exige «Cuota observada: resumen fechado de forja quota status» y handoffs ya publicados (`2026-12-08-fix-unico-v0.3.1.md`, `2026-12-11-unificacion-dwforge.md`) contienen porcentajes; la regla 4 de AGENTS.md prohíbe «datos de uso de las cuentas». Reescribir la rama exigiría squash o rebase, prohibidos por la regla 7. Se retiran las cifras del handoff y de la evidencia P0 en adelante, la plantilla deja de pedir porcentajes y la contradicción se registra en el backlog para decisión de Dirección. Los informes privados de cuota siguen fuera de Git | Coordinador (REL) |
| 2 · P0 registro global de OpenSpec | **Confirmado.** `projects.json` global recibió entradas de directorios temporales de la misión (A0, pruebas, VAL-E2E). Se corrige con aislamiento `XDG_*` en el adaptador. Al cerrar, el coordinador limpia solo las entradas añadidas por la misión, con copia previa | FIX-CHANGE, FIX-ADOPT, REL |
| 3 · P0 cola ajena | Confirmado; validación de identidad de misión y proyecto | FIX-CHANGE |
| 4 · P0 raíz de OpenSpec | Confirmado; aislamiento global, raíz canónica y passthrough de solo lectura | FIX-CHANGE |
| 5 · P1 archive con cola abierta | Confirmado; cola drenada y solo `spec-driven` | FIX-CHANGE |
| 6 · P1 destinos ignorados | Confirmado; conflicto bloqueante | FIX-ADOPT |
| 7 · P1 `mision-activa` | Confirmado; búsquedas fuera de bloques y verificación byte a byte | FIX-ADOPT |
| 8 · P1 `plan --output` | Confirmado | FIX-CHANGE |
| 9 · P2 concurrencia | Parcial: revalidación de bytes en `adopt` y rechazo de enlaces simbólicos en `sync`. Un bloqueo entre procesos para escrituras de FORJA pasa al backlog | FIX-CHANGE, FIX-ADOPT |
| 10 · P2 parser | Confirmado | FIX-CHANGE |
| 11 · P2 deriva desconocida | Confirmado | FIX-CHANGE |
| 12 · P2 trabajo manual iniciado | Confirmado; el coordinador lo corrige en `forja/mission/eta.py` (reservado) | Coordinador |
| 13 · P3 guía | `plan` deja de enlazar casillas marcadas (FIX-CHANGE); la guía documenta `skip_specs` para cambios sin delta y el uso del enlace a la tarea sustituta tras `cancel` | FIX-CHANGE, coordinador |
| 14 · P1 evidencia final | Esperado en este corte: VAL-E2E, notas de versión, informe final, archivo y publicación son pasos posteriores de REL | Coordinador |
| 15 · P3 segunda `--apply` | Confirmado; `--apply` sin acciones devuelve 0 aunque el árbol tenga cambios | FIX-ADOPT |
