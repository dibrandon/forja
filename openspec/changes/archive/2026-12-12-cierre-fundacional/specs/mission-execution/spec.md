## ADDED Requirements

### Requirement: Ejecución automática de Claude

FORJA SHALL ejecutar tareas `agent: claude, executor: claude` con `claude -p` bajo el supervisor
común, con concesión por ciclo, admisión por la cuota de Claude y modelo explícito. Antes de cada
lanzamiento MUST acreditar con `claude auth status` un login de suscripción de claude.ai
(`firstParty`) y rechazar los entornos con facturación por API.

#### Scenario: Lanzamiento con suscripción verificada

- **WHEN** una tarea Claude tiene concesión, cuota favorable y el login es de suscripción
- **THEN** FORJA lanza `claude -p` con su propio `--session-id`, el brief y el handoff por stdin
- **AND** registra tokens, sesión, plan y coste estimado como uso observado

#### Scenario: Facturación no acreditada o resultado inválido

- **WHEN** el login no es de suscripción, existe una clave de API, o el resultado no es `success`, informa error o corresponde a otra sesión
- **THEN** la tarea no se lanza o el intento termina como fallido sin habilitar a sus dependientes

### Requirement: Perfil de permisos de Claude

El perfil de Claude MUST usar `--restricted`, `--strict-mcp-config` y `--permission-prompts none`,
con modo `acceptEdits`, `dontAsk` o `plan` y nunca un modo que omita permisos.

#### Scenario: Herramientas de comandos sin patrón

- **WHEN** un plan preautoriza `Bash` o `PowerShell` sin un patrón de comando acotado
- **THEN** el alta se rechaza

### Requirement: Coordinación única con relevo verificable

Cada misión SHALL registrar su coordinador vigente en eventos append-only. Asumir o transferir
la coordinación MUST indicar el coordinador saliente y puede indicar la revisión leída; la
operación falla si cualquiera de los dos ha cambiado.

#### Scenario: Relevo entre agentes

- **WHEN** Codex indica `--from claude` y la revisión vigente
- **THEN** Codex pasa a ser el único coordinador y el evento registra agente, anterior y motivo

#### Scenario: Relevo obsoleto

- **WHEN** la revisión indicada no es la vigente o el coordinador saliente no coincide
- **THEN** la transferencia se rechaza sin cambios

### Requirement: Encadenamiento finito de ciclos

`forja mission drive` SHALL encadenar ciclos mientras haya progreso, esperar la renovación
registrada cuando solo existan bloqueos de cuota y revalidarlos, y detenerse ante cualquier otro
bloqueo, una espera manual, un cambio de coordinador o su plazo máximo. Un intento de FORJA MUST
NOT abrir ciclos de misión.

#### Scenario: Espera de cuota y continuación

- **WHEN** las únicas tareas bloqueadas lo están por cuota
- **THEN** `drive` espera la renovación, revalida esas tareas y abre un ciclo nuevo

#### Scenario: Recursión

- **WHEN** `run` o `drive` se invocan desde un proceso marcado como intento de FORJA
- **THEN** se rechazan sin abrir ciclo

### Requirement: Estimación de finalización

`status` y `report` SHALL mostrar progreso, tiempo transcurrido, trabajo efectivo, trabajo y
espera restantes como intervalos, ETA, confianza y motivos, calculados de forma determinista con
los datos de SQLite. Sin datos comparables, o con tareas sin camino de finalización, el ETA MUST
mostrarse como no disponible.

#### Scenario: Estimación con histórico

- **WHEN** hay duraciones completadas comparables para las tareas abiertas
- **THEN** el ETA es un intervalo que considera camino crítico y plazas, y declara las intervenciones humanas excluidas

## MODIFIED Requirements

### Requirement: Admisión condicionada a la cuota observada

Antes de cada ejecución automática de un proveedor, FORJA MUST aplicar el resultado del control
de cuota vigente y la política de recursos de la misión (mínimos, reserva propia y prioridad que
puede usar la reserva), registrando la observación que sustenta su decisión. Un bloqueo por
cuota MUST detener solo esa tarea.

#### Scenario: Insuficiente o desconocida

- **WHEN** el veredicto es 1 o 2, falta una ventana exigida, la observación ha caducado o un mínimo o reserva de misión no se alcanza
- **THEN** la tarea queda `blocked` con motivo `quota`, sin consumir un intento ni lanzar el proveedor
- **AND** las demás tareas elegibles siguen admitiéndose en el ciclo

#### Scenario: Observación suficiente

- **WHEN** el veredicto es 0 y se satisfacen los mínimos de misión con una observación vigente
- **THEN** la cuota permite el claim autorizado y se registran fuente, fecha, veredicto y las ventanas observadas

#### Scenario: Prioridad autorizada para la reserva

- **WHEN** la política fija `reserve_priority` y la tarea tiene esa prioridad o más
- **THEN** la tarea puede admitirse aunque solo quede la reserva, salvo cuota agotada
