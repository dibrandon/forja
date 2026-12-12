# Hoja de ruta de FORJA

Fuente canónica de la hoja de ruta (comunicación de Dirección del 12/12/2026). Orienta las
decisiones técnicas de Claude Code y Codex. **No autoriza por sí misma el desarrollo de ninguna
versión**: cada misión necesita su orden. Las decisiones aprobadas viven en
[DECISIONS.md](DECISIONS.md) y las funcionalidades pendientes en [BACKLOG.md](BACKLOG.md). Las
versiones futuras pueden cambiar por decisión de Dirección.

> Construimos cada versión pensando en la siguiente, pero sin construir la siguiente antes de
> tiempo.

| Versión | Nombre | Estado |
| --- | --- | --- |
| v0.5.0 | Motor de ingeniería multiagente | Publicada |
| v0.5.1 | Unificación definitiva | Publicada |
| v0.6.0 | Ingeniería unificada | Publicada ([notas](RELEASE-v0.6.0.md)) |
| v0.7.0 | Inteligencia híbrida | Prevista, **no autorizada** |

## v0.5.0 · Motor de ingeniería multiagente

Motor de misiones, ejecución automática de Claude y Codex, coordinación bidireccional, gestión de
cuotas, dependencias y paralelismo, recuperación, evidencias y ETA.

## v0.5.1 · Unificación definitiva

Retirada definitiva de DW Forge, reparación del incidente A1, preservación del código, el
conocimiento y las evidencias históricas, eliminación de dependencias e integraciones obsoletas.
FORJA queda como único sistema de orquestación.

## v0.6.0 · Ingeniería unificada

Absorción de OpenSpec: especificaciones, diseño, planificación, ejecución, QA, validación,
sincronización y archivo, conocimiento acumulado.

Objetivo: una metodología, una interfaz, una adopción y un ciclo de ingeniería por proyecto.

## v0.7.0 · Inteligencia híbrida

Evolución prevista, todavía no autorizada para desarrollo: Claude, Codex, Ollama, modelos locales,
herramientas deterministas, gestión de recursos locales, validación y escalado entre ejecutores.

Antes de implementar capacidades locales, recuperar y evaluar el trabajo histórico preservado de
DW Forge ([DW-FORGE-ARCHIVO](knowledge/DW-FORGE-ARCHIVO.md)). No partir de cero cuando existan
componentes reutilizables.

## Directrices transversales

Durante el desarrollo de una versión:

- No implementar funcionalidades de versiones posteriores.
- No tomar decisiones que dificulten innecesariamente su incorporación futura.
- Mantener interfaces extensibles cuando exista una necesidad futura identificada, sin
  abstracciones especulativas ni complejidad prematura.
- Reutilizar código y conocimiento existentes antes de reconstruir capacidades.
- Si el trabajo actual resuelve de forma natural algo previsto para una versión posterior,
  aprovecharlo y documentarlo, siempre que no amplíe significativamente alcance, consumo o riesgo.
- Si una tarea actual dejará de ser necesaria por una evolución posterior, valorar si puede
  omitirse sin comprometer los objetivos de la versión vigente.
- Registrar oportunidades, dependencias y decisiones relevantes para las versiones siguientes
  (sección de abajo, sin duplicar DECISIONS ni BACKLOG).

## Notas para versiones siguientes

Oportunidades y dependencias detectadas durante una misión que afectan a una versión posterior.
Una línea por nota, con su origen; el detalle se enlaza.

- v0.7.0 · La medición por clase (D-035) distingue ya motor, ejecutores automáticos, coordinador,
  persona y espera de cuota: es la base para comparar ejecutores locales sin telemetría nueva
  (misión `ingenieria-unificada`).
- v0.7.0 · Un ejecutor local encajaría como un `executor` más de la cola (como `shell`, `claude` y
  `codex`), con su admisión de recursos equivalente a `quota_policy`; no hace falta otro motor.
- v0.7.0 · Una tarea del ejecutor Claude solo lee bajo su `cwd` (DEF-11): un ejecutor local que
  trabaje sobre todo el repositorio reservará también la raíz salvo que se resuelva antes.
