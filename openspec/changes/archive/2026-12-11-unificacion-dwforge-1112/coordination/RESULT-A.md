# Resultado A

Estado: PARCIAL

Base SHA: `02993fc9c4c4b0a3f3596c5bafd7248a55f260f2` (FORJA, `feat/unificacion-dwforge`). Base comparada de DW Forge: `088d77b89808a763be3d874a330ff079ef1e2c00`.

## Archivos creados/modificados (lista exacta)

- `openspec/changes/unificacion-dwforge-1112/coordination/A-AUDITORIA-COMPARATIVA.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/A-MATRIZ-MIGRACION.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-A.md`

## Qué se hizo

- [HECHO] Entregados el inventario comparativo de §5, el mapa de uso y referencias, la lista de pérdidas al retirar hoy y la matriz de 47 capacidades para B. Se reutilizó I10G para el núcleo y se amplió la comprobación de catálogos, SQLite, Git, lanzadores, configuración MCP y alcance visible del host. [Auditoría](A-AUDITORIA-COMPARATIVA.md) · [Matriz](A-MATRIZ-MIGRACION.md).
- [HECHO] La cola de uso de v1.3 tiene una integración `integrated` con fecha de autorización y hash de recibo, y se verificó la ref `forge-work` de `task-toolkit`. El informe v1.3 la daba por pendiente. La cola de ensayo, su base y ref tienen identidad distinta. [Bases inspeccionadas](A-AUDITORIA-COMPARATIVA.md#bases-inspeccionadas).
- [HECHO] La cola predeterminada conserva un trabajo `review`. La delegación registrada terminó en `failed` y conserva rama y parche, con fase `authorized/coding` en la base de llamadas. Cero trabajos `running` en las once bases muestreadas. Se identificaron usos históricos de Dr. Game y de la microtarea de cobertura de Reparto Bike, y el laboratorio `task-toolkit` como único proyecto del catálogo. [Uso y referencias observados](A-AUDITORIA-COMPARATIVA.md#uso-y-referencias-observados).

## Pruebas ejecutadas y resultado

| Comando o comprobación | Resultado en el bloque A |
| --- | --- |
| `python -B -X utf8 -m unittest discover -s tests -t .` | [HECHO] Ejecutado dos veces. En ambas, 63 pruebas y salida 1, con 3 errores en 2 casos. Tiempo agotado en el cierre de un proceso simulado de Claude más error de limpieza, y tiempo agotado en el cierre del descendiente de un shim simulado de Codex. Evidencia en `F:tests/test_claude_usage.py:78`, `F:tests/test_codex.py:63`, `F:forja/quota/claude_usage.py:77–92` y `F:forja/quota/codex_appserver.py:28–62`. El preflight de la misión registra 63/63 en la misma base. |
| `python -B -X utf8 -`, ejecutor `unittest` que omite únicamente los dos casos de cierre de subprocesos | [HECHO] 61 pruebas, OK, salida 0. Es una ejecución diagnóstica parcial. |
| `openspec.cmd validate --all --strict` con 2.2.0 | [HECHO] 3 aprobados y 1 fallo, salida 1, reproducido antes y después de redactar A. El cambio `unificacion-dwforge-1112` ya existía como carpeta de coordinación sin deltas. El alias de PowerShell `openspec.ps1` fue rechazado por AuthorizationManager y se usó el lanzador `.cmd` instalado. |
| `openspec.cmd validate --specs --strict` | [HECHO] 2 aprobados, 0 fallos, salida 0. |
| `bin\forja.cmd quota status` y `bin\forja.cmd quota status --offline --json` | [HECHO] Salidas 1 y 0 respectivamente. La vía en vivo falló en el reemplazo atómico de la caché con WinError 5. El modo offline se verificó por código de salida. [NO VERIFICADO] Cuota real actual. |
| Inventario de DW Forge por `git --git-dir=…`, `rg`, AST y Python `sqlite3` | [HECHO] HEAD, ramas, worktrees y refs privadas comprobados. Comparación del índice oficial con HEAD vacía. 25 módulos de prueba, 403 funciones `test_*` por AST. Once bases abiertas en `mode=ro`, con solo esquema y agregados y sin cambios de tamaño, mtime o sidecars. |
| Suite y validadores DW Forge | [NO VERIFICADO] **NO EJECUTADO**. Parte de la suite crea directorios de prueba dentro de `.runtime/`, lo que excluye su ejecución en este bloque. Se consignan las 348 pruebas históricas de v1.3 y su alcance. `D:tests/test_delegation.py:26`, `D:tests/test_project_integration.py:26`, `D:evidence/project-integration-13/tests.txt:1–5`, `D:CONSOLIDATION_MAIN.md:5–22`. |
| `schtasks /query /fo csv /v`, `Get-ScheduledTask`, `Get-CimInstance`, `Get-Service`, `Get-Process` y registro de servicios | [HECHO] Consultas completas del host limitadas por acceso. Tres procesos visibles y cero coincidencias por nombre/ruta. Lectura de 834 claves del registro de servicios, cero coincidencias por nombre o `ImagePath` visible. El preflight aporta su observación anterior de tareas y procesos. [NO VERIFICADO] Inventario exhaustivo de procesos, tareas y servicios del host. |
| Comprobación estructural de los entregables con Python y `git status --short --untracked-files=all` | [HECHO] Tres archivos nuevos frente al estado inicial, tablas con anchura consistente, 47 capacidades únicas, las seis categorías presentes y esfuerzo S/M/L en cada fila. |

## Decisiones técnicas tomadas y por qué

- [PROPUESTA] Migrar primero semántica de cola, precedencias, estados, reintento seguro, recuperación y claim exclusivo. Integrar cuota y evidencia con los contratos existentes de FORJA. Usar ejecución secuencial para la primera validación y conservar las reservas de archivos para coordinar bloques disjuntos.
- [PROPUESTA] Crear la evidencia de aceptación desde una misión, bloque y SHA comprobables. Vincular SQLite, Git y recibos del laboratorio para el inventario de retirada. La clasificación de adaptadores depende de su uso y coste de cualificación.
- [HECHO] La categoría 6 se aplicó a las vías locales con ejecución histórica o dependencias de operación sin confirmar, en particular Director, worker, panel y continuidad de proyecto. Los diagnósticos y el flujo Git existentes permiten sustituir vías duplicadas.

## Dudas, riesgos y desviaciones respecto al brief

- [INFERENCIA] Los dos casos de FORJA fallan en la terminación de árboles de procesos del entorno de ejecución actual. La repetición y los 61 casos restantes permiten acotar el fallo, sin aislar la causa del sistema operativo. La suite completa queda pendiente de una ejecución con permisos adecuados.
- [HECHO] La validación global OpenSpec seguirá en rojo mientras la carpeta de coordinación de este cambio carezca de los deltas reservados para B. El bloque A solo modifica sus tres entregables.
- [NO VERIFICADO] El escaneo de `D:/dev` y accesos directos se limita a archivos técnicos legibles, extensiones y referencias reconocibles. Pueden quedar wrappers con rutas indirectas, otros perfiles de agente, otras zonas del host o consumidores que nunca escribieron una referencia. La limpieza actual completa de los worktrees DW Forge no se comprobó.
- [NO VERIFICADO] Falta cotejar la ref actual de la integración del laboratorio con el contenido del recibo por una vía autorizada. El estado SQL, la presencia de autorización y hash y la ref privada constituyen tres observaciones distintas. La fila `authorized/coding` de la delegación tampoco sustituye su estado terminal ni acredita actividad actual.
- [HECHO] El brief cita §6 al definir la matriz y se leyó para cubrir todas sus capacidades. El alcance se mantuvo en análisis, sin ejecutar validadores de DW Forge, lanzar modelos adicionales ni realizar escrituras Git.

## Requiere decisión de Dirección

- [PROPUESTA] Decidir si algún consumidor necesita mantener o reemplazar las vías de categoría 6 y si se debe importar continuidad del laboratorio. Antes de retirar, verificar el host, conciliar los estados pendientes y fijar recursos y plazos de conservación, incluyendo SQLite/Git de `task-toolkit`, worktrees y expedientes, junto con el rollback.

## Mensaje de commit propuesto

```text
docs(auditoria): compara FORJA con DW Forge para la unificación

Context
La misión necesita identificar las capacidades que se perderían al retirar DW Forge
y los consumidores y datos que deben conservarse.

Changes
Añade el inventario comparativo, las evidencias del uso local, la matriz de
migración y el resultado del bloque A.

Validation
FORJA: suite completa repetida, 63 pruebas con 3 errores en 2 casos de subprocesos.
Ejecución diagnóstica parcial: 61 OK. Specs vigentes de OpenSpec: 2 OK.
Validación global: 3 OK y 1 fallo previo por ausencia de deltas del cambio.
SQLite DW Forge: once bases de solo lectura y comprobación de metadatos y refs.
Suite DW Forge no ejecutada por su uso de .runtime.

Notes
Pendiente verificar tareas y procesos del host. La cola de uso de v1.3 contiene
una integración registrada posterior al estado pendiente de la documentación.
```

## Siguiente paso

El coordinador revisa la evidencia de A y materializa el commit. El bloque B puede diseñar el núcleo y preparar sus deltas sobre esta matriz. Para la retirada se mantienen pendientes las comprobaciones del host, la conciliación de revisiones y recibos y la decisión de Dirección.
