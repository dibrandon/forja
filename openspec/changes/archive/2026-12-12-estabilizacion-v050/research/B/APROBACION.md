# REV-B · Aprobación de correcciones (Claude Code, tarea manual, 11/12/2026 23:10)

Revisé `RESULT.md` y la reproducción (`repro/repro_mission.py`, 8 casos, salida 0, cada defecto
observado). Criterio: corregir solo defectos reproducidos y con fix mínimo.

| ID | Decisión | Condición |
| --- | --- | --- |
| FIX-01 | **APROBADO** | Regresión que reproduzca la lectura lenta y verifique que no hay doble ejecución. |
| FIX-02 | **APROBADO** | Revalidar antes del inicio y tras recoger salidas; bloqueo `evidence` con motivo. |
| FIX-03 | **APROBADO** | Documentar en `docs/MISSIONS.md` el cambio del código de ciclo (1 → 2) en ese caso. |
| FIX-04 | **APROBADO** | Espera acotada; sin regresión del fix de timeout `118658d`. |
| FIX-05 | **APROBADO** | Validar `quota_policy` antes de persistir. |
| FIX-06 | **APROBADO** | Rechazar el ID `all` en tareas nuevas; documentarlo. |
| FIX-A2KIT | **APROBADO** | La ejecución real A2-RUN2 falló en el propio kit: `a2_run.py` → «Inicialización: salida 2, se esperaba 0». No se probó nada del motor. Corrige el kit (no los criterios de los 7 puntos) y verifica que se ejecuta de extremo a extremo con la CLI de la rama. |
| FIX-A1TRIP | **APROBADO** | AppContainer/LPAC no arrancan sin admin (WinError 87 y 2): queda como **limitación documentada**, sin ocultarla. Añade a `a1_run.py` un escenario `denied`: el árbol Python de FORJA bajo un hook de auditoría que **deniega** (lanza `PermissionError`) cualquier acceso a rutas de DW Forge (`central-agentes-lab`, `worktrees\dw-forge-*`). La misión debe completar con 0 denegaciones. El veredicto debe decir exactamente qué demuestra (independencia de los procesos Python de FORJA, con DW Forge inaccesible para ellos) y qué no (aislamiento a nivel de SO y E/S nativa de `codex.exe`). No cambies el veredicto global para que dé PASS por definición: separa «independencia funcional demostrada» de «aislamiento de SO no demostrado». |

Las nuevas ejecuciones reales (A1-RUN3, A2-RUN3) se registran en la base tras I-BFIX2.
