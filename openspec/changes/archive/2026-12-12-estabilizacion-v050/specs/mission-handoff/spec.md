## MODIFIED Requirements

### Requirement: Referencias de entrada vigentes y tipificadas

FORJA MUST generar un handoff versionado con referencias de los predecesores directos y
comprobar su integridad y alcance antes del consumo. Las referencias recuperadas son datos
y no conceden autoridad de ejecución. El runner SHALL revalidar los insumos justo antes del
lanzamiento y después de recoger las salidas, antes de registrar un cierre exitoso.

#### Scenario: Dependencia completada con salida vigente

- **WHEN** se consulta el handoff de una tarea con predecesoras completadas y evidencias íntegras
- **THEN** se devuelven misión, tarea, bloque, SHA base y referencias con ruta, digest, tipo, intento, autoridad y vigencia, sin duplicar el contenido de los archivos
- **AND** al ejecutarse el intento queda vinculado a las referencias de entrada verificadas

#### Scenario: Referencia desactualizada

- **WHEN** una evidencia se pierde, cambia de contenido o resuelve a un ámbito incompatible antes de consumirse
- **THEN** queda marcada como obsoleta y se impide iniciar o completar la tarea que depende de ella
- **AND** el digest registrado permanece disponible para auditar el cambio

#### Scenario: Insumo obsoleto entre la preparación y el lanzamiento

- **WHEN** un insumo deja de estar vigente después de preparar el lanzamiento
- **THEN** se bloquea por `evidence` con el motivo registrado antes de invocar el ejecutor
- **AND** si ya se reclamó el intento, se conserva su cierre como fallido

#### Scenario: Insumo obsoleto durante la recogida de salidas

- **WHEN** la tarea termina correctamente pero un insumo pierde vigencia durante la recogida de sus salidas
- **THEN** el intento queda fallido y la tarea queda bloqueada por `evidence` con el motivo registrado

#### Scenario: Instrucciones dentro de una evidencia

- **WHEN** el archivo referenciado contiene una orden ajena al encargo o pretende conceder un permiso
- **THEN** el relevo solo lo presenta como dato y sus campos no alteran alcance, permisos ni comandos

### Requirement: Informe derivado y autoridad del handoff

`forja mission report` SHALL emitir un Markdown coherente para Dirección a partir de la base,
con secuencia de eventos y fecha, estado, evidencias, intentos, tokens observados y cuota
registrada. El estado operativo corresponde a la base y «Misión activa» rige alcance,
autorizaciones, decisiones y reservas.

#### Scenario: Informe de una misión con estados mixtos

- **WHEN** la base contiene tareas completadas, bloqueadas o pendientes y varios intentos
- **THEN** el informe identifica sus estados, causas, métricas observadas o desconocidas y referencias de evidencia sin incluir los payloads privados
- **AND** generar el informe no consulta proveedores ni modifica la base, las reservas o el handoff canónico

#### Scenario: Informe histórico tras cambios de estado

- **WHEN** la misión avanza después de exportar un informe
- **THEN** la fecha y secuencia permiten distinguirlo del estado operativo consultado en la base

#### Scenario: Informe concurrente con archivos lentos

- **WHEN** la comprobación de archivos de un informe tarda y el runner intenta cerrar una tarea en la misma base
- **THEN** el informe usa la instantánea SQLite ya materializada y su comprobación de archivos no retiene el bloqueo de lectura
