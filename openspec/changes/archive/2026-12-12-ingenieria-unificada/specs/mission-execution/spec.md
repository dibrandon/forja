## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: Clasificación del trabajo

`status` y `report` SHALL desglosar el trabajo efectivo por clase: motor (`shell`), ejecutores
automáticos (`claude`, `codex`), coordinador directo (manual con agente `claude` o `codex`),
intervención humana (agente `manual`) y espera por cuota. Una tarea manual de un agente MUST NOT
presentarse como intervención humana.

#### Scenario: Tarea manual del coordinador pendiente

- **WHEN** queda pendiente una tarea manual con agente `claude`
- **THEN** el ETA la menciona como trabajo directo del coordinador, no como intervención humana
