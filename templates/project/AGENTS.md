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

<!-- Normativa esencial (L0) que ambos agentes cargan al arrancar. Codex deja de leer AGENTS.md
     cuando la cadena combinada supera su límite efectivo (32 KiB por defecto en la
     documentación). Mantener aquí solo lo esencial y enlazar el detalle. -->

Proyecto adoptado según FORJA (`D:\dev\forja`, Git Bash `/d/dev/forja`). Versión, particularidades
y desviaciones: [docs/FORJA.md](docs/FORJA.md). Metodología: FORJA `docs/COLLABORATION.md`. Flujo
Git: FORJA `docs/GIT-WORKFLOW.md`.

- **Pares y coordinación:** Claude Code y Codex son pares. Cada misión tiene un único
  coordinador vigente, registrado en «Misión activa», que planifica, revisa e integra en `main`
  local dentro del alcance autorizado. {{Responsabilidades particulares del proyecto, por ejemplo
  quién documenta en Jira.}}
- **Autoridad:** una credencial, una regla persistente o una aprobación de interfaz no autorizan
  nada. Solo se publica (push, release o despliegue) con autorización de {{responsable}},
  registrada en «Misión activa». Codex tiene preferencia para ejecutarla y Claude la ejecuta si
  Codex no puede. Quien publica verifica el remoto.
- **Órdenes cortas:**
  - «Implementa FORJA en este proyecto»: comprobación y actualización según FORJA
    `docs/ADOPTION.md`.
  - «Inicia la misión», «Continúa la misión» y «Asume la coordinación» se ejecutan con
    [{{docs/HANDOFF.md}}]({{docs/HANDOFF.md}}):
    1. leer «Misión activa»;
    2. contrastarla con Git (`git worktree list`, ramas, cambios sin confirmar);
    3. comprobar cuota, autorización, reservas y permisos;
    4. seguir desde el punto de continuación.
- **Cuota:** antes de empezar o delegar un bloque, ejecutar
  `D:\dev\forja\bin\forja.cmd quota check <claude|codex>` (Git Bash: `/d/dev/forja/bin/forja`).
  Código 0 para lanzar; un dato desconocido o antiguo (código 2) no autoriza a lanzar. Reserva de QA de Codex:
  {{10}} %. {{Política de cuota propia del proyecto, si existe.}}
- **Reservas:** la tabla de «Misión activa» es el registro único. La reserva se registra antes de
  escribir. Solo se libera de forma explícita, con entrega, SHA y trabajo restante. La falta de cuota del otro agente no la
  libera. Cualquiera de los dos puede tomar un bloque elegible: desbloqueado y sin responsable.
- **Git:** cada agente trabaja en su worktree y rama de bloque desde `main`. El coordinador (o el
  integrador designado en «Misión activa») integra con `--no-ff`. Si el sandbox de Codex deniega una operación Git, Codex deja los cambios
  sin commit y el integrador los materializa con el párrafo de trazabilidad (FORJA GIT-WORKFLOW
  §1 y §8).
- **Conocimiento:** lo necesario para continuar se guarda cuando se adquiere (decisiones y sus
  razones en OpenSpec o en el commit; criterios externos literales en la carpeta de coordinación,
  si las reglas de acceso lo permiten). Las memorias de los agentes y el chat no son fuente de
  verdad.
- **Delegación:** cada agente lanza al otro mediante la cola de FORJA (`forja mission`,
  ejecutores `codex` y `claude`, con modelo explícito y concesión por ciclo). Claude puede usar
  además el plugin `codex` o `codex exec`. El relevo de coordinación se registra con
  `forja mission coordinator` y en «Misión activa», sin intermediación de Dirección.
- **Coordinación y evidencias:** encargos con la plantilla de brief ({{docs/coordination/}}).
  Revisiones cruzadas en una ronda acotada, con gravedad y prueba de cada hallazgo. Evidencias:
  {{dónde}}.
- **Mejoras:** las reutilizables para otros proyectos se proponen en FORJA `docs/knowledge/`.
<!-- forja:end agents -->
