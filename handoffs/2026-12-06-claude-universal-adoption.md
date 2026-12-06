# Handoff · Protocolo universal de adopción · Claude Code · 06/12/2026

Publicado como **FORJA v0.3.0** (etiqueta `v0.3.0`, CHANGELOG.md).

Para: el responsable y cualquier agente que continúe FORJA. Complementa los handoffs de v0.1 y
v0.2, que siguen vigentes en lo demás.

## Estado

- Rama `feat/universal-adoption`, integrada en `main` con `--no-ff` y publicada como v0.3.0 por
  autorización del responsable (06/12/2026). Cambio `adopcion-universal-0612` archivado;
  especificación vigente `openspec/specs/forja-adoption/spec.md`.
- Resultado: **GO CON LIMITACIONES**. «Implementa FORJA en este proyecto» funcionó en sesiones
  nuevas de Claude Code (`claude -p`) y de Codex (`codex exec`) sin ningún otro prompt, en
  proyectos con y sin OpenSpec, con instrucciones propias, en segunda ejecución, en adopción
  interrumpida y en un proyecto en espera. «Inicia la misión» (Codex) y «Continúa la misión»
  (Claude) también. Detalle:
  `openspec/changes/archive/2026-12-06-adopcion-universal-0612/validation.md`.
- El bloque global apunta a `D:\dev\forja`: mantener ese checkout en `main` para que las
  adopciones registren una versión publicada.

## Verificación

```powershell
python -X utf8 -m unittest discover -s tests -t .   # 63 OK
openspec.cmd validate --all --strict                # 2 passed
Get-Content $HOME\.claude\CLAUDE.md, $HOME\.codex\AGENTS.md   # bloque forja:start discovery
```

## Decisiones

- D-011 descubrimiento por archivo global de cada agente; D-012 registro `docs/FORJA.md` y «Misión
  activa»; D-013 alcance de D-009 (Codex no lanza a Claude, pero puede iniciar y coordinar).

## Pendiente

- Primera adopción real: retirar el proyecto de «Proyectos en espera» en `docs/ADOPTION.md`.
- Sin probar: sesiones interactivas (VS Code, TUI), misión Claude → Codex por archivos, relevo por
  agotamiento de cuota, OpenSpec con skills de un solo agente.
- Limitación conocida: en el sandbox de Codex no hay commit, ni cuota de Claude, ni App Server
  (K-014). El integrador confirma los cambios de Codex.
- K-016 (CRLF y `.gitattributes`) en PROPUESTA.

## Cambios fuera del repositorio

- `~/.claude/CLAUDE.md`: creado con el bloque `discovery` (no existía). Reversión: borrar el
  archivo.
- `~/.codex/AGENTS.md`: bloque `discovery` añadido (estaba vacío; copia
  `AGENTS.md.forja-backup-20261206T210951`). Reversión: restaurar la copia.
- Proyectos de prueba en el directorio temporal de la sesión
  (`%LOCALAPPDATA%\Temp\claude\s\511403768282\scratchpad\forja-uat`), desechables.
