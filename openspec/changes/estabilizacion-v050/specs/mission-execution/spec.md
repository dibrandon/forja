## MODIFIED Requirements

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
