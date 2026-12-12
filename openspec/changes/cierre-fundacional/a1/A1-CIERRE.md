# A1 · Cierre de la comprobación de independencia de DW Forge

Misión `cierre-fundacional`, 12/12/2026. Orden de Dirección §5. Motor en la rama
`feat/cierre-fundacional` (commits `9b224b7`, `d3107d0` y `ab4d65d`). Registros privados en
`D:\dev\forja-misiones\cierre-fundacional\a1*` (fuera de Git).

## Veredicto

**Independencia funcional demostrada con DW Forge parcialmente denegado a nivel de SO
(raíces, base de cola, lanzadores y worktrees ilegibles) y con los tres ejecutores reales. La
denegación integral y la traza nativa quedan pendientes de una sola intervención con
privilegios, que no se concedió.** No se observó ninguna dependencia activa ni
ningún defecto crítico. La liberación de FORJA no queda bloqueada (§5). La eliminación física
de DW Forge espera a la traza nativa (D-028).

## Qué se ejecutó

| Comprobación | Resultado | Evidencia |
| --- | --- | --- |
| DW Forge inaccesible por un mecanismo reversible y aislado | [HECHO] ACE Deny para el SID del usuario sobre la raíz `central-agentes-lab` y los tres worktrees `dw-forge-*` (`a1_deny_user.ps1`): heredable a archivos y no heredable sobre cada raíz. Las raíces, `.runtime/tasks.sqlite3` y `Abrir DW Forge.cmd` resultaron ilegibles. | `a1/workload.log`, 11:28 |
| Carga completa con DW Forge denegado, sin elevar | [HECHO] Suite: 235 pruebas OK, 3 omitidas. `forja quota status` con código 0: lanzó `/usage` de Claude y el `app-server` de Codex. Misión real con `drive`: shell, **Claude** (`claude -p`, suscripción `pro`, `success`) y **Codex** (`codex exec`, 54.670 tokens de entrada) completaron 3/3. Las salidas de `drive` y `status` dieron 0. | `a1/suite.txt`, `quota.txt`, `drive.txt`, `status.txt`, SQLite de `a1/workload` |
| Restauración | [HECHO] Tras las tres pasadas, 0 ACE Deny residuales en 87.978 elementos de DW Forge y acceso restablecido. Copia previa de ACL con `icacls /save`. | `a1/deny-user.log`, recorrido de ACL de las 11:31 |
| Inventario: repositorios, worktrees, bases, MCP, servicios, tareas, accesos, PATH, referencias | [HECHO] Bloque C2 (Codex): sin destinos MCP ni accesos, PATH o procesos que apunten a DW Forge. Servicios y tareas con visibilidad limitada sin elevar. | [retirada/INVENTARIO-FINAL.md](../retirada/INVENTARIO-FINAL.md) |
| Variables de entorno y ejecutables | [HECHO] Ninguna variable `FORJA_*`, `CLAUDE*` o `ANTHROPIC*` apunta a DW Forge. FORJA resuelve `claude.exe` y `codex.exe` desde sus instalaciones oficiales (extensión de VS Code y npm). | Preflight de la misión |
| Recorridos previos | [HECHO] A1-RUN3 (estabilización): hook de CPython en todos los Python del árbol, 19/19 arranques trazados y 0 accesos a DW Forge durante la misión. | [A1-EVIDENCIA](../../archive/2026-12-12-estabilizacion-v050/evidence/A1/A1-EVIDENCIA.md) |

## Límites, con su causa

1. **Denegación sin elevar incompleta.** Los subárboles `.runtime/reparto-bike-*` (copias de
   proyectos creadas por DW Forge) pertenecen a la cuenta `CodexSandboxOffline`. El usuario no
   puede escribir su DACL. La propagación de la herencia se interrumpe al encontrarlos, aunque
   `icacls` informe éxito en la raíz: cada raíz tardó unos 0,5 s con 86.079 elementos. En una
   muestra aleatoria de 300 archivos tomada antes de denegar, **139 quedaron ilegibles y 161
   legibles**: 74 en esas copias y 87 del propio usuario en zonas que la propagación no
   alcanzó. La denegación integral requiere administrador. Como administrador, el grupo
   Administradores tiene control total heredado sobre esos subárboles.
2. **Traza nativa (ETW) y árbol completo de E/S.** Requieren elevación.
3. **Tres pruebas de enlaces simbólicos** (`test_rejects_handoff_symlink_outside_project`,
   `test_rejects_actual_link_outside_task_scope` y `test_reported_obsolete_on_path_redirection`).
   Requieren el privilegio de enlaces simbólicos.
4. **Servicios y tareas programadas** de todo el sistema: inventario completo solo con elevación.

La solicitud UAC del 12/12 a las 11:0x se canceló («El usuario ha cancelado la operación»).
No se reintentó, para no interrumpir a Dirección. Al no ejecutarse, el script no aplicó ningún
cambio.

## Acción pendiente de Dirección: una sola intervención

En PowerShell, desde `D:\dev\forja`, con la sesión de Claude o Codex abierta para la carga:

```powershell
Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','D:\dev\forja\openspec\changes\cierre-fundacional\a1\a1_admin.ps1'
```

Al aceptar la UAC, `a1_admin.ps1` realiza, como administrador y solo durante la prueba:

- copia de ACL y denegación de todo el árbol, incluidos los subárboles de otros propietarios;
- inventario completo de servicios, tareas y claves Run;
- las tres pruebas de enlaces simbólicos;
- la traza WPR (`FileIO` y `GeneralProfile`).

Después espera la señal `workload.done`. La carga la lanza el agente **sin elevar**:
`bash openspec/changes/cierre-fundacional/a1/a1_workload.sh`. Al terminar, el script detiene la
traza, retira la denegación y comprueba que no queden ACE. Su plazo máximo es de 45 min y
restaura siempre, aunque falle. Para analizar `a1-trace.etl` sin elevar se usa
`tracerpt a1-trace.etl -o eventos.csv -of CSV`, buscando `central-agentes-lab` y `dw-forge`.

## Matriz de los 16 requisitos

[MATRIZ-VALIDACION.md](MATRIZ-VALIDACION.md).
