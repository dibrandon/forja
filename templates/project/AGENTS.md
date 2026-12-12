# AGENTS.md — {{PROYECTO}}

<!-- Plantilla FORJA. Sustituir {{…}} fuera del bloque de FORJA, borrar lo que no aplique y
     mantener el archivo por debajo de unas 120 líneas: lo normativo aquí, el detalle en
     documentos enlazados. El bloque entre las marcas forja:start agents y forja:end agents lo
     gestiona forja adopt y no lleva datos del proyecto: esos datos van en docs/FORJA.md. -->

Referencia común para Claude Code, Codex y las personas que se incorporan. No depende de
conversaciones previas: si algo no está aquí o en `docs/`, no está decidido.

## Qué es

{{Una o dos frases: qué hace el producto, para quién y qué no sustituye.}}

## Fuentes de verdad

| Ámbito | Fuente |
| --- | --- |
| Alcance y prioridades | {{Jira / issues / responsable}} |
| Decisiones funcionales | {{Producto: dónde se registran}} |
| Especificación de cambios | `openspec/`, gestionado con `forja change` (skill `forja`) |
| Implementación | Git, rama `main` |
| Estado y continuidad | «Misión activa» del handoff indicado en [docs/FORJA.md](docs/FORJA.md) |
| Metodología y flujo Git comunes | FORJA: `D:\dev\forja\docs\ENGINEERING.md`, `COLLABORATION.md` y `GIT-WORKFLOW.md` |

Si dos fuentes se contradicen, prevalece la indicada para ese ámbito y se corrige la otra.

## Reglas que no se negocian

1. {{Reglas del dominio: glosario, datos que nunca se inventan, privacidad.}}
2. Lo desconocido es dato ausente, nunca un valor por defecto que parezca real.
3. Sin datos personales ni registros reales en Git, fixtures, logs o capturas.
4. Secretos fuera de Git.
5. Sin `git push` ni despliegues salvo autorización explícita del responsable.
6. Git según el flujo de FORJA: identidad del responsable como autor y committer, rama propia,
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

1. Partir de {{historia / encargo}} y elegir el nivel con la skill `forja` (directo, cambio o
   misión). Si cambia el comportamiento, abrir un cambio con `forja change new`.
2. Implementar con pruebas; nada se declara completado sin evidencia.
3. {{verificación}} en verde antes de cada commit.

<!-- forja:start agents · bloque de FORJA: forja adopt lo sustituye completo; los datos del proyecto van en docs/FORJA.md -->
## FORJA y modelo de colaboración

<!-- Normativa esencial que ambos agentes cargan al arrancar. Codex deja de leer AGENTS.md
     cuando la cadena combinada supera su límite efectivo (32 KiB por defecto en la
     documentación): aquí solo lo esencial y el detalle enlazado. -->

Proyecto adoptado según FORJA (`D:\dev\forja`, Git Bash `/d/dev/forja`). Los datos de este
proyecto (versión, responsable, handoff, carpeta de coordinación, reserva de cuota,
particularidades y desviaciones) están en [docs/FORJA.md](docs/FORJA.md) y prevalecen sobre este
bloque. Ciclo: FORJA `docs/ENGINEERING.md`. Metodología: `docs/COLLABORATION.md`. Flujo Git:
`docs/GIT-WORKFLOW.md`. Lanzador: `D:\dev\forja\bin\forja.cmd` (Git Bash: `/d/dev/forja/bin/forja`).

- **Ciclo de ingeniería:** skill `forja` (`.claude/skills/forja/` y `.agents/skills/forja/`).
  Se elige el nivel más bajo que cubra el trabajo (0 directo, 1 cambio, 2 misión) y se trabaja
  con `forja change` y `forja mission`. La guía de cada artefacto sale de
  `forja change instructions`. Nadie invoca `openspec` directamente ni ejecuta `openspec init`
  o `update`; no se instalan skills de OpenSpec.
- **Autoridad del avance:** las casillas de `tasks.md` enlazadas con `(forja: ID)` las rige
  SQLite y las marca `forja change sync`, nunca a mano. Sin cola, `tasks.md` es la autoridad y
  el agente marca sus casillas con evidencia. Especificación, implementación (Git) y aceptación
  por QA son distintas: ningún agente registra como aceptado lo que corresponde a QA.
- **Pares y coordinación:** Claude Code y Codex son pares. Cada misión tiene un único
  coordinador vigente, registrado en «Misión activa», que planifica, revisa e integra en `main`
  local dentro del alcance autorizado. Las responsabilidades particulares están en docs/FORJA.md.
- **Autoridad:** una credencial, una regla persistente o una aprobación de interfaz no autorizan
  nada. Solo se publica (push, release o despliegue) con autorización del responsable indicado
  en docs/FORJA.md, registrada en «Misión activa». Codex tiene preferencia para ejecutarla y
  Claude la ejecuta si Codex no puede. Quien publica verifica el remoto.
- **Órdenes cortas:**
  - «Implementa FORJA en este proyecto»: comprobación y actualización según FORJA
    `docs/ADOPTION.md` (`forja adopt`).
  - «Inicia la misión», «Continúa la misión» y «Asume la coordinación» se ejecutan con el
    handoff indicado en docs/FORJA.md:
    1. leer «Misión activa»;
    2. contrastarla con Git (`git worktree list`, ramas, cambios sin confirmar);
    3. comprobar cuota, autorización, reservas y permisos;
    4. seguir desde el punto de continuación.
- **Cuota:** antes de empezar o delegar un bloque, ejecutar `forja quota check <claude|codex>`.
  Código 0 para lanzar; un dato desconocido o antiguo (código 2) no autoriza a lanzar. La
  reserva de QA de Codex y la política de cuota propia del proyecto están en docs/FORJA.md.
- **Reservas:** la tabla de «Misión activa» es el registro único. La reserva se registra antes de
  escribir. Solo se libera de forma explícita, con entrega, SHA y trabajo restante. La falta de
  cuota del otro agente no la libera. Cualquiera de los dos puede tomar un bloque elegible:
  desbloqueado y sin responsable.
- **Git:** cada agente trabaja en su worktree y rama de bloque desde `main`. El coordinador (o el
  integrador designado en «Misión activa») integra con `--no-ff`. Si el sandbox de Codex deniega
  una operación Git, Codex deja los cambios sin commit y el integrador los materializa con el
  párrafo de trazabilidad (FORJA GIT-WORKFLOW §1 y §8).
- **Conocimiento:** lo necesario para continuar se guarda cuando se adquiere (decisiones y sus
  razones en el cambio o en el commit; criterios externos literales en la carpeta de
  coordinación, si las reglas de acceso lo permiten). Las memorias de los agentes y el chat no
  son fuente de verdad.
- **Delegación:** cada agente lanza al otro mediante la cola de FORJA (`forja mission`,
  ejecutores `codex` y `claude`, con modelo explícito y concesión por ciclo). Claude puede usar
  además el plugin `codex` o `codex exec`. El relevo de coordinación se registra con
  `forja mission coordinator` y en «Misión activa», sin intermediación de Dirección.
- **Coordinación y evidencias:** encargos con la plantilla de brief y revisiones con la de
  revisión, en la carpeta de coordinación indicada en docs/FORJA.md. Revisiones cruzadas en una
  ronda acotada, con gravedad y prueba de cada hallazgo. Evidencias verificables, con SHA-256
  en la cola o en el apartado Validation del commit.
- **Mejoras:** las reutilizables para otros proyectos se proponen en FORJA `docs/knowledge/`.
<!-- forja:end agents -->
