# Spec Delta

## Purpose

Permitir que Claude Code y Codex consulten, sin consumir inferencia, la cuota disponible de ambos
proveedores con un contrato común que nunca confunda un dato desconocido con disponibilidad.

## ADDED Requirements

### Requirement: Consulta sin inferencia
La herramienta SHALL obtener la cuota sin iniciar inferencias, hilos, turnos ni sesiones de
programación en ningún proveedor.

#### Scenario: Consulta a Codex App Server
- **WHEN** se consulta la cuota de Codex por App Server
- **THEN** solo se envían `initialize`, la notificación `initialized` y `account/rateLimits/read`
- **AND** el proceso de App Server termina al acabar la consulta o al vencer el tiempo límite

#### Scenario: Statusline de Claude
- **WHEN** Claude Code ejecuta `forja statusline`
- **THEN** la herramienta lee la entrada estándar, persiste el resumen y no realiza llamadas de red

### Requirement: Contrato normalizado
La herramienta SHALL devolver, por proveedor, la fuente, la fecha de observación, la antigüedad,
la frescura, la disponibilidad y una lista de ventanas con identificador, duración, porcentaje
usado, porcentaje restante, fecha de reinicio y si el reinicio ya ha pasado.

#### Scenario: Número variable de ventanas
- **WHEN** un proveedor informa una, dos o más ventanas, o ninguna
- **THEN** el resultado contiene exactamente las ventanas informadas, sin inventar las ausentes

#### Scenario: Salida JSON
- **WHEN** se ejecuta `forja quota status --json`
- **THEN** la salida es un único documento JSON con la versión del esquema y un elemento por proveedor

### Requirement: Datos desconocidos y antiguos
La herramienta MUST distinguir datos recientes, antiguos, desconocidos y agotados, y MUST NOT
representar un dato desconocido como disponible.

#### Scenario: Sin datos
- **WHEN** no hay ninguna observación de un proveedor
- **THEN** su disponibilidad es `unknown` y sus porcentajes restantes son nulos, nunca 100

#### Scenario: Observación antigua
- **WHEN** la observación más reciente supera la antigüedad configurada
- **THEN** la frescura es `stale` y `check` no la acepta como suficiente

#### Scenario: Reinicio vencido
- **WHEN** la fecha de reinicio de una ventana ya ha pasado y no hay una observación posterior
- **THEN** la ventana se marca con el reinicio vencido y su porcentaje restante es desconocido
- **AND** no se supone que la ventana se ha restaurado

#### Scenario: Agotado
- **WHEN** una ventana vigente llega al 100 % usado o el proveedor indica que el uso no está permitido
- **THEN** la disponibilidad es `exhausted`

### Requirement: Reserva de QA de Codex
La herramienta SHALL reservar un porcentaje configurable de cada ventana de Codex para QA, con un
10 % por defecto.

#### Scenario: Dentro de la reserva
- **WHEN** alguna ventana vigente de Codex tiene un porcentaje restante igual o inferior a la reserva
- **THEN** `forja quota check codex` termina con código 1 e indica que solo queda la reserva de QA
- **AND** con `--qa` la comprobación acepta el uso de la reserva si la cuota no está agotada

### Requirement: Comprobación por proveedor
`forja quota check <proveedor>` SHALL terminar con código 0 si hay cuota suficiente con datos
recientes, 1 si la cuota es insuficiente y 2 si los datos son desconocidos o antiguos.

#### Scenario: Datos recientes y suficientes
- **WHEN** todas las ventanas vigentes tienen datos recientes y superan la reserva
- **THEN** el código de salida es 0

### Requirement: Fuentes de Codex
La herramienta SHALL usar Codex App Server como fuente principal y los registros JSONL de sesiones
como respaldo, indicando siempre la fuente utilizada.

#### Scenario: App Server no disponible
- **WHEN** App Server falla o no responde a tiempo
- **THEN** se usa el último `rate_limits` de los registros JSONL con su marca temporal original
- **AND** el error de App Server se incluye en el resultado

### Requirement: Statusline de Claude reversible
La integración con Claude Code SHALL preservar la configuración existente y poder retirarse.

#### Scenario: Instalación con statusline previa
- **WHEN** `~/.claude/settings.json` ya define una `statusLine` ajena a FORJA
- **THEN** la instalación se niega y no modifica el archivo

#### Scenario: Instalación y retirada
- **WHEN** se instala y después se retira la statusline de FORJA
- **THEN** se crea una copia de seguridad antes de cada escritura y el resto de claves queda intacto

#### Scenario: Ejecución local sin datos nuevos
- **WHEN** Claude Code vuelve a ejecutar la statusline sin una respuesta nueva de la API
- **THEN** la fecha de observación de las ventanas no cambia

### Requirement: Diagnóstico
`forja quota doctor` SHALL comprobar el entorno (Python, Codex, App Server, registros JSONL,
statusline de Claude, almacenamiento) e informar de cada comprobación con su resultado.

#### Scenario: Componente ausente
- **WHEN** falta un componente, por ejemplo la statusline de Claude
- **THEN** doctor lo indica con una acción sugerida y termina con código distinto de 0
