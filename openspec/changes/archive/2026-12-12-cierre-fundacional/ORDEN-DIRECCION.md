# Orden definitiva de Dirección · cierre fundacional, publicación y liberación operativa

Registro fiel de la orden del 12/12/2026 (Dirección: Alejandro; coordinador inicial: Claude Code;
versión objetivo v0.5.0 estable; base `9684326`) y de su adenda sobre el ETA de misiones, recibida
el mismo día durante la misión. Se transcriben literalmente las decisiones y los límites; el resto
se resume por secciones. El original lo conserva Dirección.

## Decisiones y autorizaciones (§2, literal)

| Decisión | Resolución |
|---|---|
| Utilización real de FORJA | AUTORIZADA |
| Utilización en RP2 Sprint 4 | AUTORIZADA |
| Utilización en cualquier proyecto donde Dirección invoque FORJA | AUTORIZADA |
| Pilotos adicionales como requisito de adopción | ELIMINADOS |
| Ejecución de misiones completas | AUTORIZADA |
| Coordinación por Claude | AUTORIZADA |
| Coordinación por Codex | AUTORIZADA |
| Relevo automático entre agentes | AUTORIZADO DENTRO DE LOS PERMISOS DE LA MISIÓN |
| Ejecución automática de Claude | IMPLEMENTACIÓN AUTORIZADA |
| Ejecución automática de Codex | AUTORIZADA |
| Validación A1 con herramientas administrativas | AUTORIZADA CON PRIVILEGIOS LIMITADOS |
| Preparación de la retirada de DW Forge | AUTORIZADA |
| Eliminación definitiva de DW Forge | RESERVADA A DIRECCIÓN |
| Publicación de FORJA | AUTORIZADA |
| Publicación de v0.5.0 estable | AUTORIZADA SI SUPERA LOS CONTROLES TÉCNICOS |
| Flexibilización de políticas de cuota | AUTORIZADA |
| Ejecución desatendida | AUTORIZADA DENTRO DEL ALCANCE DE CADA MISIÓN |
| Operaciones de producción | AUTORIZADAS CUANDO LA MISIÓN LAS CONTEMPLE |
| Corrección autónoma de defectos | AUTORIZADA DENTRO DEL ALCANCE DE CADA MISIÓN |
| Repetición de experimentos de contexto | POSPUESTA INDEFINIDAMENTE COMO REQUISITO DE CIERRE |
| Nuevas investigaciones arquitectónicas | NO NECESARIAS PARA FINALIZAR FORJA |
| Desarrollo de funcionalidades adicionales | BACKLOG |

## Publicación autorizada (§15, literal)

Integración en `main`; push al repositorio oficial de FORJA; creación del tag `v0.5.0`;
publicación del tag; creación de la release en GitHub. Antes de publicar: verificar identidad y
destino remoto; ejecutar las pruebas pertinentes fuera del sandbox; OpenSpec estricto; revisar los
archivos publicados; excluir credenciales, datos privados y registros sensibles; comprobar la
coherencia de la versión; documentar limitaciones conocidas; verificar el procedimiento de
recuperación. Solo bloquean la publicación los defectos críticos que comprometan seriamente
integridad, seguridad, ejecución o recuperación. No declarar operativa una capacidad que no
funcione.

## Resumen por secciones

- **§1, §3, §23.** Fin de la construcción fundacional: FORJA trabaja; los problemas reales se
  registran, se corrigen y se convierten en conocimiento. No confundir prudencia con inmovilismo
  ni autonomía con eliminación de controles técnicos.
- **§4, §17.** Auditar restricciones (AGENTS, CLAUDE, DECISIONS, COLLABORATION, MISSIONS,
  GIT-WORKFLOW, QUOTA-MONITOR, plantillas, OpenSpec, políticas y configuraciones) y clasificarlas:
  control técnico o de seguridad o económico (conservar); temporal, de piloto o autorización
  redundante (eliminar); operativa excesiva (flexibilizar); histórica sustituida (actualizar);
  limitación del proveedor (documentar y respetar). Entregar inventario. Simplificar sin
  refactorización general.
- **§5.** Cerrar A1: traza nativa de archivos y árbol de procesos, dependencias, configuraciones,
  bases, variables, ejecutables, servicios, referencias, ejecución con DW Forge inaccesible por un
  mecanismo reversible y aislado, incluidos Claude, Codex y auxiliares; Procmon o equivalente; las
  tres pruebas de enlaces simbólicos omitidas. Elevación solo para las operaciones concretas; si
  hace falta UAC, agrupar los comandos. Una limitación residual no bloquea la liberación salvo
  evidencia de dependencia activa o defecto crítico; la retirada física sí espera a la evidencia.
- **§6.** FORJA es el único sistema autorizado. Completar el inventario de DW Forge, clasificar
  cada capacidad (migrada, sustituida, integrada, descartada, conocimiento, backlog) y preparar el
  procedimiento definitivo de retirada (respaldar, conservar, desvincular, eliminar, orden,
  comprobaciones, recuperación). No borrar nada: Dirección elimina.
- **§7.** Implementar Claude como ejecutor automático con `claude -p` u otro mecanismo oficial,
  integrado con Quota Monitor, motor, SQLite, handoffs, evidencias, reintentos, recuperación e
  informes, sin segundo motor. Verificar facturación y uso de la suscripción antes de gastar. Sin
  APIs de pago ni servicios nuevos. Sin `--dangerously-skip-permissions` ni equivalentes. Prevenir
  recursión, delegación circular, duplicados, ejecuciones incompatibles, consumo descontrolado,
  pérdida de autoridad y procesos huérfanos. Las limitaciones del proveedor se documentan sin
  eludirlas y no impiden liberar el resto.
- **§8.** Claude y Codex pueden coordinar y ejecutar; relevo registrado y verificable; una única
  autoridad de coordinación por misión; revisar D-009 y D-013. Sin router complejo.
- **§9.** Políticas de recursos por misión (prioridad, presupuesto, reservas de QA y de Dirección,
  ventanas, renovación, pendientes, relevo): ejecutar, esperar, continuar al renovarse, cambiar de
  agente si conviene y está autorizado, seguir con otras tareas, preservar reservas e informar.
  Configurable, sencilla, explícita y verificable; sin predicción compleja.
- **§10.** I09 e I10G cerradas con sus resultados (utilidad operativa de la recuperación
  estructurada y de los handoffs; sin reducción consistente de tokens demostrada; la última
  evaluación válida midió más entrada con handoff estructurado). Mejoras al backlog.
- **§11–§14.** Liberación operativa inmediata: la invocación de FORJA por Dirección autoriza usarlo
  dentro del encargo, sin pilotos por proyecto. RP2 Sprint 4 autorizado como trabajo real cuando
  Dirección ordene su inicio y Producto cierre sus definiciones. Ejecución desatendida dentro del
  alcance; producción solo cuando la misión lo contemple, con proyecto, destino y alcance, sin
  confirmaciones repetitivas y conservando validaciones, rollback y verificación posterior.
- **§16.** Backlog: Director avanzado, Ollama, worker local, paneles, FTS5, búsqueda semántica,
  grafos, GraphRAG, Neo4j, LangGraph, nuevos motores, router, servicios residentes, analítica,
  predicción de cuotas, telemetría compleja, experimentación de contexto.
- **§18.** Controles que se mantienen: Git, pruebas, OpenSpec cuando corresponda, persistencia,
  trazabilidad, evidencias, dependencias, prevención de duplicados, aislamiento entre proyectos,
  credenciales, costes, permisos, recuperación, reintentos controlados, rollback, integridad,
  reservas y autoridad única de coordinación.
- **§19–§22.** Consultar cuotas, no delegar por obligación, usar herramientas deterministas,
  reutilizar evidencias. Bloques A–H reordenables. Definición de terminado en 16 puntos e informe
  final que separa implementado, verificado, operativo, limitado, pendiente y descartado, sin pedir
  otra misión de estabilización.

## Adenda · ETA de misiones (12/12/2026)

Autorizada una estimación sencilla del tiempo de finalización con los datos que FORJA ya registra:
duración de pendientes e histórico comparable, dependencias y camino crítico, paralelismo,
agentes, cuotas y renovaciones, bloqueos e intervenciones humanas. Mostrar en `forja mission
status` y en los informes: progreso, transcurrido, trabajo efectivo, trabajo restante, espera
estimada, ETA, confianza y motivos; preferentemente como intervalo; «no disponible» si faltan
datos; recalculado con cada cambio de estado. Determinista, sin llamadas a modelos, sin servicios
ni dependencias nuevas, proporcionado y sin retrasar la liberación.
