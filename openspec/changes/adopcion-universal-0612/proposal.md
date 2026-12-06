# Proposal

## Why

Encargo «FORJA — Universalización del protocolo de adopción» (06/12/2026, responsable: Alejandro).
La instrucción «Implementa FORJA en este proyecto» debe funcionar igual en Claude Code y en Codex,
desde cualquier proyecto, aunque todavía no mencione FORJA, y sin que el responsable vuelva a
escribir un prompt de adopción.

Hoy no es posible:

- `docs/ADOPTION.md` es una guía de ocho pasos sin probar: no dice cómo localizar FORJA ni su
  versión, cómo resolver incompatibilidades, qué hacer en una segunda adopción ni dónde queda
  registrada.
- Ningún agente sabe que FORJA existe al abrir otro proyecto: `~/.claude/CLAUDE.md` no existe y
  `~/.codex/AGENTS.md` está vacío (comprobado el 06/12/2026).
- El handoff de proyecto es cronológico, pero no conserva el estado vivo de una misión
  (coordinador, bloques, reservas, punto de continuación) que el otro agente necesita para
  «Continúa la misión».

## What Changes

- `docs/ADOPTION.md` pasa a ser el **protocolo canónico de adopción**: diez pasos, idempotente,
  con modo de actualización cuando el proyecto ya tiene `docs/FORJA.md`, y la definición de las
  tres instrucciones («Implementa FORJA en este proyecto», «Inicia …», «Continúa la misión»).
- **Descubrimiento**: un bloque breve y delimitado en el archivo global de instrucciones nativo
  de cada agente (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`) que solo apunta a FORJA. Fuente del
  bloque: `templates/global/forja-discovery.md`. Instalación manual con copia previa y reversión
  documentada.
- **Registro de adopción** en cada proyecto: `docs/FORJA.md` (versión de FORJA, fecha, agente,
  particularidades, desviaciones e historial). Su presencia activa el modo de actualización.
- **Estado de misión**: sección «Misión activa» en la plantilla de handoff de proyecto, con
  objetivo, OpenSpec, coordinador vigente, bloques y dependencias, reservas, ramas y worktrees,
  evidencias, decisiones, bloqueos y punto exacto de continuación.
- Plantilla AGENTS.md: bloque FORJA delimitado (`forja:start` / `forja:end`) que una nueva
  adopción actualiza sin tocar el resto del archivo.
- COLLABORATION.md: continuidad y transferencia de la coordinación entre agentes.

Fuera de alcance: comandos nuevos de `forja`, instaladores, orquestador, planificador de cuota,
router, mensajería, canal Codex → Claude (D-009), cambios en RP2, NensGo, BrunoMath o CallejeroCAT,
Sprint 2 de RP2.

## Capabilities

### New Capabilities

- `forja-adoption`: protocolo de adopción, descubrimiento por ambos agentes, registro de adopción
  y continuidad de misiones entre agentes.

### Modified Capabilities

Ninguna. Quota Monitor no cambia.

## Impact

- Documentación: `docs/ADOPTION.md`, `docs/COLLABORATION.md`, `docs/DECISIONS.md`,
  `docs/knowledge/README.md`, `templates/`.
- Configuración global del equipo (fuera del repositorio): `~/.claude/CLAUDE.md` (nuevo) y
  `~/.codex/AGENTS.md` (vacío hasta hoy), con copia previa.
- Bloques: Claude Code coordina, redacta el protocolo y ejecuta las pruebas iniciadas por Claude;
  Codex revisa el protocolo y ejecuta las pruebas iniciadas por Codex en proyectos desechables.
  Codex no edita archivos de FORJA en este cambio.
