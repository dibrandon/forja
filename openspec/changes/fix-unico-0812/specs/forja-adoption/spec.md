# Spec Delta

## MODIFIED Requirements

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
- **THEN** el otro agente no toma ese bloque hasta que conste una liberación o transferencia explícita registrada tras verificar que no hay trabajo concurrente; conserva los cambios sin confirmar y avanza con otros bloques desbloqueados

## ADDED Requirements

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
