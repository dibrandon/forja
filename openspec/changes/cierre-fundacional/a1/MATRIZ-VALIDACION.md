# Matriz de los 16 requisitos de la unificación · actualización del cierre fundacional

Base: [matriz A3 de la estabilización](../../archive/2026-12-12-estabilizacion-v050/validation/MATRIZ-VALIDACION.md).
Solo se reescriben las filas con evidencia nueva del 12/12/2026; las demás conservan su estado y
evidencia anteriores.

**Saldo: 16 de 16 requisitos demostrados en ejecución real.** El 16 se demuestra con traza
nativa ETW del árbol completo y DW Forge denegado por ACL de SO (pasada elevada del 12/12,
12:05–12:09). Queda abierta una incidencia operativa ajena a los requisitos: la restauración
de permisos de los objetos de otro propietario está pendiente de una UAC
([A1-CIERRE](A1-CIERRE.md)).

| Nº y requisito | Estado | Evidencia nueva (12/12/2026) |
| --- | --- | --- |
| 1–3. Registrar, descomponer, dependencias | Ejecución real (sin cambio) | Misiones e2e, relay y a1 registradas y completadas con el motor de la rama de cierre. |
| 4. Asignar agentes | Ejecución real, **ampliada** | Claude pasa a ejecutor automático (`executor: claude`): tareas reales completadas en e2e, relay y a1. |
| 5. Controlar las cuotas | Ejecución real, **ampliada** | Admisión de Claude por Quota Monitor y suscripción verificada antes de lanzar. Un bloqueo por cuota no detiene las demás tareas (prueba `test_claude_quota_block_does_not_stop_shell_work`). |
| 6–12 | Ejecución real (sin cambio) | Timeout real de Claude con cierre del árbol y `effect_uncertain`, sin huérfanos (e2e C-SLOW). |
| 13. Transferir contexto entre Claude y Codex | Ejecución real, **ampliada** | Relevo real: Codex (en sandbox) asumió la coordinación por compare-and-swap (revisión 2 → 3) y abrió el ciclo que lanzó a Claude, que completó con el brief y el handoff. Sin intervención de Dirección. |
| 14–15 | Ejecución real (sin cambio) | `report` incluye progreso y ETA. |
| 16. Funcionar sin acceso al repositorio de DW Forge | **Ejecución real** | Traza WPR de 40,9 M de eventos y 2.738 procesos: 0 accesos a DW Forge desde FORJA, `claude -p` y `codex exec`, con DW Forge denegado y la carga completa en verde. Enlaces simbólicos 3/3. Servicios, tareas y claves Run sin coincidencias. [A1-CIERRE](A1-CIERRE.md) |
