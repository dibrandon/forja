# Proposal

## Why

La orden de Dirección del 08/12/2026, «FORJA v0.3.1 — Misión de implementación del FIX único», y
el expediente de las investigaciones 05 y 09 (Claude y Codex, 08/12/2026) documentan cuatro
problemas:

- **Dependencia operativa.** Codex, sobre todo cuando lo delega Claude, no siempre puede
  materializar commits, ramas ni integraciones, así que Claude acaba integrando por él.
- **Permisos de Codex sin gobierno.** `~/.codex/rules/default.rules` tiene reglas globales
  `allow` acumuladas, entre ellas `git push origin`, que se ejecutan fuera del sandbox en
  cualquier proyecto.
- **Documentación que se contradice.** La normativa de FORJA y la de RP2 chocan entre sí:
  coordinador fijo, estado en `SPRINT-1-STATUS`, «índice compartido».
- **Conocimiento que se pierde.** Se pierden datos que solo vivían en la conversación, por
  ejemplo los criterios de Jira tras una compactación.

El objetivo es que, tras validarse en el Sprint 3 de RP2, FORJA pueda adoptarse en otro proyecto
sin seguir desarrollándola al mismo tiempo.

## What Changes

- **Un único estado de misión y relevo.** «Misión activa» pasa a ser el punto de entrada para
  iniciar, continuar y relevar, separado del histórico. Las reservas se liberan de forma explícita
  y la falta de cuota no las libera. Se describen tres situaciones: pausa, sesión nueva y relevo.
  Las órdenes cortas siguen siendo «Inicia la misión», «Continúa la misión» y «Asume la
  coordinación». *(Puntos 01, 02 y 12.)*
- **Autoridad y publicación.** Hay un coordinador vigente por misión y es intercambiable. Las
  reglas de publicación de Dirección se conservan íntegras, incluidas la preferencia de Codex y el
  relevo por Claude. Se separan cuatro cosas: permiso técnico, rol, autorización de misión y
  condiciones de publicación. *(Punto 04.)*
- **Permisos de Codex y simetría Git.** Se inventarían y sanean, de forma reversible, las reglas
  globales excesivas. Se prueba en repositorios desechables qué alternativa necesita menos
  cambios para que Codex cree ramas, haga commits, integre y releve. Se corrigen K-001, K-014 e
  INF-1. *(Puntos 05 y 08.)*
- **Colaboración.** Se regulan el debate técnico con propuestas independientes, la autonomía para
  tomar bloques desbloqueados y los experimentos acotados antes de integrar. *(Puntos 06, 07 y 08.)*
- **Conocimiento.** Se definen niveles de consulta L0–L3 con los mecanismos que ya existen y
  fuentes canónicas por ámbito. El conocimiento se guarda cuando se adquiere y se distinguen
  persistir, integrar y publicar. Las sesiones se gestionan de forma flexible. La base de
  conocimiento distingue experiencia, buena práctica y norma. *(Puntos 09 y 10.)*
- **Trazabilidad en los commits.** Se registran el implementador, el revisor, quién materializa
  el commit y quién integra, y el modelo y el esfuerzo cuando se pueden verificar, sin inventar
  datos. *(Punto 11.)*
- **Adopción.** El registro reconoce a RP2 como adoptante de v0.3.0. La actualización es
  idempotente e incluye el procedimiento de permisos y su restauración, y se prueba con una
  adopción limpia en un proyecto desechable. *(Punto 03.)*
- **Implantación en RP2.** Lo validado se instala en RP2 en local y se observa durante el
  Sprint 3.

## Capabilities

### New Capabilities

- `mission-continuity`: estado de misión único, reservas y liberaciones, reanudación y relevo de
  coordinación.
- `mission-authority`: coordinación intercambiable, autorización de misión, publicación, y
  separación entre capacidad técnica y autoridad, incluidos los permisos persistentes de los
  agentes.
- `git-workflow`: capacidades Git de ambos agentes por superficie, procedimiento y contingencia,
  convenciones y trazabilidad de agente, modelo y esfuerzo.
- `agent-collaboration`: debate técnico, autonomía para tomar bloques y validación experimental.
- `knowledge-management`: niveles de consulta, fuentes canónicas, persistencia del conocimiento,
  gestión de sesiones y registro de experiencias.

### Modified Capabilities

- `forja-adoption`:
  - el registro de adopciones refleja las reales;
  - la actualización es idempotente y preserva las particularidades del proyecto;
  - la adopción incluye la configuración de permisos con copia y restauración;
  - el handoff se alinea con `mission-continuity`.

## Impact

- **Documentación de FORJA:** `docs/COLLABORATION.md`, `docs/GIT-WORKFLOW.md`,
  `docs/DECISIONS.md`, `docs/ADOPTION.md`, `docs/knowledge/README.md`, `AGENTS.md` y `CLAUDE.md`.
- **Plantillas:** `templates/project/{AGENTS.md, CLAUDE.md, docs/HANDOFF.md, docs/FORJA.md,
  coordination/BRIEF.md, coordination/REVIEW.md}`. Si el piloto lo valida, una plantilla nueva de
  reglas de proyecto.
- **Configuración global:** `~/.codex/rules/default.rules`, solo para sanearla, con copia previa
  fuera de Git.
- **Pilotos:** repositorios desechables fuera de los proyectos reales, con datos ficticios y
  remotos locales.
- **RP2** (local, tras validar): `AGENTS.md`, `CLAUDE.md`, `docs/FORJA.md` y `docs/HANDOFF.md`.
  No se tocan código funcional, Producto ni QA.
- **Sin cambios en:**
  - Quota Monitor, salvo un defecto reproducido;
  - dependencias, binarios y plugins de terceros.
- **Sin publicación real:** ni push, ni release, ni despliegue, ni Jira o Confluence.
- **Fuera de alcance:**
  - orquestadores, daemons, mensajería, RAG o memoria vectorial, paneles, Git Gateway y
    reactivación automática;
  - adoptar NensGo, BrunoMath o CallejeroCAT.
