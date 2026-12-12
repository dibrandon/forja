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

#### Scenario: Versión candidata no validada
- **WHEN** una versión candidata solo se ha preparado en una rama del proyecto, sin validar ni integrar
- **THEN** el registro no la declara adoptada ni validada; indica candidato, base y validación pendiente

### Requirement: Quota Monitor por referencia
La adopción MUST NOT copiar Quota Monitor al proyecto; MUST invocarlo desde la instalación central
de FORJA y conservar las políticas de cuota propias del proyecto.

#### Scenario: Consulta desde el proyecto
- **WHEN** un agente necesita la cuota trabajando en un proyecto adoptado
- **THEN** ejecuta el lanzador de FORJA por ruta absoluta y aplica también la política de cuota del proyecto si existe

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

### Requirement: Registro central de proyectos adoptados
`docs/ADOPTION.md` SHALL distinguir los proyectos que ya adoptaron FORJA, con su versión y su
evidencia, de los que esperan una autorización expresa de adopción. Un proyecto MUST NOT figurar
como pendiente de primera adopción si ya la tiene registrada. Tampoco MUST darse por adoptado solo
porque existan archivos aislados.

#### Scenario: Proyecto ya adoptado
- **WHEN** un proyecto tiene `docs/FORJA.md` con una adopción registrada
- **THEN** el registro central lo muestra como adoptado en esa versión y las actualizaciones siguen el procedimiento de actualización

### Requirement: Configuración de permisos reproducible en la adopción
Si la adopción instala o actualiza configuración de permisos de un agente, SHALL hacerlo con
preflight de la política efectiva, copia de seguridad, aplicación idempotente y verificación por
cliente. Debe incluir un procedimiento de restauración documentado. MUST NOT conceder permisos
globales nuevos.

#### Scenario: Actualización repetida
- **WHEN** se repite la actualización en un proyecto que ya tiene la configuración vigente
- **THEN** no se duplican reglas ni bloques, y la verificación confirma el mismo resultado

#### Scenario: Adopción limpia en un proyecto desechable
- **WHEN** se adopta FORJA en un proyecto sintético distinto
- **THEN** se puede iniciar y relevar una misión sin modificar estructuralmente FORJA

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
