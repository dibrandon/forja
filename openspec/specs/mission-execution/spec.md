# mission-execution Specification

## Purpose

Registrar y ejecutar misiones locales reproducibles con control de tareas, recursos, bloqueos
e interrupciones y con una autoridad de coordinación explícita.

## Requirements

### Requirement: Registro y almacenamiento por misión

`forja mission` SHALL persistir cada misión y sus tareas en una base local versionada fuera de
Git, con identidad y alcance verificables y ruta predeterminada en los datos del usuario o
sustituible con `--db`. El alta SHALL validar la política de cuota del manifiesto antes de
persistirla.

#### Scenario: Alta y reapertura

- **WHEN** se registra una misión con ID, ámbito y SHA válidos, se añaden tareas y otro proceso consulta el mismo ID y base
- **THEN** obtiene la misión y todas sus tareas con agente, bloque, base y estado persistentes

#### Scenario: Política de cuota inválida

- **WHEN** el manifiesto contiene un proveedor desconocido o reglas de cuota inválidas
- **THEN** el alta se rechaza sin crear la base ni su directorio
- **AND** se puede repetir el alta con la política corregida

#### Scenario: Identidad y evolución del esquema

- **WHEN** se abre para escritura una base válida de una versión anterior con una migración disponible
- **THEN** los datos se preservan y repetir la apertura no repite los efectos de la migración
- **AND** una versión futura, una base ajena o un ID de misión incompatible se rechazan conservando los datos

#### Scenario: Consulta de base ausente

- **WHEN** se consulta el estado de una misión sin base
- **THEN** se informa la ausencia y no se crea la base ni su directorio

### Requirement: Precedencias y prioridad determinista

FORJA SHALL validar el alta de un lote de tareas como un grafo acíclico y admitir solo tareas con
todas sus dependencias completadas. Entre las tareas elegibles ordena por prioridad descendente
y por secuencia de alta ascendente en caso de empate.

#### Scenario: Lote inválido

- **WHEN** el lote contiene una dependencia inexistente, un ciclo o un identificador repetido
- **THEN** el alta se rechaza sin dejar tareas ni aristas del lote

#### Scenario: Tarea de alta prioridad con dependencias

- **WHEN** una tarea de alta prioridad depende de una tarea con prioridad menor y hay dos tareas elegibles de igual prioridad
- **THEN** se respeta la secuencia de alta para las elegibles y la dependiente solo se admite tras completar sus requisitos

#### Scenario: Predecesora fallida o cancelada

- **WHEN** una tarea depende de una predecesora fallida o cancelada
- **THEN** no se la admite y el estado de la misión explica qué requisito impide ejecutarla

### Requirement: Reclamación exclusiva y concurrencia acotada

FORJA MUST reclamar y cerrar intentos con identidad exclusiva por misión y conservar un registro
ordenado y append-only de cambios operativos. La concurrencia predeterminada es uno y el máximo
configurado solo se aplica a ámbitos de escritura disjuntos.

#### Scenario: Dos runners sobre la misma base

- **WHEN** dos procesos invocan `run` simultáneamente sobre una misma base
- **THEN** solo el propietario adquiere la ejecución y deja un único intento para cada claim
- **AND** un resultado de un intento invalidado no cambia el estado de su tarea ni sus evidencias

#### Scenario: Cupo y solapamiento

- **WHEN** el máximo es dos y existen tareas listas independientes con dos raíces disjuntas y una raíz solapada
- **THEN** como máximo dos intentos están activos y ninguno coincide con un ámbito de escritura activo que lo solape
- **AND** con la configuración predeterminada solo se ejecuta uno a la vez

### Requirement: Pausa y resolución de bloqueos

FORJA SHALL detener nuevas admisiones al persistir un bloqueo o una pausa y drenar los intentos
ya admitidos. Reanudar levanta la pausa, y un bloqueo requiere resolución explícita y comprobación
de su causa.

#### Scenario: Pausa durante un intento

- **WHEN** se pausa durante un `run`, el intento actual termina y se vuelve a abrir la misión
- **THEN** la pausa persiste y no se admiten intentos nuevos hasta que se reanuda y se invoca otro `run`

#### Scenario: Parada ante un bloqueo

- **WHEN** una tarea lista queda bloqueada y quedan otras tareas elegibles
- **THEN** el runner registra causa y deja de admitir antes de reclamar la siguiente
- **AND** una resolución fallida mantiene el bloqueo, y una válida permite reevaluar en un `run` posterior

### Requirement: Reintento limitado y recuperación de intentos

FORJA SHALL conservar todos los números de intento y solo reintentar automáticamente fallos
o interrupciones si queda margen, se confirma el fin del árbol de procesos y el efecto admite
repetición segura.

#### Scenario: Fallo idempotente con margen

- **WHEN** una tarea idempotente falla, su proceso termina y queda un intento
- **THEN** se registra el fallo y puede admitirse un nuevo intento con número superior
- **AND** al agotar el límite el estado queda fallido y no se admite otro

#### Scenario: Interrupción del runner

- **WHEN** otro runner adquiere la base tras una caída con intentos huérfanos y confirma el cierre de sus procesos
- **THEN** conserva cada intento como interrumpido y reencola únicamente la tarea idempotente con margen
- **AND** una tarea no idempotente queda bloqueada con motivo y exige conciliación explícita de su efecto

#### Scenario: Timeout con efecto no idempotente

- **WHEN** vence el timeout de una tarea no idempotente y se confirma el fin de su árbol
- **THEN** la tarea queda bloqueada por `effect_uncertain` y el ciclo devuelve 2
- **AND** la resolución o cancelación exige evidencia de reconciliación y respeta el límite de intentos

#### Scenario: Supervivencia de un descendiente

- **WHEN** no se puede comprobar que el árbol del intento terminó tras una caída o un timeout
- **THEN** la tarea queda bloqueada con ese motivo y no se lanza un reemplazo

### Requirement: Ejecutor local explícito y acotado

FORJA MUST ejecutar `shell` con argumentos literales, directorio autorizado validado y timeout, y
MUST limitar los lanzamientos automáticos a plataformas donde pueda controlar su árbol de procesos.

#### Scenario: Argumentos literales

- **WHEN** se lanza un ejecutable permitido con espacios y metacaracteres en un argumento
- **THEN** se entregan como datos al ejecutable y no se interpretan mediante un shell

#### Scenario: Cwd inválido o supervisor no cualificado

- **WHEN** el directorio declarado escapa del ámbito o no hay supervisor cualificado
- **THEN** la tarea muestra la causa y no se ejecuta el comando

#### Scenario: Tiempo vencido

- **WHEN** se alcanza el timeout de una tarea
- **THEN** FORJA solicita cerrar el árbol, registra el resultado observado y bloquea si el fin no se acredita

#### Scenario: Salida normal en Windows con señal de raíz pendiente

- **WHEN** el Job Object queda vacío sin timeout ni interrupción y la señal del proceso raíz aún está pendiente
- **THEN** el supervisor espera esa señal durante un intervalo acotado para leer el código de salida
- **AND** si vence ese intervalo registra el cierre del árbol con código de salida sin confirmar

### Requirement: Lanzamiento autorizado de Codex

Una tarea Codex MUST disponer de modelo, esfuerzo y concesión explícita de un uso por intento.
El proceso usa `codex exec` con workspace-write, cwd explícito, salida JSON y multiagente
desactivado. El ID `all` queda reservado para el selector global de la CLI y MUST rechazarse
en el alta de nuevas tareas Codex.

#### Scenario: Perfil y concesión correctos

- **WHEN** está disponible el perfil cualificado, se autoriza el intento y la cuota lo permite
- **THEN** el proceso usa exactamente modelo, esfuerzo, sandbox y cwd declarados y emite captura por intento

#### Scenario: Intento sin permiso de lanzamiento

- **WHEN** falta el modelo o esfuerzo, o se pretende lanzar Codex sin concesión o con una ya usada
- **THEN** el alta inválida se rechaza o el runner informa espera de concesión, según corresponda
- **AND** no se inicia Codex ni se consume un nuevo intento

#### Scenario: Identificador reservado en altas Codex

- **WHEN** un lote incluye una tarea nueva de Codex con ID `all`
- **THEN** FORJA rechaza el lote con el motivo de la reserva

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

### Requirement: Tarea manual de Claude o de una persona

FORJA SHALL admitir tareas manuales para Claude, Codex y personas, con cierre explícito,
dependencias cumplidas y evidencia validada. Una tarea que espera cierre manual no ocupa un
slot automático. `start` SHALL registrar el inicio de una tarea manual lista para medir su
duración; sin `start`, la duración queda no medida.

#### Scenario: Espera y cierre manual

- **WHEN** una tarea de Claude está asignada al ejecutor manual y sus dependencias terminaron
- **THEN** FORJA muestra el handoff y la espera sin abrir un proceso de Claude
- **AND** un cierre autorizado con las evidencias declaradas registra un único intento y habilita sus dependientes

#### Scenario: Trabajo directo medido

- **WHEN** el coordinador ejecuta `start` sobre una tarea manual lista y después la cierra con `complete`
- **THEN** el intento registra como inicio el instante de `start` y su duración cuenta como trabajo directo del coordinador

### Requirement: Independencia del runtime anterior

La ejecución de misiones SHALL funcionar con el código de FORJA, sus archivos de alcance y
los ejecutores declarados, sin importar ni acceder en tiempo de ejecución a DW Forge.

#### Scenario: DW Forge ausente y accesos vigilados

- **WHEN** se ejecuta el circuito de misión en un entorno donde DW Forge no está montado y se detecta cualquier intento de importación, lectura o lanzamiento contra sus ubicaciones
- **THEN** el circuito completa sus operaciones válidas y el monitor registra cero intentos de acceso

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

### Requirement: Clasificación del trabajo

`status` y `report` SHALL desglosar el trabajo efectivo por clase: motor (`shell`), ejecutores
automáticos (`claude`, `codex`), coordinador directo (manual con agente `claude` o `codex`),
intervención humana (agente `manual`) y espera por cuota. Una tarea manual de un agente MUST NOT
presentarse como intervención humana.

#### Scenario: Tarea manual del coordinador pendiente

- **WHEN** queda pendiente una tarea manual con agente `claude`
- **THEN** el ETA la menciona como trabajo directo del coordinador, no como intervención humana
