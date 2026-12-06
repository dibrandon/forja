# Handoff · FORJA v0.1 · Claude Code → Codex · 06/12/2026

Para: Codex, que continuará FORJA sin acceso a la conversación original. Primer encargo
previsto: **auditar FORJA y comprobar que puedes usarlo de forma independiente**. Es la primera
validación de que la metodología es bilateral.

## 1. Estado

- Repositorio `D:\dev\forja`, rama `main`, remoto privado `github.com/dibrandon/forja`.
  Etiqueta `v0.1.0`. Historial con ramas y merges `--no-ff`:
  `git log --graph --oneline --decorate --all`.
- Lee primero [AGENTS.md](../AGENTS.md) y [docs/GIT-WORKFLOW.md](../docs/GIT-WORKFLOW.md).
- Herramienta: Quota Monitor (`bin/forja`, `bin/forja.cmd`), 46 pruebas unittest.
- OpenSpec: cambio activo `quota-monitor-0612`; todas las tareas con evidencia salvo la 3.3.
- Rama local `docs/release-v0.1` sin commits propios, creada por error y conservada (borrar ramas
  requiere autorización del responsable). No se ha publicado.

## 2. Cómo verificarlo

```powershell
Set-Location D:\dev\forja
python -X utf8 -m unittest discover -s tests -t .     # 46 OK esperado
bin\forja.cmd quota status
bin\forja.cmd quota check codex; $LASTEXITCODE        # 0, 1 o 2
bin\forja.cmd quota doctor                            # hoy: todo OK salvo claude_statusline_data
openspec validate --all --strict
```

## 3. Criterios de aceptación de v0.1

| # | Criterio | Estado |
| --- | --- | --- |
| 1 | Repositorio Git local independiente | Cumplido |
| 2 | FORJA usa su propio OpenSpec | Cumplido (`openspec/config.yaml`, cambio `quota-monitor-0612`) |
| 3 | Plantilla curada de OpenSpec | Cumplido; probada en un proyecto desechable |
| 4 | Quota Monitor consulta Claude y Codex | Codex: cumplido y probado en real. Claude: implementado e instalado, **sin ejecución real comprobada** |
| 5 | Consultas sin inferencia | Cumplido: lista blanca de métodos; 85 sesiones Codex antes y después |
| 6 | Desconocidos y antiguos identificados | Cumplido y probado |
| 7 | Pruebas automatizadas | 46 pruebas |
| 8 | Instrucciones comunes para ambos agentes | AGENTS.md + CLAUDE.md; **sin validar desde Codex** (tu auditoría) |
| 9 | Documentación de colaboración y handoffs | docs/COLLABORATION.md, este handoff |
| 10 | Instrucciones de incorporación | docs/ADOPTION.md y templates/ |
| 11 | Limitaciones documentadas | CHANGELOG.md, docs/QUOTA-MONITOR.md |
| 12 | Otros proyectos sin modificar | Cumplido (solo lectura) |

## 4. Encargo propuesto: auditoría de independencia

Objetivo: confirmar que Codex puede usar y continuar FORJA solo con el repositorio.

1. Antes de empezar, `bin\forja.cmd quota check codex`. Si devuelve 1 o 2, no sigas y deja
   constancia. Reserva de QA: 10 %.
2. Comprueba si, **desde tu sandbox**, `forja quota status` llega a Codex App Server o cae al
   respaldo JSONL (puede faltar red o permiso para lanzar procesos). Anota el resultado: es una
   asimetría a documentar.
3. Ejecuta las pruebas y `openspec validate --all --strict`.
4. Lee AGENTS.md, docs/COLLABORATION.md y docs/GIT-WORKFLOW.md como si no conocieras el proyecto:
   ambigüedades, instrucciones que no puedas cumplir, afirmaciones [V] sin evidencia.
5. Revisa el código de `forja/quota/` en una ronda acotada: cada hallazgo con gravedad y una prueba
   que lo reproduzca (plantilla `templates/project/coordination/REVIEW.md`).
6. Informe en `handoffs/AAAA-MM-DD-codex-auditoria-v0.1.md`, en una rama
   `docs/codex-audit-v0.1`. Si tu sandbox no puede hacer commit, deja los cambios sin commit y
   dilo: el responsable o Claude harán el commit con
   `Implemented by Codex, reviewed and committed by Claude.`
7. No integres en `main`, no hagas push y no modifiques otros proyectos.

Recomendación de cuota (auditoría del 06/12): lanzar este encargo con `gpt-6.2-sol` y esfuerzo
`medium` o `high`, nunca `ultra`. El valor global de `~/.codex/config.toml` es `gpt-6.2-sol` +
`high` desde el 06/12 a las 16:58 (antes, `gpt-6.2-astra` + `ultra`); compruébalo en la línea
`config.toml:` de `forja quota status`, porque las delegaciones desde Claude lo heredan.

## 5. Pendientes (con motivo)

| Pendiente | Motivo | Siguiente paso |
| --- | --- | --- |
| Tarea 3.3: statusline ejecutada por Claude Code | La extensión de VS Code (2.1.337) no la ejecutó en toda la misión (K-008) | El responsable abre la CLI interactiva de Claude Code, envía un mensaje y ejecuta `forja quota doctor`. Si funciona, marcar 3.3 y archivar el cambio con `openspec archive quota-monitor-0612` |
| Delegación Codex → Claude | Sin canal configurado ni probado | Diseñar y probar; no construir mensajería |
| Adopción en un proyecto real | No autorizada todavía | Elegir piloto cuando el responsable lo autorice |
| Trazabilidad de agentes y modelos por commit | Investigación (K-009) | Evaluar trailers, coautoría y metadatos; sin hooks |
| Identidad `user.name` | Se usa `dibrandon`, la identidad existente; el correo es el real del perfil GitHub | Si el responsable prefiere su nombre completo, cambiarlo para commits futuros (D-007) |
| Rama vacía `docs/release-v0.1` | Creada por error; borrar ramas requiere autorización | Decisión del responsable |

## 6. Cambios fuera del repositorio

- `C:\Users\kuro\.claude\settings.json`: añadida solo la clave `statusLine` (copia:
  `settings.json.forja-backup-20261206T165438`). Retirada: `bin\forja.cmd statusline uninstall`.
- `%LOCALAPPDATA%\forja\`: `codex-appserver.json` (última consulta a App Server) y, cuando Claude
  Code ejecute la statusline, `claude-statusline.json`.
- Configuración de Codex: sin cambios. Otros proyectos: sin cambios.
