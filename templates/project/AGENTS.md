# AGENTS.md — {{PROYECTO}}

<!-- Plantilla FORJA v0.1. Sustituir {{…}}, borrar lo que no aplique y mantener el archivo por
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

## Modelo de colaboración

Claude Code y Codex tienen la misma responsabilidad; quien inicia una misión la coordina. Detalle
y capacidades verificadas: FORJA `docs/COLLABORATION.md`.

- Cuota antes de lanzar o delegar: `D:\dev\forja\bin\forja.cmd quota check <claude|codex>`
  (Git Bash: `/d/dev/forja/bin/forja`). Código 0 para lanzar; 2 significa dato desconocido o
  antiguo, no disponible. Reserva de QA de Codex: {{10}} %.
- Trabajo en paralelo: cada agente en su worktree y rama de bloque desde `main`; archivos
  reservados por bloque; el integrador revisa e integra con `--no-ff`.
- El sandbox de Codex no puede hacer commit en un worktree: deja los cambios y el integrador
  hace el commit con `Implemented by Codex, reviewed and committed by Claude.`
- Encargos con la plantilla de brief ({{carpeta de coordinación}}); revisiones cruzadas en una
  ronda acotada, con gravedad y prueba que reproduce cada hallazgo.
- Relevos: [docs/HANDOFF.md](docs/HANDOFF.md). Evidencias: {{dónde}}.
- Mejoras reutilizables para otros proyectos: proponerlas en FORJA `docs/knowledge/`.
