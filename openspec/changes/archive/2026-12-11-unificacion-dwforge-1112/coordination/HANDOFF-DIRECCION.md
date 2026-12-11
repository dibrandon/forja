# HANDOFF · Dirección · Unificación FORJA ← DW Forge (11/12/2026)

**Estado: IMPLEMENTADO Y VERIFICADO en local.** Rama `feat/unificacion-dwforge`, integrada en
`main` local con `--no-ff`. **Sin push** (no hay autorización de publicación). Rollback: tag
`pre-unificacion-20261211` → `02993fc`.

## Qué tienes ahora

FORJA es el único sistema. `forja mission` registra una misión, la descompone en tareas con
dependencias (los ciclos se rechazan), asigna Codex, shell o tareas manuales (Claude o persona),
consulta la cuota antes de cada lanzamiento de Codex y ejecuta en paralelo acotado. Además:

- reintenta con límite;
- se detiene ante bloqueos;
- pausa y reanuda;
- se recupera de un corte del runner;
- pasa el contexto entre agentes con referencias verificadas por SHA-256;
- emite el informe de la misión.

Todo es Python estándar y SQLite local fuera de Git, sin daemon y sin DW Forge. Guía:
`docs/MISSIONS.md`. Decisión: **D-021** (sustituye a D-001, que se conserva como antecedente).
AGENTS.md (reglas 8 y 10) se ha actualizado.

## Estado por categoría

| Categoría | Contenido |
| --- | --- |
| **Implementado y verificado** | Motor de misiones (C1–C8 y el fix de timeout); **193 pruebas OK** (había 63). V.1: los 16 puntos con adaptadores sintéticos. **V.2 real:** 7/7 tareas, 3 sesiones Codex reales (2 en paralelo real), la tarea manual de Claude, una pausa, la interrupción real del runner con recuperación, reintento tras fallo y validación final correcta. 13 de los 16 puntos demostrados en real ([V-RESULTADO](V-RESULTADO.md)). Rollback ensayado en un clon. |
| **Parcial** | P10 (insumo obsoleto): probado en tests, no en la ejecución real. P16 (sin DW Forge): guardia de código y laboratorio sin rutas de DW Forge, pero sin traza nativa de E/S (Procmon). P15: lo cierra este handoff. |
| **Pendiente** | E (I09/I10G): **inconclusa**. Hay una pareja válida (lectura completa: 467.218 tokens de entrada; handoff estructurado: 457.149) y la segunda quedó incompleta por el timeout de E3, que destapó un defecto ya corregido. Se mantiene el procedimiento vigente. La mejora de I10G queda implementada en el motor (handoff por referencias), pero **no se ha demostrado ahorro de cuota**. El índice local FTS5 queda pospuesto. |
| **Descartado** | LangGraph, Neo4j, GraphRAG, panel web o móvil, daemon. |
| **Requiere tu autorización** | (1) Retirar DW Forge: inventario e instrucciones manuales en [V-INVENTARIO-RETIRADA](V-INVENTARIO-RETIRADA.md); no se ha borrado nada. (2) Push y versión: `forja/__init__.py` dice `0.3.0` y la misión anterior hablaba de v0.4.0-rc.1, una discrepancia previa; propongo v0.5.0-rc.1. (3) Habilitar `claude -p` como ejecutor automático (hoy Claude solo participa como tarea manual, según D-009 y D-013). (4) Las capacidades de DW Forge de categoría 6 (Director/Ollama, panel móvil, continuidad de proyecto…), ver [A-MATRIZ-MIGRACION](A-MATRIZ-MIGRACION.md). (5) Repetir E (una pareja B/A) con cuota nueva. |

## Hallazgos que conviene conocer

- El `codex` del PATH es un shim npm. Los runbooks usan ahora el binario nativo del paquete.
- En la tarea manual, un criterio del kit de V.2 exigía otra cita que el brief no pedía. Claude
  dio el fondo por correcto y dejó la discrepancia registrada ([V2-EJECUCION](V2-EJECUCION.md)).
- En Windows PowerShell 5.1, el informe se lee con `Get-Content -Encoding UTF8`.

## Consumo observado

- **Claude:** cuota semanal del 14 % al 11 %; la reserva del 3 % no estuvo en riesgo.
- **Codex:** cuota semanal del 80 % al 59 %. 13 bloques `codex exec`: 40,3 M tokens de entrada
  (39,0 M en caché), 342 k de salida y 78 k de razonamiento. Más 6 sesiones lanzadas por el
  runner en V.2/E (en la base privada).
- Datos privados y registros: `D:\dev\forja-misiones\unificacion-dwforge-1112\` (fuera de Git).

## Siguiente paso recomendado

Usar `forja mission` en la próxima misión real de FORJA (no en RP2 hasta que esté estabilizado)
y repetir E entonces. Retirar DW Forge solo tras revisar el inventario.
