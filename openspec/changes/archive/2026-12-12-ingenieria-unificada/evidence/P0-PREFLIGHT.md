# P0 · Preflight (12/12/2026 14:56–15:05, Claude Code, trabajo directo del coordinador)

| Comprobación | Resultado | Cómo |
| --- | --- | --- |
| Cierre de v0.5.1 | Terminado | Handoff `2026-12-12-cierre-fundacional.md`: «Misión activa: Ninguna»; reservas liberadas |
| Publicación | `v0.5.1` → `b6f69ca`, igual que `origin/main`; release «FORJA v0.5.1» marcada Latest (13:48 UTC) | `git ls-remote --tags origin`, `git rev-parse`, `gh release list` |
| Git | `main` limpio y sincronizado con `origin/main` | `git status --short --branch` |
| Reservas y operaciones incompatibles | Ninguna activa. Quedan tres worktrees históricos (`forja-cierre-retirada`, `forja-estabilizacion`, `forja-unificacion`) de misiones cerradas; no se tocan | `git worktree list` |
| Cuota Claude | 49 % usado 5h (reinicio 15:40), 8 % 7d; `check claude` = 0 | `bin/forja quota status` / `check` |
| Cuota Codex | 91 % usado 5h, solo reserva QA (reinicio 15:45), 14 % 7d; `check codex` = 1 | ídem |
| Punto de recuperación | Tag anotado `pre-ingenieria-20261212` → `b6f69ca` | `git tag -a` |
| Rama de desarrollo | `feat/ingenieria-unificada` en el worktree `D:\dev\worktrees\forja-v060` | `git worktree add -b` |
| Motor de ejecución | FORJA v0.5.1 estable desde `D:\dev\forja` (`main`); la candidata se desarrolla aislada | — |
| OpenSpec | 2.2.0, licencia MIT, Node 24.11.1; `init --tools none` disponible | `openspec --version`, `package.json`, `init --help` |
| Codex | `codex-cli 0.166.0`, versión que admite el perfil del motor | `codex.exe --version` |
| Claude | 2.1.346 (binario de la extensión de VS Code, `executable: auto`) | `claude --version` |
| Hoja de ruta | `docs/ROADMAP.md` creada y enlazada desde AGENTS.md | — |
