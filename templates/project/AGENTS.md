# AGENTS.md — {{PROYECTO}}

<!-- Plantilla FORJA. Sustituir {{…}}, borrar lo que no aplique y mantener el archivo por
     debajo de unas 120 líneas: lo normativo aquí, el detalle en documentos enlazados. -->

Referencia común para Claude Code, Codex y las personas que se incorporan. No depende de
conversaciones previas: si algo no está aquí o en `docs/`, no está decidido.

## Qué es

{{Una o dos frases: qué hace el producto, para quién y qué no sustituye.}}

## Fuentes de verdad

| Ámbito | Fuente |
| --- | --- |
| Alcance y prioridades | {{Jira / issues / responsable}} |
| Decisiones funcionales | {{Producto: dónde se registran}} |
| Especificación técnica de cambios | `openspec/` |
| Implementación | Git, rama `main` |
| Estado y continuidad | [docs/HANDOFF.md](docs/HANDOFF.md) |
| Metodología y flujo Git comunes | FORJA: `D:\dev\forja\docs\COLLABORATION.md` y `D:\dev\forja\docs\GIT-WORKFLOW.md` |

Si dos fuentes se contradicen, prevalece la indicada para ese ámbito y se corrige la otra.

## Reglas que no se negocian

1. {{Reglas del dominio: glosario, datos que nunca se inventan, privacidad.}}
2. Lo desconocido es dato ausente, nunca un valor por defecto que parezca real.
3. Sin datos personales ni registros reales en Git, fixtures, logs o capturas.
4. Secretos fuera de Git.
5. Sin `git push` ni despliegues salvo autorización explícita de {{responsable}}.
6. Git según el flujo de FORJA: identidad de {{responsable}} como autor y committer, rama propia,
   `merge --no-ff`, commits con Context/Changes/Validation/Notes, sin rebase, squash ni force push.

## Comandos

```bash
{{instalación}}
{{pruebas}}
{{verificación completa antes de cada commit}}
```

## Estructura

```
{{carpetas principales y su responsabilidad}}
```

## Flujo de trabajo

1. Partir de {{historia / encargo}}. Si cambia el comportamiento, proponerlo en OpenSpec
   (`openspec-propose`; skills en `.claude/skills` y `.agents/skills`).
2. Implementar con pruebas; nada se declara completado sin evidencia.
3. {{verificación}} en verde antes de cada commit.

<!-- forja:start agents · bloque de FORJA: una nueva adopción solo actualiza lo que hay entre estas marcas -->
## FORJA y modelo de colaboración

Proyecto adoptado según FORJA (`D:\dev\forja`, Git Bash `/d/dev/forja`); versión, particularidades
y desviaciones en [docs/FORJA.md](docs/FORJA.md). Metodología: FORJA `docs/COLLABORATION.md`;
flujo Git: FORJA `docs/GIT-WORKFLOW.md`. Claude Code y Codex tienen la misma responsabilidad;
quien inicia una misión la coordina y la coordinación es transferible.

- «Implementa FORJA en este proyecto»: comprobación y actualización según FORJA `docs/ADOPTION.md`.
- «Inicia <misión>»: leer este archivo y el handoff, consultar cuotas, proponer en OpenSpec si
  cambia el comportamiento, dividir en bloques con archivos reservados y rellenar «Misión activa»
  en [{{docs/HANDOFF.md}}]({{docs/HANDOFF.md}}).
- «Continúa la misión»: leer «Misión activa», comprobar cuota y estado Git (`git worktree list`,
  ramas, cambios sin confirmar) y seguir desde el punto de continuación.
- Cuota antes de empezar o delegar un bloque y periódicamente en misiones largas:
  `D:\dev\forja\bin\forja.cmd quota check <claude|codex>` (Git Bash: `/d/dev/forja/bin/forja`).
  Código 0 para lanzar; 2 significa dato desconocido o antiguo, no disponible. Reserva de QA de
  Codex: {{10}} %. {{Política de cuota propia del proyecto, si existe.}}
- Si un agente se queda sin cuota, el otro asume los bloques desbloqueados sin trabajo concurrente
  sobre los mismos archivos y actualiza «Misión activa».
- Trabajo en paralelo: cada agente en su worktree y rama de bloque desde `main`; archivos
  reservados por bloque; el integrador revisa e integra con `--no-ff` solo con autorización de
  {{responsable}}.
- Claude delega en Codex (plugin `codex` o `codex exec` fijando modelo y esfuerzo). Codex no lanza
  a Claude: deja el brief en la carpeta de coordinación y la misión activa actualizada, y el
  responsable abre Claude con «Continúa la misión».
- Si el sandbox de Codex no puede hacer commit, deja los cambios y el integrador hace el commit con
  `Implemented by Codex, reviewed and committed by Claude.`
- Encargos con la plantilla de brief ({{docs/coordination/}}); revisiones cruzadas en una ronda
  acotada, con gravedad y prueba que reproduce cada hallazgo. Evidencias: {{dónde}}.
- Mejoras reutilizables para otros proyectos: proponerlas en FORJA `docs/knowledge/`.
<!-- forja:end agents -->
