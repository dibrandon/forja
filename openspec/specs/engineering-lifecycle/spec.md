# engineering-lifecycle Specification

## Purpose

Gobernar con FORJA el ciclo completo de ingeniería de un proyecto, de la necesidad al archivo y
el conocimiento, con una interfaz única (`forja`), OpenSpec como componente interno fijado,
proporcionalidad en tres niveles y una sola autoridad para el avance de las tareas.

## Requirements

### Requirement: Sistema único de ingeniería
FORJA SHALL ser el único sistema de ingeniería que Dirección y los agentes operan en un proyecto
adoptado, desde la necesidad hasta el archivo y el conocimiento. OpenSpec MAY usarse como
componente interno, pero MUST NOT requerir que el usuario lo invoque, instale, configure o
actualice por separado.

#### Scenario: Operación de especificaciones
- **WHEN** un agente crea, consulta, valida, sincroniza o archiva un cambio
- **THEN** usa `forja change …` y FORJA invoca internamente la versión fijada de OpenSpec

#### Scenario: OpenSpec no instalado
- **WHEN** no hay una instalación compatible de la versión fijada de OpenSpec
- **THEN** `forja change` falla sin ejecutar nada e indica `forja setup`, que instala la versión del lockfile de FORJA

### Requirement: Dependencia interna fijada y reproducible
FORJA SHALL fijar la versión exacta de OpenSpec con un lockfile versionado, instalarla con
`forja setup` en su directorio de datos sin modificar configuraciones globales y ejecutarla con
`node` y la ruta absoluta del paquete, sin shims de shell. El adaptador MUST desactivar la
telemetría y la comprobación de actualizaciones y cerrar stdin.

#### Scenario: Versión global distinta
- **WHEN** la única instalación de OpenSpec encontrada declara otra versión
- **THEN** FORJA no la usa y lo informa

#### Scenario: Comprobación sin escrituras
- **WHEN** se ejecuta `forja setup --check`
- **THEN** informa de Node, de la versión fijada y de la instalación resuelta sin instalar nada

### Requirement: Proporcionalidad del ciclo
FORJA SHALL aplicar tres niveles: directo (sin cambio ni cola), cambio (propuesta, deltas si
cambia el comportamiento y `tasks.md`, sin cola) y misión (además diseño y cola). La
especificación funcional, la implementación y la aceptación por QA MUST seguir separadas.

#### Scenario: Corrección sencilla
- **WHEN** la tarea es una corrección acotada que no cambia comportamiento especificado
- **THEN** basta una rama, la prueba y el commit, sin cambio ni misión

#### Scenario: Aceptación por QA
- **WHEN** un cambio queda implementado y validado por los agentes
- **THEN** no se registra como aceptado por QA sin la evidencia o la decisión de QA

### Requirement: Autoridad única del avance de las tareas
El estado de una casilla de `tasks.md` enlazada con `(forja: ID[, ID…])` SHALL derivarse de
SQLite; una casilla sin enlace SHALL regirse por `tasks.md`. `forja change sync` MUST marcar las
casillas cuyas tareas estén completadas, MUST NOT desmarcar ni sobrescribir sin informar, y MUST
tratar como conflicto una casilla marcada cuyas tareas no estén completadas.

#### Scenario: Tarea completada en la cola
- **WHEN** todas las tareas enlazadas con una casilla están completadas y se ejecuta `sync --write`
- **THEN** la casilla queda marcada y el resto del archivo no cambia

#### Scenario: Casilla marcada a mano
- **WHEN** una casilla enlazada está marcada y alguna de sus tareas no está completada
- **THEN** `sync` informa el conflicto con código 2 y no modifica esa casilla

#### Scenario: Enlace a una tarea inexistente
- **WHEN** una casilla enlaza un ID que no existe en la misión
- **THEN** `sync` falla y no escribe nada

### Requirement: Generación del plan desde el cambio
`forja change plan` SHALL generar un lote de tareas para `forja mission add` a partir de las
casillas sin enlace de `tasks.md` y, con `--write`, enlazarlas. Repetirlo MUST NOT duplicar tareas.

#### Scenario: Plan de un cambio nuevo
- **WHEN** se ejecuta `plan` sobre un cambio con casillas sin enlace
- **THEN** se obtiene un lote válido con un ID por casilla y, con `--write`, cada casilla termina con su enlace

### Requirement: Archivo condicionado
`forja change archive` SHALL archivar solo cuando la validación estricta pasa, las tareas
enlazadas están completadas, `tasks.md` está sincronizado y no quedan casillas abiertas; MUST
NOT ofrecer omitir la validación.

#### Scenario: Misión terminada
- **WHEN** la misión del cambio está completada y su proyección sincronizada
- **THEN** el cambio se archiva y sus deltas se fusionan en las specs sin reconstruir documentación a mano

#### Scenario: Tareas abiertas
- **WHEN** alguna tarea enlazada no está completada
- **THEN** el archivo se rechaza e indica qué tareas faltan
