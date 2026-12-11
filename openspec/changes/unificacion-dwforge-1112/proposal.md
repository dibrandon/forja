# Proposal

## Why

[HECHO] FORJA coordina por expedientes Markdown y ya dispone de control de cuota. DW Forge mantiene
la cola persistente y la recuperación de intentos en otro repositorio. La orden de Dirección del
11/12/2026 (§3, §6–§9) establece un único sistema mantenido y exige demostrarlo con una misión
representativa. [Auditoría A](coordination/A-AUDITORIA-COMPARATIVA.md) · [Orden](coordination/ORDEN-DIRECCION.md)

## What Changes

- [PROPUESTA] Añadir `forja mission` con una base SQLite por misión, dependencias, prioridades,
  ejecución local finita, paralelismo explícito, pausa, gestión de bloqueos y recuperación de intentos.
- [PROPUESTA] Ejecutar tareas `shell` y Codex por asignación expresa. Comprobar la cuota con Quota
  Monitor antes de cada lanzamiento Codex. Registrar evidencia, resultado y contadores observados.
  Claude participa por defecto desde una sesión abierta por el responsable y cierra su tarea manual.
- [PROPUESTA] Transferir referencias verificables entre tareas, producir un informe Markdown para
  Dirección y comprobar con relevos reales la recuperación de contexto y el consumo de recursos.
  SQLite rige el estado operativo. «Misión activa» conserva alcance, autorizaciones, decisiones y
  reservas. El informe se deriva de la base y se enlaza desde el handoff.
- [PROPUESTA] Registrar D-021, señalar D-001 como sustituida preservando su texto y actualizar
  el alcance y las guías de FORJA. Ensayar el corte y la vuelta a la versión estable.
- [PROPUESTA] Conservar los expedientes de DW Forge como antecedentes, con inventario para retirada
  manual. Quedan fuera del cambio la importación de estados históricos, la retirada de DW Forge,
  RP2, la programación residente, la red añadida por FORJA, los paneles, los servicios cloud,
  el enrutado inteligente y los motores de grafos externos. [Matriz A](coordination/A-MATRIZ-MIGRACION.md)
- [PROPUESTA] Posponer el índice FTS5 de I10G F3 a un experimento aislado tras medir los relevos.
  [NO VERIFICADO] La reducción sintética de bytes de I10G aún carece de equivalencia observada
  en tokens o cuota.
- [PROPUESTA] Requieren decisión de Dirección el lanzamiento automático de Claude (D-009/D-013),
  el destino de las vías de categoría 6 de A y la conservación o retirada del material histórico.
  [Matriz A](coordination/A-MATRIZ-MIGRACION.md)

## Capabilities

### New Capabilities

- `mission-execution` — registro, planificación y ejecución persistente y acotada de una misión.
- `mission-handoff` — evidencias, referencias vigentes entre tareas, validación e informe derivado.

### Modified Capabilities

Ninguna. La cola utiliza el contrato vigente de `quota-monitor`. El protocolo de adopción sigue
ofreciendo el relevo por archivos y el nuevo mecanismo operativo es opcional por misión.

## Impact

- Incorporación del grupo `mission` al lanzador existente y del paquete stdlib `forja/mission/`.
  La primera cualificación de subprocesos se hará en Windows. El estado operativo y los informes
  privados viven fuera del repositorio.
- El bloque B, reservado a Codex, contiene solo estos artefactos de planificación y su resultado.
  Los bloques C y sus reservas exactas figuran en [tasks.md](tasks.md). Claude coordina, revisa y
  materializa los commits. V valida el circuito completo y E compara los dos relevos, con cuotas
  y presupuesto explícitos. Las pruebas reales requieren la autorización de ejecución vigente.
