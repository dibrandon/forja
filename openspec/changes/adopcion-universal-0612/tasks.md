# Tasks

Coordinador: Claude Code. Codex: revisión del protocolo y pruebas iniciadas por Codex, sin editar
archivos de FORJA.

## 1. Protocolo y plantillas (Claude)

- [ ] 1.1 Reescribir `docs/ADOPTION.md` como protocolo canónico (diez pasos, modo actualización,
      tres instrucciones, proyectos en espera) — verificación: revisión de Codex (2.1)
- [ ] 1.2 `templates/project/docs/FORJA.md` (registro) y sección «Misión activa» en
      `templates/project/docs/HANDOFF.md` — verificación: usadas en las pruebas 3.x
- [ ] 1.3 Bloque FORJA delimitado en `templates/project/AGENTS.md` y `CLAUDE.md` —
      verificación: prueba de segunda adopción (3.3)
- [ ] 1.4 Continuidad y transferencia de coordinación en `docs/COLLABORATION.md`
- [ ] 1.5 `templates/global/forja-discovery.md` y su instalación con copia previa en
      `~/.claude/CLAUDE.md` y `~/.codex/AGENTS.md` — verificación: copias y diff

## 2. Revisión cruzada (Codex)

- [ ] 2.1 Revisión en solo lectura del protocolo y las plantillas, con hallazgos por gravedad
- [ ] 2.2 Resolver los hallazgos aceptados (Claude)

## 3. Pruebas en proyectos desechables

- [ ] 3.1 Proyecto sin OpenSpec ni instrucciones, adopción iniciada por Claude (`claude -p`)
- [ ] 3.2 Proyecto con OpenSpec e instrucciones propias, adopción iniciada por Codex (`codex exec`)
- [ ] 3.3 Segunda adopción de 3.1 por Codex y de 3.2 por Claude (idempotencia)
- [ ] 3.4 Misión iniciada por Codex y continuada por Claude
- [ ] 3.5 Preservación: `git diff` de los archivos previos en cada proyecto
- [ ] 3.6 Cuota consultada desde ambos entornos
- [ ] 3.7 Registrar resultados reales y lo no comprobado en `validation.md`

## 4. Cierre

- [ ] 4.1 Decisiones D-011 y D-012, conocimiento nuevo, CHANGELOG sin publicar y handoff
- [ ] 4.2 `openspec validate --all --strict` y pruebas unitarias en verde
- [ ] 4.3 Integración en `main` solo con autorización del responsable
