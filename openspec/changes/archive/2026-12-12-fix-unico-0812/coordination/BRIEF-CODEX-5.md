# Brief Codex 5 · Revisión de seguridad del mecanismo A3 y de las plantillas (solo lectura)

- **Base:** `feat/fix-unico-v0.3.1` en `D:\dev\forja`, `HEAD` actual. **Papel:** revisor
  independiente del mecanismo que Claude ha diseñado e instalado en el piloto (§5.2 de la orden:
  quien implementa una configuración de seguridad no es su único validador).
- **Modo:** solo lectura. Puedes usar `codex execpolicy check` y leer el piloto
  `D:\dev\forja-pilotos\`, sin escribir.

## Revisa

1. **Mecanismo A3**, en `docs/PILOTO-GIT.md` (resultados y «Selección»):
   - ¿la evidencia sostiene la selección?
   - ¿qué escrituras o ejecuciones fuera de lo previsto permite el perfil? Ejemplos: refs y
     `packed-refs`, `info/attributes`, `objects/info/alternates`, gitdirs de otros worktrees,
     `config.worktree`, hooks en un `core.hooksPath` que apunte al árbol de trabajo.
   - ¿son suficientes las protecciones (`read` en hooks y `config`) y las reglas solo de
     restricción?
   - ¿el riesgo residual está bien descrito?
2. **Plantillas:**
   - `templates/project/codex/forja-permissions.config.toml`;
   - `templates/project/.codex/rules/forja-git.rules`;
   - `templates/project/docs/HANDOFF.md`, `templates/project/coordination/BRIEF.md` y `REVIEW.md`;
   - `templates/project/AGENTS.md`, `templates/project/CLAUDE.md` y
     `templates/project/docs/FORJA.md`.

   Busca contradicciones con COLLABORATION y GIT-WORKFLOW, normas no aprobadas y huecos de
   seguridad. Cubre también la tarea 4.4: sin hallazgos altos abiertos.
3. **ADOPTION.md** (registro de proyectos, paso 7b, actualización idempotente) y **GIT-WORKFLOW §8**.

## Entregable

Respuesta final de 80 líneas como máximo, con:

- veredicto del mecanismo: aprobado, aprobado con cambios o rechazado;
- hallazgos con gravedad, evidencia y propuesta;
- lo que no pudiste comprobar.
