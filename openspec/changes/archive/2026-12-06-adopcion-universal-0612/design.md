# Design

## Context

FORJA v0.2 aporta Quota Monitor, metodología y plantillas, pero su adopción depende de que el
responsable explique el procedimiento en cada proyecto. El objetivo es que cualquiera de los dos
agentes lo encuentre y lo ejecute solo con «Implementa FORJA en este proyecto».

Restricciones: sin infraestructura nueva, sin APIs de pago, sin canal Codex → Claude (D-009),
configuración global solo con copia previa (AGENTS.md, regla 5), FORJA como única fuente de verdad.

## Decisions

### 1. Descubrimiento por el archivo global de instrucciones de cada agente

Claude Code carga `~/.claude/CLAUDE.md` y Codex carga `~/.codex/AGENTS.md` en todas las sesiones,
de cualquier proyecto. Ambos son capacidades nativas y documentadas. Se instala en los dos el
mismo bloque de unas diez líneas, delimitado por `<!-- forja:start -->` y `<!-- forja:end -->`,
que solo dice dónde está FORJA y qué documento seguir.

Alternativas descartadas:

- Skills de usuario (`~/.claude/skills`, `~/.codex/skills`): dos formatos distintos y activación
  por coincidencia con la descripción, menos determinista que unas instrucciones siempre cargadas.
  Se puede añadir más adelante si el bloque resulta insuficiente.
- Servidor MCP o comando nuevo: infraestructura que el encargo excluye.
- Variable de entorno o PATH: no la lee ningún agente por sí sola; D-005.

El bloque no contiene metodología: si cambia el protocolo, no hay que reinstalarlo. Su fuente
versionada es `templates/global/forja-discovery.md`.

### 2. Protocolo canónico en `docs/ADOPTION.md`

Sustituye a la guía anterior, que nunca se usó. Es un único documento ejecutable por cualquiera de
los dos agentes: pasos, comprobaciones, criterios de parada y las tres instrucciones. El detalle
de Git y colaboración se sigue leyendo en `GIT-WORKFLOW.md` y `COLLABORATION.md`, sin duplicarlo.

### 3. Registro de adopción en `docs/FORJA.md` del proyecto

Un archivo propio, separado de AGENTS.md, para que el registro no crezca dentro del contexto fijo
de los agentes. Contiene versión adoptada (`git describe` de FORJA), fecha, agente, decisiones de
adopción, particularidades, desviaciones aceptadas e historial. Su presencia significa «FORJA ya
adoptada» y activa el modo de actualización: comparar versiones, actualizar solo los bloques
delimitados y lo que falte, y añadir una fila al historial.

### 4. Versión sin herramienta nueva

La versión vigente es la salida de `git -C D:\dev\forja describe --tags --always --dirty` y la
rama actual; `CHANGELOG.md` explica las diferencias. Si FORJA no está en `main` o tiene cambios sin
confirmar, se registra tal cual.

### 5. Estado vivo de la misión en el handoff del proyecto

La plantilla `docs/HANDOFF.md` gana una sección «Misión activa» al principio, que se reescribe en
cada relevo, seguida del historial cronológico. Es el punto de entrada de «Continúa la misión» y
contiene el coordinador vigente: transferir la coordinación es actualizar ese campo con una entrada
en el historial. Si el proyecto ya tiene otro handoff, la sección se añade a ese archivo y
`docs/FORJA.md` indica dónde vive.

### 6. Bloques delimitados en los archivos del proyecto

La sección FORJA de AGENTS.md (y la de CLAUDE.md si hace falta) va entre `<!-- forja:start -->` y
`<!-- forja:end -->`. Una segunda adopción reemplaza solo ese bloque; el resto del archivo es del
proyecto y no se reescribe.

### 7. Precedencia

Las reglas funcionales y las decisiones explícitas del proyecto prevalecen. Las reglas
metodológicas de FORJA se aplican donde el proyecto no dice nada. Si chocan (por ejemplo, el
proyecto exige squash), no se cambia la regla del proyecto: se registra como desviación en
`docs/FORJA.md` y se informa al responsable.

### 8. Proyectos en espera

`docs/ADOPTION.md` mantiene una lista de proyectos cuya adopción todavía no está autorizada (RP2,
NensGo, BrunoMath, CallejeroCAT). Si la instrucción llega en uno de ellos, el agente pide
confirmación antes de modificar nada. El responsable retira el proyecto de la lista cuando quiera.

## Validation plan

Proyectos desechables fuera de los repositorios reales (directorio temporal de la sesión):

| Escenario | Claude (`claude -p`) | Codex (`codex exec`) |
| --- | --- | --- |
| Adopción inicial sin OpenSpec ni instrucciones (`notas-cli`) | sí | sí, en otra copia |
| Adopción inicial con OpenSpec, instrucciones, handoff propios y una regla que choca (`inventario-web`) | sí, en otra copia | sí |
| Segunda adopción sobre un proyecto ya preparado | sobre el de Codex | sobre el de Claude |
| Misión iniciada por un agente y continuada por el otro | continúa | inicia |
| Preservación de archivos previos | `git diff` contra el commit base en cada copia | |
| Cuota desde ambos entornos | dentro de la sesión | dentro del sandbox |

Las sesiones nuevas se lanzan sin indicar dónde está FORJA: si encuentran el protocolo, el
descubrimiento funciona. Revisión cruzada: Codex revisó el protocolo en solo lectura antes de las
pruebas (diez hallazgos; ver `validation.md`).

## Risks / Trade-offs

- Las instrucciones globales se cargan en todas las sesiones: el bloque debe ser corto y
  condicional para no interferir con otros trabajos.
- Una sesión de Codex en sandbox puede no poder escribir en `.git` ni ejecutar Quota Monitor; el
  protocolo indica dejar los cambios sin commit e informar.
- El descubrimiento depende de que FORJA siga en `D:\dev\forja`; si se mueve, hay que actualizar
  el bloque global.
