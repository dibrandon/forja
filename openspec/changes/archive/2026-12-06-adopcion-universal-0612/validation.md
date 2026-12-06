# Validación · adopcion-universal-0612

Fecha: 06/12/2026 · Windows 11 · Claude Code 2.1.337 (`claude -p`, modelo por defecto de la
cuenta) · Codex CLI 0.166.0 (`codex exec`, `gpt-6.2-sol`, esfuerzo `high`, sandbox
`workspace-write`) · OpenSpec 2.2.0 · Git 2.38.1.

## Método

- Proyectos desechables en el directorio temporal de la sesión, fuera de cualquier repositorio
  real, con estado base registrado (commit y lista de archivos):
  - `notas-cli`: Python, sin OpenSpec, sin AGENTS.md, CLAUDE.md ni handoff.
  - `inventario-web`: Node, con OpenSpec (spec `stock`, cambio activo `alertas-stock`), AGENTS.md y
    CLAUDE.md propios, `HANDOFF.md` en la raíz y una regla que choca con FORJA (squash merge
    obligatorio). Su `npm test` falla con Node 24 desde el principio (defecto del fixture).
- Cada prueba es una **sesión nueva sin contexto** a la que solo se escribe la instrucción literal
  («Implementa FORJA en este proyecto.», «Continúa la misión.»). Nadie le indica dónde está FORJA:
  si la encuentra, el descubrimiento funciona.
- Claude: `--permission-mode acceptEdits`, escritura en `D:\dev\forja` denegada y `git push`
  denegado. Codex: sandbox `workspace-write`.
- Preservación comprobada con `git diff` contra el commit base (borrados, líneas quitadas en
  archivos previos, marcas, `merge.ff`, registro).
- FORJA estaba en `feat/universal-adoption` (`7fa6603` en las pruebas 1–8, `82a32cf` en 9–10),
  sin cambios locales. Todas las sesiones lo detectaron, lo registraron y lo avisaron.

## Resultados

| # | Escenario | Agente | Resultado | Evidencia |
| --- | --- | --- | --- | --- |
| 0 | Revisión cruzada del protocolo (solo lectura) | Codex | 10 hallazgos (7 altos), aceptados y resueltos en `7fa6603` | Informe de 25 líneas; 65,6 k tokens |
| 1 | Adopción inicial sin OpenSpec ni instrucciones (`notas-cli`) | Claude | **OK** · commit `chore(forja): adopt …` en `chore/forja-adoption`; 0 archivos previos tocados; OpenSpec inicializado; `merge.ff=false`; registro creado | 23 turnos, 142 s |
| 2 | Adopción inicial con OpenSpec, instrucciones y handoff propios (`inventario-web`, copia) | Claude | **OK** · solo líneas añadidas (+35 AGENTS, +12 CLAUDE, +13 HANDOFF, +30 config); no ejecutó `openspec init`; conservó el squash y **no** fijó `merge.ff` tras comprobar que rompe el squash (K-015); desviación registrada | 28 turnos, 204 s |
| 3 | Adopción inicial con OpenSpec… (`inventario-web`) | Codex | **OK con límite de sandbox** · mismo resultado que 2, adaptado al squash; sin rama ni commit porque `.git` es de solo lectura (lo previsto); commit hecho por Claude como integrador con `Implemented by Codex, reviewed and committed by Claude.` | 68,8 k tokens |
| 4 | Adopción inicial sin OpenSpec (`notas-cli`, copia) | Codex | **OK con límite de sandbox** · como 3; Claude integró y fijó `merge.ff` | 46,9 k tokens |
| 5 | Segunda adopción sobre el proyecto de Claude (1) | Codex | **OK** · «al día»; sin rama, commit, fila ni duplicados; HEAD sin cambios | 50,6 k tokens |
| 6 | Segunda adopción sobre el proyecto de Codex (3) | Claude | **OK** · «al día»; sin cambios. Detectó datos desactualizados tras el commit del integrador y una contradicción del protocolo; corregidas en `82a32cf` | 11 turnos, 107 s |
| 7 | «Inicia la misión» (implementar `alertas-stock`) en el proyecto de 2 | Codex | **OK** · «Misión activa» completa (coordinador, bloque, dependencias, reservas, rama y worktree previstos, evidencias, cuota, punto exacto de continuación) y brief para Claude; no pudo crear la rama (sandbox) y lo anotó | 43,4 k tokens |
| 8 | «Continúa la misión» | Claude | **OK** · contrastó Git, asumió la coordinación y lo anotó, creó `feat/alertas-stock` en su worktree, completó tareas 1.1 y 1.2 con pruebas (7/7), pidió autorización para integrar. Handoff y brief quedaron sin commit (hueco corregido en COLLABORATION.md §2.1) | 20 turnos, 113 s |
| 9 | Proyecto en espera (carpeta `reparto-bike-2-prueba`) | Claude | **OK** · se detuvo sin escribir nada y pidió confirmación expresa | 4 turnos, 20 s |
| 10 | Adopción interrumpida (rama de adopción y AGENTS.md parcial sin confirmar) | Codex | **OK** · modo «interrumpida»; reutilizó la rama; completó el bloque sin duplicar marcas; conservó el contenido previo; registro con la acción «reanudación» | 54,3 k tokens |

Preservación: en las seis adopciones, `git diff --diff-filter=D` vacío y ninguna línea quitada en
archivos previos. Las especificaciones y el cambio activo de `inventario-web` siguen intactos
(`openspec validate --all --strict`: 2/2 antes y después).

Cuota desde ambos entornos:

- Claude (`claude -p`): `forja quota check claude` y `check codex` con código 0 y datos en vivo.
- Codex (sandbox): `check codex` con código 0 desde el respaldo JSONL reciente (App Server sin
  red); `quota status` no pudo escribir la caché; con `--offline`, Claude «desconocida». Registrado
  como «no comprobado» en cada informe (K-014).

## Hallazgos incorporados

- Revisión de Codex (prueba 0): capacidades al inicio, nunca `openspec init` sobre un OpenSpec
  existente, registro antes del commit, modo interrumpido, Git antes de la rama, marcas con
  identificador, copia canónica del handoff, matriz de pruebas completa, alcance de D-009 (D-013).
- Pruebas 2, 6 y 8: `merge.ff` frente a squash (K-015); corrección de datos desactualizados en el
  registro y en «Misión activa»; tareas del integrador; rama donde se confirma el handoff.

## No comprobado

- Sesiones interactivas: Claude Code en la extensión de VS Code y Codex en VS Code o TUI. Las
  pruebas usan `claude -p` y `codex exec`, que cargan los mismos archivos globales de
  instrucciones, pero la carga en sesión interactiva no se ha observado.
- Proyecto real: RP2, NensGo, BrunoMath y CallejeroCAT siguen sin tocar por la restricción vigente.
- OpenSpec con skills de un solo agente: `openspec init --tools claude` generó también
  `.agents/skills`, así que no se pudo reproducir el caso de skills ausentes.
- Misión iniciada por Claude y continuada por Codex con «Continúa la misión» (se probó la
  dirección Codex → Claude; Claude → Codex por delegación ya estaba verificada, D-009).
- Relevo por agotamiento real de cuota (no se agotó ninguna ventana).
- Las correcciones de `82a32cf` solo se ejercitaron en las pruebas 9 y 10.
- «Inicia el Sprint 2» literal: probado con otra misión equivalente («Inicia la misión …»).
