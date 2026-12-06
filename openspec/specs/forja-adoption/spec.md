# forja-adoption Specification

## Purpose

Permitir que Claude Code y Codex adopten FORJA en cualquier proyecto con la sola instrucción
«Implementa FORJA en este proyecto», preservando lo existente, registrando la versión adoptada
y dejando el proyecto listo para que cualquiera de los dos continúe sus misiones.

## Requirements

### Requirement: Protocolo canónico de adopción
FORJA SHALL mantener un único protocolo de adopción en `docs/ADOPTION.md`, ejecutable igual por
Claude Code y por Codex, que cubra: localización de FORJA y de su versión, identificación y
análisis del repositorio, lectura de instrucciones y especificaciones existentes, detección de
incompatibilidades, incorporación de convenciones sin destruir las existentes, OpenSpec, Quota
Monitor por referencia, Git, coordinación, revisión y handoffs, validación y registro.

#### Scenario: Instrucción recibida en un proyecto sin referencias a FORJA
- **WHEN** el responsable escribe «Implementa FORJA en este proyecto» a cualquiera de los dos agentes en un proyecto que no menciona FORJA
- **THEN** el agente localiza `docs/ADOPTION.md` en FORJA y lo sigue sin necesitar más instrucciones

#### Scenario: FORJA no localizable
- **WHEN** la ruta de FORJA no existe
- **THEN** el agente lo dice y pregunta, sin reconstruir el protocolo de memoria

#### Scenario: Proyecto en espera
- **WHEN** el proyecto figura en la lista de proyectos en espera del protocolo
- **THEN** el agente pide confirmación al responsable antes de modificar nada

### Requirement: Descubrimiento por ambos agentes
FORJA SHALL proporcionar un bloque de descubrimiento breve, versionado en
`templates/global/forja-discovery.md`, para el archivo global de instrucciones nativo de cada
agente. El bloque MUST limitarse a indicar dónde está FORJA y qué documento seguir, sin copiar la
metodología, y su instalación MUST hacerse con copia previa y reversión documentada.

#### Scenario: Instalación en el equipo
- **WHEN** se instala el bloque en `~/.claude/CLAUDE.md` y en `~/.codex/AGENTS.md`
- **THEN** existe una copia previa de cada archivo, el bloque está delimitado por `forja:start` y `forja:end`, y retirarlo deja el archivo como estaba

### Requirement: Preservación de lo existente
La adopción MUST NOT sobrescribir, borrar ni reescribir instrucciones, especificaciones, reglas
funcionales, handoffs o configuración del proyecto. Lo que añade FORJA a archivos existentes MUST
ir en bloques delimitados o en archivos nuevos.

#### Scenario: Proyecto con instrucciones propias
- **WHEN** el proyecto ya tiene AGENTS.md o CLAUDE.md
- **THEN** su contenido previo se conserva íntegro y FORJA solo añade su bloque delimitado y lo que falte

#### Scenario: Regla del proyecto incompatible con FORJA
- **WHEN** una regla del proyecto contradice la metodología de FORJA
- **THEN** la regla del proyecto no se cambia, se registra como desviación en `docs/FORJA.md` y se informa al responsable

### Requirement: Integración con OpenSpec del proyecto
La adopción SHALL inicializar OpenSpec solo si el proyecto no lo tiene, y MUST NOT modificar las
especificaciones, los cambios activos ni el archivo histórico de un proyecto que ya lo usa. Las
especificaciones de cada proyecto permanecen en el proyecto.

#### Scenario: Proyecto con OpenSpec
- **WHEN** el proyecto ya tiene `openspec/`
- **THEN** no se ejecuta `openspec init` ni `openspec update` en el proyecto, se conservan sus specs y cambios, y solo se copian las skills de agente o las reglas de configuración que falten

#### Scenario: Proyecto sin OpenSpec
- **WHEN** el proyecto no tiene `openspec/`
- **THEN** se inicializa con skills para Claude Code y Codex y la configuración curada de FORJA

### Requirement: Registro e idempotencia
La adopción SHALL registrar en `docs/FORJA.md` del proyecto la versión de FORJA adoptada, la fecha,
el agente, las particularidades y desviaciones, y un historial. Una nueva petición de adopción en
un proyecto con `docs/FORJA.md` MUST realizar una comprobación y actualización controlada, sin
reinstalar ni duplicar documentación.

#### Scenario: Segunda adopción con la misma versión
- **WHEN** se pide adoptar FORJA en un proyecto cuyo registro ya indica la versión vigente
- **THEN** el agente comprueba la adopción, no duplica secciones ni archivos y, si no hay nada que reparar, no crea rama, commit ni fila de historial

#### Scenario: Adopción interrumpida
- **WHEN** no existe `docs/FORJA.md` pero hay bloques de FORJA, una rama de adopción o cambios sin confirmar de una adopción anterior
- **THEN** el agente reanuda desde el primer paso incompleto sin rehacer ni duplicar lo hecho

#### Scenario: Segunda adopción con una versión nueva
- **WHEN** el registro indica una versión anterior a la vigente
- **THEN** solo se actualizan los bloques delimitados y las piezas que falten, y el historial registra el cambio de versión

### Requirement: Quota Monitor por referencia
La adopción MUST NOT copiar Quota Monitor al proyecto; MUST invocarlo desde la instalación central
de FORJA y conservar las políticas de cuota propias del proyecto.

#### Scenario: Consulta desde el proyecto
- **WHEN** un agente necesita la cuota trabajando en un proyecto adoptado
- **THEN** ejecuta el lanzador de FORJA por ruta absoluta y aplica también la política de cuota del proyecto si existe

### Requirement: Continuidad de misiones entre agentes
Un proyecto adoptado SHALL conservar el estado vivo de la misión en su handoff: objetivo y alcance,
cambios OpenSpec, coordinador vigente, bloques y dependencias, archivos reservados, ramas y
worktrees, trabajo hecho y pendiente, evidencias, decisiones, bloqueos y punto exacto de
continuación. La coordinación MUST ser transferible entre agentes sin canal de ejecución de Codex
hacia Claude.

#### Scenario: Continúa la misión
- **WHEN** el responsable escribe «Continúa la misión» al agente que no la inició
- **THEN** el agente lee la misión activa del handoff, comprueba la cuota y el estado Git, y continúa desde el punto de continuación sin la conversación original

#### Scenario: Agente sin cuota
- **WHEN** el agente que tiene un bloque se queda sin cuota
- **THEN** el otro agente asume los bloques desbloqueados solo si no hay trabajo concurrente sobre los mismos archivos, y actualiza el coordinador y la misión activa
