# agent-collaboration Specification

## Purpose

Aprovechar que Claude Code y Codex son pares con capacidades complementarias: debate técnico con
propuestas independientes, autonomía para tomar trabajo desbloqueado y experimentos acotados
antes de integrar.

## Requirements

### Requirement: Debate técnico con propuestas independientes
Cualquiera de los dos agentes SHALL poder iniciar un debate técnico dentro de la misión
autorizada, sin permiso individual de Dirección. Para una decisión importante, ambos MUST recibir
el mismo problema, requisitos, base SHA y evidencias, y formular primero una propuesta
independiente.

#### Scenario: Decisión significativa
- **WHEN** hay que elegir entre alternativas técnicas con impacto relevante
- **THEN** cada agente propone por separado antes de conocer la propuesta del otro, y el
  intercambio posterior compara evidencia y contraejemplos

### Requirement: Resolución por evidencia
Los debates SHALL resolverse por requisitos, pruebas, riesgo y mantenibilidad, no por identidad ni
jerarquía. El coordinador MAY cerrar el debate cuando deja de aportar evidencia. MUST elevar a
Dirección o al responsable legítimo las discrepancias importantes sin resolver, las decisiones de
Producto y las ampliaciones de alcance. El desacuerdo relevante, sus razones y el resultado MUST
conservarse en la fuente adecuada.

#### Scenario: Debate trivial
- **WHEN** la tarea es trivial
- **THEN** no se exige debate ni rondas fijas

#### Scenario: Tras decidir
- **WHEN** se elige una solución
- **THEN** un agente implementa y el otro revisa, salvo que se haya justificado un experimento
  acotado

### Requirement: Autonomía para tomar bloques desbloqueados
Cualquiera de los dos agentes SHALL poder asumir un bloque elegible no asignado dentro del alcance,
sin aprobación individual. Antes MUST comprobar dependencias, cuotas, reservas y estado Git, y
registrar la asignación de forma visible antes de escribir. MUST NOT ampliar la misión, publicar
ni sustituir decisiones de Dirección, Producto o QA.

#### Scenario: Bloque elegible
- **WHEN** un agente encuentra un bloque desbloqueado y sin responsable
- **THEN** lo registra a su nombre y lo ejecuta sin esperar un encargo adicional

#### Scenario: Bloque reservado o bloqueado
- **WHEN** el bloque está reservado por otro agente o tiene dependencias sin resolver
- **THEN** no lo toma, aunque el otro agente no tenga cuota

### Requirement: Validación experimental acotada
Cuando haya alternativas razonables y el valor lo justifique, SHALL poder hacerse un experimento
acotado en ramas o worktrees independientes, con la misma base, los mismos datos y criterios
definidos antes de empezar. Los experimentos MUST usar datos sintéticos o autorizados, y la
elección MUST basarse en resultados reproducibles.

#### Scenario: Alternativa fallida
- **WHEN** una alternativa no cumple los criterios
- **THEN** su evidencia y su rama se conservan, se explica el fallo y no se integra como solución

#### Scenario: Tarea sencilla
- **WHEN** la tarea no tiene alternativas relevantes
- **THEN** no se exige doble implementación
