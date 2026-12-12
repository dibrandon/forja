## MODIFIED Requirements

### Requirement: Integración con OpenSpec del proyecto
La adopción SHALL preparar OpenSpec como componente interno gestionado por FORJA: inicializarlo
con `openspec init --tools none` solo si el proyecto no lo tiene, y MUST NOT modificar las
especificaciones, los cambios activos ni el archivo histórico de un proyecto que ya lo usa. Las
especificaciones de cada proyecto permanecen en el proyecto.

#### Scenario: Proyecto con OpenSpec
- **WHEN** el proyecto ya tiene `openspec/`
- **THEN** no se ejecuta `openspec init` ni `openspec update` en el proyecto, se conservan sus specs y cambios, se instala la skill de FORJA y se retiran solo las skills de OpenSpec idénticas a las generadas

#### Scenario: Proyecto sin OpenSpec
- **WHEN** el proyecto no tiene `openspec/`
- **THEN** se inicializa con `--tools none`, la configuración curada de FORJA y la skill de FORJA, sin skills de OpenSpec

#### Scenario: Skill de OpenSpec personalizada
- **WHEN** una skill `openspec*` del proyecto difiere de la generada por la versión fijada
- **THEN** se conserva y la adopción la informa como pendiente de decisión

### Requirement: Continuidad de misiones entre agentes
Un proyecto adoptado SHALL conservar el estado vivo de la misión en su handoff: objetivo y alcance,
cambios, coordinador vigente, archivos reservados, ramas y worktrees, decisiones, bloqueos y
punto exacto de continuación. El estado de las tareas encoladas se consulta en SQLite. La
coordinación MUST ser transferible entre agentes; cualquiera de los dos puede lanzar al otro a
través de la cola (D-023).

#### Scenario: Continúa la misión
- **WHEN** el responsable escribe «Continúa la misión» al agente que no la inició
- **THEN** el agente lee la misión activa del handoff, comprueba la cuota y el estado Git, y continúa desde el punto de continuación sin la conversación original

#### Scenario: Agente sin cuota
- **WHEN** el agente que tiene un bloque se queda sin cuota
- **THEN** el otro agente no toma ese bloque hasta que conste una liberación o transferencia explícita registrada tras verificar que no hay trabajo concurrente; conserva los cambios sin confirmar y avanza con otros bloques desbloqueados

## ADDED Requirements

### Requirement: Skill única subordinada a FORJA
La adopción SHALL instalar una única skill de FORJA para Claude Code y Codex y retirar las skills
de OpenSpec solo cuando sean idénticas a las que genera la versión fijada; las personalizadas MUST
conservarse e informarse.

#### Scenario: Skills generadas sin cambios
- **WHEN** las skills `openspec*` del proyecto coinciden byte a byte con las generadas
- **THEN** se retiran y queda solo la skill de FORJA

### Requirement: Adopción y migración automatizadas
`forja adopt` SHALL detectar el modo (nuevo, con OpenSpec, actualización o al día), diagnosticar
sin escribir por defecto y, con `--apply`, aplicar solo las acciones deterministas. MUST exigir un
repositorio Git y, si hay acciones, el árbol limpio; MUST rechazar los proyectos protegidos salvo autorización
explícita y MUST ser idempotente. Sus códigos de salida distinguen al día (0), cambios pendientes
(1), conflictos que exigen decisión (2) y precondición incumplida (3).

#### Scenario: Segunda ejecución
- **WHEN** se ejecuta `forja adopt --apply` dos veces seguidas
- **THEN** la segunda no modifica ningún archivo y devuelve 0

#### Scenario: Árbol con cambios
- **WHEN** el proyecto tiene cambios sin confirmar y el plan tiene acciones
- **THEN** `--apply` no escribe nada y devuelve 3

#### Scenario: Recuperación
- **WHEN** una adopción aplicada debe deshacerse
- **THEN** basta Git (descartar la rama de adopción o revertir su commit), porque `adopt` solo escribe dentro del proyecto y con el árbol limpio
