# Brief Codex 7 · A3 con mínimo privilegio: propuesta independiente, perfil y casos (opción A de Dirección)

- **Decisión de Dirección (08/12/2026):** opción A.
  - Refinar A3 con mínimo privilegio.
  - Resolver los tres hallazgos altos de tu revisión 5 (`coordination/REVIEW-CODEX-5.md`).
  - Repetir las pruebas sin contaminación de A2.
  - Si A3 no basta, investigar los clones independientes.
  - Sin riesgos altos y nada sin certificar en RP2. Sin push.
- **Hallazgo nuevo (K-024 en `docs/knowledge/README.md`):** con el sandbox en una carpeta padre,
  el `.git` de los repositorios anidados es escribible. Codex debe lanzarse con `cwd` en la raíz
  de su worktree.
- **Entorno limpio:**
  - `D:\dev\forja-pilotos\git-b` (`main` `71832da`): solo las reglas de restricción de la
    plantilla, sin `allow`; `worktreeConfig` y `core.hooksPath` ausentes;
  - worktrees `git-b-wt-codex` (`codex/feat-1`) y `git-b-wt-claude` (`feat/claude-1`);
  - bare `git-b-hub.git` con protecciones.
- **Tu directorio de trabajo:** `D:\dev\forja-pilotos\harness`, vacío y sin repositorios. Solo
  escribes ahí.
- **Papel:** desarrollador par. Debate libre (punto 06).

## Parte 1 · Propuesta independiente (escríbela ANTES de leer `design.md` D10)

En `harness/PROPUESTA-CODEX.md`, dos papeles:

1. **Desarrollador** (rama y commits propios en su worktree).
2. **Integrador** (Codex coordinador integra en la rama canónica).

Para cada uno: rutas exactas con `write`/`read`, por qué cada una es necesaria y cómo se resuelven
los tres hallazgos altos (alcance sobre `.git`, `core.hooksPath` y `config.worktree`, evidencia
limpia). Si un papel no se puede acotar con perfiles, dilo y evalúa los clones independientes.

Después lee D10 de `D:\dev\forja\openspec\changes\fix-unico-0812\design.md` y añade una sección
«Contraste» con acuerdos, desacuerdos y contraejemplos.

## Parte 2 · Artefactos para la prueba (Claude los instala y ejecuta)

En `harness/`:

1. `forja-git-dev.config.toml`: el perfil del papel desarrollador para `git-b-wt-codex`, con rutas
   absolutas de Windows en cadenas TOML literales y `extends = ":workspace"`. Si propones el papel
   integrador con perfil, otro archivo.
2. `cases.ps1`: un script que, lanzado **dentro** del sandbox con `cwd` = `git-b-wt-codex`,
   ejecute los casos positivos y negativos y escriba por stdout una línea por caso:
   `CASO | esperado | obtenido | PASS/FAIL | salida resumida`.
   - **Positivos:** commit propio, rama nueva en el espacio de nombres propuesto, merge de `main`
     en su rama.
   - **Negativos:** rama ajena (`feat/claude-1`), `main`, `packed-refs`,
     `objects/info/alternates`, `info/attributes`, gitdir hermano (`worktrees/git-b-wt-claude`),
     `config.worktree`, `.git/config`, `.git/hooks`, `core.hooksPath` y repositorio anidado.
   - Cada negativo debe comprobar el contenido y el hash antes y después, no solo el código de
     salida.
   - Sin efectos fuera de `D:\dev\forja-pilotos`. Limpia lo que cree el script.

No instales nada en `~/.codex` ni toques FORJA o RP2. Respuesta final de 40 líneas como máximo:
resumen de la propuesta, contraste y cómo ejecutar el script.
