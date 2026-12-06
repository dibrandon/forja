# Handoff · Protocolo universal de adopción · Claude Code · 06/12/2026

Para: el responsable y cualquier agente que continúe FORJA. Complementa los handoffs de v0.1 y
v0.2, que siguen vigentes en lo demás.

## Estado

- Rama `feat/universal-adoption` (desde `main` `231ca99`), **sin integrar y sin push**: falta la
  autorización del responsable (tarea 4.3 de `adopcion-universal-0612`).
- Resultado: **GO CON LIMITACIONES**. «Implementa FORJA en este proyecto» funcionó en sesiones
  nuevas de Claude Code (`claude -p`) y de Codex (`codex exec`) sin ningún otro prompt, en
  proyectos con y sin OpenSpec, con instrucciones propias, en segunda ejecución, en adopción
  interrumpida y en un proyecto en espera. «Inicia la misión» (Codex) y «Continúa la misión»
  (Claude) también. Detalle: `openspec/changes/adopcion-universal-0612/validation.md`.
- Mientras la rama no esté en `main`, el bloque global apunta a `D:\dev\forja`, que debe seguir
  con esta rama extraída para que los agentes lean el protocolo nuevo; las adopciones avisan de
  que FORJA no está en `main`.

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

- Autorizar la integración en `main` (`--no-ff`) y, si se quiere, publicar como v0.3.0
  (`forja/__init__.py` sigue en 0.2.0; CHANGELOG con sección «Sin publicar»). Al integrar, archivar
  `adopcion-universal-0612`.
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
