# Spec Delta

## ADDED Requirements

### Requirement: Lectura de la cuota de Claude con /usage
La herramienta SHALL obtener la cuota de Claude bajo demanda ejecutando el comando local `/usage` en
un proceso no interactivo y aislado de Claude Code, usando solo el objeto estructurado
`usage_report` y la autenticación existente, sin shell, sin herramientas, sin plugins, sin MCP y
sin guardar la sesión.

#### Scenario: Consulta correcta
- **WHEN** Claude Code devuelve un `usage_report` con filas de límites
- **THEN** cada fila se convierte en una ventana con porcentaje usado, reinicio y duración cuando se conoce
- **AND** las filas con `scope` se identifican como límites específicos de modelo o superficie

#### Scenario: Informe sin datos estructurados
- **WHEN** la respuesta no contiene `usage_report` o sus límites son nulos
- **THEN** la consulta falla con un error explicativo y no se interpreta el texto del terminal

#### Scenario: Proceso que no responde
- **WHEN** Claude Code no termina dentro del tiempo límite
- **THEN** se mata su árbol de procesos y la consulta falla

### Requirement: Salvaguarda de inferencia en /usage
La herramienta MUST rechazar cualquier respuesta de `/usage` con indicios de inferencia y MUST
desactivar esa fuente hasta que una persona la reactive.

#### Scenario: Indicio de inferencia
- **WHEN** el mensaje no es sintético o el resultado informa turnos, tiempo de API o coste distintos de cero
- **THEN** la consulta falla, se registra la detección y no se vuelve a lanzar `/usage`

### Requirement: Fuentes de Claude
La herramienta SHALL usar `/usage` como fuente principal bajo demanda, la statusline como
complemento y la última observación válida como respaldo, indicando la fuente utilizada.

#### Scenario: Consulta fallida con observación previa
- **WHEN** `/usage` falla y existe una observación válida guardada
- **THEN** se devuelve esa observación con su fecha original y el error de actualización

#### Scenario: Intervalo mínimo
- **WHEN** el último intento de `/usage` es más reciente que el intervalo mínimo configurado
- **THEN** no se lanza ningún proceso y se usa la observación guardada

#### Scenario: Modo sin conexión
- **WHEN** se ejecuta con `--offline`
- **THEN** no se lanza Claude Code y se usan las observaciones guardadas
