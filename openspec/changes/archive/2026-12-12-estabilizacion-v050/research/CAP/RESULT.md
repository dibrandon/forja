# Resultado CAP

**Estado** COMPLETADO para la investigación. La suite general no quedó en verde en el perímetro de escritura de CAP.

**Base SHA** `31efd084ac1e4535f814c4f5b96b59c027c545b7`. HEAD observado durante el contraste `15b5ed7a0406e5b4ec69b365c00af0454d774efa`, con el mismo árbol de `forja/mission` que la base. DW Forge comprobado en `088d77b89808a763be3d874a330ff079ef1e2c00`.

## Archivos creados

- `openspec/changes/estabilizacion-v050/research/CAP/CAPACIDADES.md`
- `openspec/changes/estabilizacion-v050/research/CAP/INVENTARIO-RETIRADA-ACTUALIZADO.md`
- `openspec/changes/estabilizacion-v050/research/CAP/RESULT.md`

## Qué se hizo

- [HECHO] Se revisaron las 47 filas de la matriz y se documentaron el problema, la evidencia de uso, la alternativa FORJA, el valor de recuperar, el coste y la prioridad de las capacidades pendientes, parciales o sustituidas. Se comprobó el SHA-256 de P0 contra la referencia recibida.
- [HECHO] Se contrastaron seis SQLite de DW Forge mediante esquema y recuentos en `mode=ro`, sin payloads, con tamaño, mtime y estado de sidecars iguales tras la consulta. Git de solo lectura confirmó los worktrees y ambas refs privadas de `task-toolkit`. El inventario incorpora los recuentos de tareas y servicios de A1-RUN2 y conserva las limitaciones de ese ensayo.
- [PROPUESTA] Conservar y conciliar los expedientes de `task-toolkit` y reforzar los relevos con herramientas vigentes. Priorizar una recuperación funcional solo si se mide una necesidad operativa. Los costes son rangos estimados en días-persona, sin presupuesto ni autorización de implementación.

## Pruebas y comprobaciones ejecutadas

| Comando o comprobación | Resultado |
| --- | --- |
| `git --git-dir=… rev-parse HEAD`, `ls-tree`, `worktree list --porcelain`, `show-ref --verify refs/heads/forge-work` | [HECHO] Bases, árboles, inventario de worktrees y refs comprobados. `git status` desde CAP no pudo cambiar al directorio raíz, por lo que la limpieza completa del árbol queda [NO VERIFICADO]. |
| `Get-FileHash -Algorithm SHA256` sobre P0 | [HECHO] Coincidencia exacta con la referencia del encargo. |
| SQLite `file:…?mode=ro`, `PRAGMA query_only=ON`, agregado `COUNT(*)` por estado | [HECHO] Seis bases abiertas; recuentos y controles de metadatos en el inventario. La ruta de la base oficial del launcher sigue ausente. |
| `Get-Process`, `schtasks /query /fo csv /v`, `Get-Service` | [HECHO] Cero coincidencias directas de proceso con el filtro consultado. El Programador devolvió código 1 («La dirección de red no es válida») y el Administrador de control de servicios no se pudo abrir. Se cita la consulta válida de A1-RUN2 con su alcance. |
| Comprobación documental con Python | [HECHO] Cobertura exacta de las 47 filas, columnas consistentes y siete enlaces relativos resueltos. |
| `openspec.cmd validate --all --strict` | [HECHO] 6 válidos, 0 fallos. |
| `python -X utf8 -B -m unittest -q tests.test_a1_trace tests.test_model` | [HECHO] 22 pruebas OK. El primer intento dirigido usó por error `tests.test_quota_model`, módulo inexistente. Se corrigió el nombre y se repitió la selección completa. |
| `python -X utf8 -B -m unittest discover -s <worktree>/tests -t <worktree>` | [HECHO] 206 pruebas, 6 fallos, 103 errores y 1 omitida. La raíz temporal autorizada está dentro de Git y el motor rechaza SQLite de misión allí. También se observaron fallos de importación en subprocesos lanzados desde CAP y timeouts de subprocesos. La ejecución no acredita una regresión del motor. El integrador debe validar la suite general con temporales fuera del árbol. |

## Límites

[NO VERIFICADO] Consumidores vivos indirectos, revisión semántica del Director, uso remoto en móvil físico, equivalencia recibo–ref y demanda productiva del worker. A1-RUN2 sigue no concluyente. A2-RUN se detuvo durante la inicialización de la base temporal, antes de ejercer sus criterios. El dato de cuota procede del preflight P0 en la hora que indica su informe. Una consulta en vivo de Quota Monitor puede iniciar clientes y escribir cachés fuera de CAP (`forja/quota/service.py:22–47,94–125` @ `31efd08`).

## Requiere decisión de Dirección

Autorizar la retirada cuando se cierren las comprobaciones pendientes, designar custodio y confirmar la retención de cada expediente. Decidir por separado cualquier piloto de modelos locales, panel o recuperación de historial con un caso de uso y operador identificados.

## Mensaje de commit propuesto

```text
docs(estabilizacion): assess legacy DW Forge capabilities

Context: Review the 47 capabilities and the DW Forge retirement inventory for section 10.
Changes: Document recovery priorities, cost ranges, and the refreshed custody inventory.
Validation: OpenSpec 6/6, 22 focused tests passed, and read-only Git and SQLite checks.
Notes: Full suite requires integration validation outside the CAP write scope. Retirement remains a Direction decision.
```

**Siguiente paso** Integración documental por el coordinador, repetición de la suite y conciliación con Dirección antes de retirar dependencias o expedientes.
