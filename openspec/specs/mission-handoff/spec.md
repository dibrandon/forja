# mission-handoff Specification

## Purpose

Transferir contexto operativo verificable entre tareas y generar un informe para Dirección
con procedencia, validación y observaciones de consumo.

## Requirements

### Requirement: Evidencia vinculada al intento

FORJA SHALL vincular las salidas declaradas a su intento, tipo, ruta dentro del ámbito, SHA-256,
SHA base y autoridad. Completar una tarea exige comprobar las salidas requeridas.

#### Scenario: Archivo de salida válido

- **WHEN** un intento termina correctamente y existen las salidas declaradas en rutas permitidas
- **THEN** la tarea completa con una referencia por salida y cada hash coincide con el archivo registrado

#### Scenario: Salida ausente o fuera del ámbito

- **WHEN** falta una salida requerida o su ruta resuelve fuera del ámbito
- **THEN** la tarea no se registra como completada y se indica qué evidencia incumple el contrato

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

### Requirement: Registro de uso observado

FORJA SHALL guardar por intento Codex la captura JSON acotada y los contadores de uso
observados que pueda interpretar, con procedencia y valores desconocidos explícitos.

#### Scenario: Contadores completos de Codex

- **WHEN** la captura incluye contadores de entrada, entrada cacheada y salida con semántica conocida
- **THEN** se registran los tres con su origen y se identifica la caché como parte de la entrada
- **AND** el razonamiento se registra si el cliente lo informa

#### Scenario: Captura parcial o ausente

- **WHEN** un contador falta o no puede interpretarse a partir de la captura
- **THEN** figura como desconocido y no se deduce cuota, coste ni un valor de cero

### Requirement: Validación independiente del resultado

Un plan con criterio de verificación explícito SHALL poder registrar una tarea verificadora
dependiente que consuma las evidencias del productor y aporte el resultado de sus propias
comprobaciones.

#### Scenario: Evidencia íntegra con resultado incorrecto

- **WHEN** el productor entrega una salida con hash válido que incumple los criterios del verificador
- **THEN** la prueba del verificador falla y queda auditable junto a la evidencia original
- **AND** una tarea final que depende del verificador no se admite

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
