# mission-continuity Specification

## Purpose

Que cualquier misión de un proyecto con FORJA pueda iniciarse, continuarse y relevarse a partir de
su estado persistente, sin depender de la conversación ni de la disponibilidad de un agente
concreto, y sin solapamientos de escritura entre agentes.

## Requirements

### Requirement: Estado de misión único
Cada proyecto SHALL tener una única fuente de estado vigente de la misión: «Misión activa» de su
handoff canónico. MUST permitir encontrar objetivo, alcance, autorización de publicación,
coordinador, base o SHA, rama o worktree, bloques, reservas, bloqueos, decisiones pendientes,
estado de validación, QA y publicación, y la siguiente acción útil. MAY remitir a fuentes
detalladas.

#### Scenario: Sesión nueva identifica el estado sin la crónica
- **WHEN** un agente arranca una sesión nueva con «Continúa la misión» y lee solo «Misión activa»
  y las referencias que necesita
- **THEN** identifica correctamente la misión, el coordinador, el alcance, el bloque elegible, la
  reserva, el SHA, lo pendiente y las condiciones de publicación, sin leer el histórico completo
  ni la conversación del agente anterior

#### Scenario: No hay dos estados vigentes
- **WHEN** se cierra un bloque
- **THEN** su estado se actualiza en su lugar canónico, y no queda ninguna otra tabla o resumen
  vigente que lo contradiga

### Requirement: Histórico separado del estado
El histórico de la misión SHALL conservarse íntegro, fechado y enlazado, separado o inequívocamente
delimitado del estado vigente. MUST NOT cargarse completo en cada encargo. Las afirmaciones
históricas MUST NOT presentarse como hechos operativos actuales.

#### Scenario: Una afirmación histórica obsoleta
- **WHEN** el histórico contiene un estado ya superado, como «REP-55 sin implementar»
- **THEN** ese texto queda como historia fechada, fuera del punto de entrada operativo, y no se
  borra

### Requirement: Evidencia vinculada a su base
Las evidencias y los recuentos de pruebas citados en el estado SHALL indicar el SHA, la fecha y el
alcance. El estado MUST distinguir integrado en local, publicado en el remoto, desplegado y
aceptado por QA.

#### Scenario: Prueba sobre otra base
- **WHEN** un recuento de pruebas procede de un SHA distinto del actual
- **THEN** el estado lo indica y no lo presenta como certificación del estado actual

### Requirement: Cuota actual antes de decidir
La decisión de iniciar o continuar trabajo SHALL basarse en la cuota actual, obtenida con el
mecanismo existente de FORJA. Una cifra de cuota anotada en el estado o en el histórico MUST NOT
usarse como autorización operativa.

#### Scenario: Dato de cuota antiguo en el handoff
- **WHEN** «Misión activa» contiene una cuota anotada horas antes
- **THEN** el agente consulta `forja quota` antes de lanzar trabajo y, si el dato es desconocido o
  antiguo, no lo trata como disponible

### Requirement: Contraste del estado con Git
Antes de actuar, el agente SHALL contrastar el estado declarado con Git (worktrees, ramas, SHA y
cambios sin confirmar) y con las reservas. Si discrepan, MUST resolverlo dentro de su autoridad o
registrar el conflicto, sin sobrescribir trabajo ni evidencias.

#### Scenario: Git y handoff no coinciden
- **WHEN** «Misión activa» declara una rama en un SHA y Git muestra otro con cambios sin confirmar
- **THEN** prevalece Git, el agente conserva los cambios y corrige o anota la discrepancia antes
  de escribir

### Requirement: Registro único de reservas
Cada misión SHALL tener un único registro de reservas, enlazado desde «Misión activa». Debe
identificar agente, bloque, rama o worktree y las rutas realmente afectadas. Antes de escribir
fuera del alcance reservado, el agente MUST actualizar su reserva. Si hay solapamiento, MUST
coordinar, dividir o transferir el trabajo de forma explícita.

#### Scenario: Reserva que no cubre lo que se va a modificar
- **WHEN** un agente descubre que necesita editar un archivo fuera de su reserva
- **THEN** amplía la reserva y comprueba que no hay conflicto antes de modificarlo

### Requirement: Liberación explícita
Una reserva SHALL liberarse o transferirse solo de forma explícita, con el estado de entrega, el
SHA y el trabajo restante. La pausa, la desconexión o la falta de cuota de un agente MUST NOT
liberar sus reservas.

#### Scenario: Bloque reservado y responsable sin cuota
- **WHEN** el responsable de un bloque reservado se queda sin cuota y no se puede descartar que
  siga trabajando
- **THEN** el otro agente no toma ese alcance, conserva los cambios sin confirmar, registra la
  situación y sigue con otro bloque elegible

#### Scenario: Responsable indisponible sin trabajo concurrente
- **WHEN** el responsable de un bloque no está disponible y el coordinador verifica que no hay ejecución concurrente
- **THEN** el coordinador registra una transferencia explícita con SHA y trabajo restante, conservando los cambios sin confirmar, antes de que otro agente escriba en ese alcance

#### Scenario: Transferencia legítima
- **WHEN** se registra la transferencia de un bloque con su SHA y su trabajo restante
- **THEN** el nuevo responsable continúa desde ese punto sin sobrescribir el trabajo anterior

### Requirement: Revisión no es reserva
Una revisión de solo lectura SHALL NOT contar como reserva de escritura. Si una revisión implica
corregir, MUST quedar definido quién modifica y cuándo.

#### Scenario: Revisor encuentra un defecto
- **WHEN** el revisor detecta un defecto en archivos reservados por el implementador
- **THEN** lo informa con evidencia, y la corrección la hace el implementador o se transfiere de
  forma explícita

### Requirement: Pausa, sesión nueva y relevo
FORJA SHALL distinguir tres situaciones: pausa (retoma el mismo agente), sesión nueva (reconstruye
desde los artefactos) y relevo (el otro agente asume la coordinación). En todas, el agente MUST
comprobar la cuota y la disponibilidad, el estado Git, «Misión activa», la autorización, las
reservas, los permisos efectivos y el próximo paso.

#### Scenario: Relevo de coordinación
- **WHEN** el responsable indica «Asume la coordinación» al otro agente
- **THEN** ese agente registra el relevo de forma inequívoca, sin que haya dos coordinadores
  simultáneos, conserva el trabajo anterior y resuelve sus reservas según la liberación explícita

### Requirement: Órdenes cortas y continuidad incremental
«Inicia la misión», «Continúa la misión» y «Asume la coordinación» SHALL poder ejecutarse solo con
el estado persistente. El estado MUST mantenerse al día durante el trabajo, para que el relevo no
dependa de que el agente saliente escriba un informe final. FORJA MUST NOT reactivar agentes de
forma automática.

#### Scenario: El agente saliente agotó su cuota sin cerrar
- **WHEN** un agente deja de estar disponible sin escribir un cierre
- **THEN** el otro reconstruye lo necesario a partir de las actualizaciones incrementales y, si
  hace falta que Dirección abra una sesión, indica solo esa acción mínima
