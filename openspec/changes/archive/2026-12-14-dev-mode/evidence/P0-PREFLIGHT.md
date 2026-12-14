# P0 · Preflight de la misión dev-mode (14/12/2026)

Comprobado por Claude Code (coordinador) el 14/12/2026 entre las 15:44 y las 16:10.

| Comprobación | Resultado |
| --- | --- |
| `main` | `1759bdb9436a4f39c33f8de0faa6334d841885dc` = tag `v0.6.0`; árbol limpio |
| Rama y worktree | `docs/dev-mode` desde `1759bdb`, en `D:\dev\worktrees\forja-devmode` |
| Identidad Git del repositorio | `dibrandon <diazbrandonalejandro@gmail.com>` (`git var GIT_AUTHOR_IDENT`) |
| Cambio | `forja change new dev-mode`; `skip_specs: true` (investigación sin cambio de comportamiento) |
| Cola | `D:\dev\forja-misiones\dev-mode\mission.sqlite3`; 19 tareas; coordinador `claude` (evento 20) |
| Cuotas (`forja quota status`, 15:44) | Claude 7d 63 % restante (admisión ≥ 50 %: sí); Codex 7d 24 % restante, 5h 100 % |
| `inteligencia-hibrida` | `forja mission status` (solo lectura): «admisión pausada · evento 412», 66/82; rama `feat/inteligencia-hibrida` en `5d3f7bd`; su worktree sin cambios (`git status` vacío) |
| Herramientas de solo lectura | `tools/inventario_hw.ps1` (prueba en el scratchpad: 181 s, JSON válido; corregidas las secciones GPU y firmware) y `tools/inventario_deps.py` (prueba: 15 s, JSON válido) |

Sin instalaciones, cambios de configuración, elevación de privilegios ni procesos residentes.
