## Why

Orden de Dirección «FORJA v0.6.0 · Un sistema, una metodología, un ciclo de ingeniería»
(12/12/2026), dada tras el cierre de v0.5.1. Hoy cada proyecto mantiene dos sistemas de ingeniería:
FORJA (misiones, cola SQLite, coordinación, cuotas, handoffs) y OpenSpec (especificaciones,
propuestas, diseño, tareas, validación, sincronización y archivo), con dos protocolos de adopción,
dos juegos de skills y estados que se solapan: una tarea puede estar completada en SQLite y
pendiente en `tasks.md`, y el cierre de una misión exige rehacer a mano su resumen para archivarla.

Dirección decide que FORJA absorba OpenSpec: FORJA gobierna el ciclo completo (necesidad →
especificación → diseño → plan → ejecución → QA → integración → publicación → sincronización y
archivo → conocimiento). OpenSpec puede seguir como componente interno, pero deja de ser un
sistema que Dirección o los agentes operen por separado.

Comprobado al iniciar (12/12/2026 14:56–15:00): v0.5.1 publicado (`b6f69ca`, tag y release),
«Misión activa: Ninguna», sin reservas; OpenSpec 2.2.0 (MIT) instalado por npm global; `openspec
init --tools none` disponible. Hoja de ruta registrada en `docs/ROADMAP.md`.

## What Changes

- **Auditoría acotada (A)** de OpenSpec y FORJA con matriz de capacidades y acción por capacidad
  (conservar, integrar, encapsular, reutilizar, sustituir, eliminar por redundancia).
- **Modelo unificado (B)** del ciclo de ingeniería con proporcionalidad por alcance y riesgo, y
  separación entre especificación funcional, implementación y aceptación por QA.
- **Decisión tecnológica (C)** sobre la integración de OpenSpec (dependencia interna gestionada,
  encapsulado o nativo parcial), registrada en DECISIONS.
- **Interfaz única (D)**: FORJA gestiona las operaciones de especificación y cambio; el usuario no
  invoca OpenSpec ni lo instala por separado. Dependencia versionada y reproducible.
- **Autoridad única por tipo de información (E)**: SQLite rige el estado operativo; `tasks.md` se
  sincroniza de forma controlada desde la fuente autorizada, sin sobrescrituras silenciosas.
- **Adopción universal (F)** con «Implementa FORJA en este proyecto», una sola instalación central y
  skills subordinadas al flujo de FORJA.
- **Migración (G)** repetible, idempotente, verificable y recuperable para proyecto nuevo, proyecto
  con OpenSpec y proyecto con FORJA y OpenSpec; preparación de RP2 y CallejeroCAT sin modificarlos.
- **Simplificación documental (H)** y nueva decisión que sustituye «OpenSpec no se modifica ni se
  sustituye».
- **Validación integral (I)** con recorridos reales en copias aisladas y datos sintéticos.
- **Medición** del trabajo del motor, del coordinador, de los ejecutores, determinista, humano y
  de espera; corrección sencilla de la atribución del tiempo del coordinador si cabe.

## Capabilities

### New Capabilities

- `engineering-lifecycle`: ciclo de ingeniería gobernado por FORJA y su interfaz `forja change`.

### Modified Capabilities

- `forja-adoption`: adopción única con OpenSpec gestionado por FORJA y migración.
- `mission-execution`: vínculo entre cambio y misión, sincronización de tareas y medición del
  trabajo directo del coordinador (si se implementa).

## Fuera de alcance

v0.7.0 y todo lo de la orden §15 (Ollama, modelos locales, worker o director local, arquitectura de
DW Forge, paneles, servicios residentes, router, GraphRAG, Neo4j, LangGraph, investigaciones de
contexto). Sprint 4 de RP2. Cambios en proyectos reales (RP2, CallejeroCAT y demás): solo copias
aisladas y datos sintéticos. Telemetría avanzada. Un segundo motor de misiones.

## Responsables y reservas

Coordinador: Claude Code. Ejecutores: motor de FORJA (`shell`), Claude (`executor: claude`) y
Codex (`executor: codex`). El plan, las dependencias y los archivos de cada tarea viven en la base
de la misión `ingenieria-unificada` (`forja mission status`); las reservas por bloque, en «Misión
activa» de `handoffs/2026-12-12-ingenieria-unificada.md`.

## Impact

`forja/` (nuevo paquete de cambio y adopción; ajuste menor del motor si se mide el trabajo
directo), `tests/`, `templates/`, skills de agentes, `docs/` normativos, `openspec/specs/`,
`CHANGELOG.md`, versión `0.6.0`.
