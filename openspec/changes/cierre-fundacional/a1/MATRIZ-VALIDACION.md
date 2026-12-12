# Matriz de los 16 requisitos de la unificación · actualización del cierre fundacional

Base: [matriz A3 de la estabilización](../../archive/2026-12-12-estabilizacion-v050/validation/MATRIZ-VALIDACION.md).
Solo se reescriben las filas con evidencia nueva del 12/12/2026; las demás conservan su estado y
evidencia anteriores.

**Saldo: 15 requisitos demostrados en ejecución real y 1 (el 16) parcial ampliado.** El 16
pasa de «pendiente integral» a demostrado con denegación de SO parcial y los tres ejecutores
reales. Quedan pendientes la denegación integral y la traza nativa, que requieren elevación.

| Nº y requisito | Estado | Evidencia nueva (12/12/2026) |
| --- | --- | --- |
| 1–3. Registrar, descomponer, dependencias | Ejecución real (sin cambio) | Misiones e2e, relay y a1 registradas y completadas con el motor de la rama de cierre. |
| 4. Asignar agentes | Ejecución real, **ampliada** | Claude pasa a ejecutor automático (`executor: claude`): tareas reales completadas en e2e, relay y a1. |
| 5. Controlar las cuotas | Ejecución real, **ampliada** | Admisión de Claude por Quota Monitor y suscripción verificada antes de lanzar. Un bloqueo por cuota no detiene las demás tareas (prueba `test_claude_quota_block_does_not_stop_shell_work`). |
| 6–12 | Ejecución real (sin cambio) | Timeout real de Claude con cierre del árbol y `effect_uncertain`, sin huérfanos (e2e C-SLOW). |
| 13. Transferir contexto entre Claude y Codex | Ejecución real, **ampliada** | Relevo real: Codex (en sandbox) asumió la coordinación por compare-and-swap (revisión 2 → 3) y abrió el ciclo que lanzó a Claude, que completó con el brief y el handoff. Sin intervención de Dirección. |
| 14–15 | Ejecución real (sin cambio) | `report` incluye progreso y ETA. |
| 16. Funcionar sin acceso al repositorio de DW Forge | **Parcial ampliado** | Raíz, `.runtime/tasks.sqlite3`, lanzadores y worktrees denegados por ACL de SO mientras la suite (235 OK), Quota Monitor (Claude y Codex) y una misión shell + Claude + Codex completaron 3/3. Muestra aleatoria: 139/300 archivos denegados; la propagación sin elevar no alcanza los subárboles de otro propietario. Pendiente: `a1_admin.ps1` (denegación integral, traza WPR y enlaces simbólicos). [A1-CIERRE](A1-CIERRE.md) |
