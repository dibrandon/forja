# V.3 · Inventario para la retirada manual de DW Forge

La orden reserva la retirada a Dirección. El inventario parte del corte de A, con
DW Forge en `088d77b`, y de las comprobaciones de solo lectura de CLOSE. Los plazos
son propuestas contadas desde la retirada autorizada. Dirección fija el alcance,
custodio y fecha de revisión de cada respaldo. `ORDEN-DIRECCION.md:224–247` @
`91324d4` · `A-AUDITORIA-COMPARATIVA.md:35–68` @ `cb408fe`.

## Recursos y consumidores

| Ubicación | Uso, propietario operativo y estado | Respaldo y decisión de Dirección |
| --- | --- | --- |
| `D:/dev/central-agentes-lab` (raíz oficial) | [HECHO] Repositorio `main` y rama `forge/task-5b2a007f-2795-4318-a10c-429a809d3c1f` en `088d77b` según A. Incluye scripts y guías que usan operadores del laboratorio. A observó tags `v1.0.0` y `v1.1.0` y ninguna ref de seguimiento remota. | [PROPUESTA] Conservar indefinidamente historial, refs y manifiesto de retirada en archivo privado verificado. Dirección designa custodio y decide qué documentación histórica conserva accesible. |
| `D:/dev/worktrees/dw-forge-integration-13`, `dw-forge-local-worker-11` y `dw-forge-local-worker-12`, bajo `D:/dev/worktrees/` | [HECHO] Worktrees históricos del operador DW Forge, respectivamente en `55f1cf3`, `d426118` y `2a5b13a` según A. Los tres siguen visibles por nombre en CLOSE. Cada uno tiene `.runtime` y el launcher histórico. | [PROPUESTA] Preservar todos los HEAD separados, refs y cambios locales antes de desvincularlos. Conservar durante 180 días los árboles, artefactos y SQLite de ensayo. Mantener el par de uso real de v1.3 según la fila dedicada. |
| Raíz oficial, `.runtime/tasks.sqlite3` y `.runtime/worker13-real.sqlite3` | [HECHO] La cola predeterminada sigue con un trabajo y un intento `review` y uno `completed` de cada tipo. La base predeterminada del launcher `worker13-real.sqlite3` no apareció en la raíz oficial. `launch_local_worker.py:10–28` @ `088d77b`. | [PROPUESTA] Preservar bases completas con esquemas, eventos, artefactos e insumos durante 180 días como mínimo y hasta conciliar la revisión pendiente. Dirección decide si se cierra, se conserva como expediente o se traslada la evidencia. |
| `dw-forge-integration-13/.runtime/{worker13-real.sqlite3,integration13.TEST.sqlite3,local-worker/projects/}` | [HECHO] `task-toolkit` es el único proyecto registrado (`lab_projects/task-toolkit`, catálogo `worker_projects.json:1–17` @ `088d77b`). La base real registra `completed`, `review` y una integración `integrated`. La de ensayo registra dos integraciones. A correlacionó las claves `6a8a19e435c2b52786199281` y `74615cbaabb244576db169d4` con sus `task-toolkit/repository.git` y refs `forge-work`. [NO VERIFICADO] Correspondencia de cada recibo con la ref y persona autorizante. | [PROPUESTA] Conservar con cada SQLite su Git privado, ref, snapshots, recibos y verificadores durante al menos 12 meses y hasta resolver la revisión y cotejar los recibos. Dirección decide si importa continuidad o archiva el expediente. |
| `.runtime` de `dw-forge-local-worker-11` y `dw-forge-local-worker-12` | [HECHO] A muestreó `worker11-real.sqlite3`, `worker11-simulated.sqlite3`, `startup-only.sqlite3`, `worker11.sqlite3`, `worker12-real.sqlite3`, `probe12.sqlite3` y `tasks.sqlite3`. Hay revisiones y un bloqueo en la simulación v1.1. | [PROPUESTA] Respaldo de 180 días y hasta conciliar las revisiones que el operador considere pertinentes. Dirección decide qué pruebas deben poder repetirse. |
| Raíz oficial, `.runtime/delegations/5b2a007f-2795-4318-a10c-429a809d3c1f/` | [HECHO] A observó estado `failed`, una llamada `authorized/coding`, `changes.patch`, `created-files.json` y `worktree`. CLOSE corroboró cero trabajos e intentos en `calls.sqlite3`. El worktree y la rama preservan la base del encargo. `delegation.py:22–27,185–193,288–318` @ `088d77b`. | [PROPUESTA] Preservar como una unidad al menos 180 días y hasta que el dueño del encargo concilie el estado, la llamada, el parche y los cambios locales. Dirección decide el cierre y cualquier traslado del expediente. |
| Raíz oficial, `evidence/`, resto de `.runtime/` y `.runtime/backup-config-20261115-180155-857118/` | [HECHO] Informes, ensayos de Workday, Director/Qwen, OpenCode, Local Coder/Git, demostraciones y respaldos de configuración forman parte del laboratorio. A documentó uso histórico por el operador en Dr. Game y una microtarea de OCR sintético. [NO VERIFICADO] Contenido de respaldos y dependencia vigente de esos consumidores, de RP2 o del piloto de reparto. | [PROPUESTA] Respaldo privado de expedientes de 180 días. El operador de cada caso confirma si necesita más tiempo. Dirección inventaría aparte las copias de configuración y decide su conservación en almacenamiento restringido según su contenido. |
| `Abrir DW Forge.cmd` y `launch_local_worker.py` en la raíz oficial, `Abrir DW Forge.cmd` en los tres worktrees, `opencode.json` de DW Forge | [HECHO] El launcher oficial abre un panel local, puerto por defecto 8794. A halló referencias documentales de OCR y claves de proyecto en Claude/Codex. Ningún destino MCP examinado apuntó a DW Forge. A examinó 262 accesos directos visibles sin coincidencias. [NO VERIFICADO] Accesos indirectos, escritorio no visible, PATH, perfiles externos de OpenCode y consumidores vivos en el host. | [PROPUESTA] Conservar por 180 días scripts, perfil y lista de referencias autorizadas. Dirección confirma con los operadores qué entradas se retiran y cuáles se sustituyen por `forja mission` con un plan propio. Documentar las referencias históricas que deban seguir localizables. |
| Programador de tareas, servicios y procesos | [HECHO] El preflight de Claude no observó procesos ni tareas de DW Forge. CLOSE no vio coincidencias por nombre/ruta en `Get-Process`. `schtasks /query /fo csv /v` devolvió 1 (dirección de red no válida). [NO VERIFICADO] Disparadores y procesos indirectos, servicios con wrappers y configuración de otros usuarios. | [PROPUESTA] Dirección comprueba estas superficies desde el host antes de retirar, identifica propietarios y guarda 180 días la lista y exportaciones necesarias. Un disparador compartido requiere resolver su consumidor antes de deshabilitarlo. |

[HECHO] En CLOSE se reabrieron las bases oficial, v1.3 real, v1.3 de ensayo y
`calls.sqlite3` con URI `mode=ro`, sin `immutable` ni lectura de payloads. Se
comprobaron cabecera y ausencia de sidecars, con tamaño, mtime y sidecars iguales
tras la consulta. Git externo devolvió acceso denegado en CLOSE. Las refs e inventario
histórico se citan desde A. Ninguna comprobación supone un inventario exhaustivo del host.

## Procedimiento manual de Dirección

1. Identificar propietario y consumidor de cada candidato en el host. Revisar
   procesos y sus argumentos, servicios, Programador de tareas, accesos directos,
   Inicio, PATH y configuraciones de MCP/OpenCode. Distinguir las coincidencias
   documentales de un lanzamiento activo. Confirmar los casos `review` y la
   delegación interrumpida con sus operadores.
2. Con las aplicaciones y disparadores autorizados ya detenidos y sus escritores
   drenados, hacer copias privadas. Respaldar SQLite mediante la API `backup` y
   verificar integridad y restauración en copia. Capturar refs y los tres HEAD
   separados, los Git privados, árboles de trabajo y archivos no versionados que
   formen parte de los expedientes. Guardar relación de rutas, hashes, custodio y
   caducidad aprobada fuera del área de retirada. Verificar los pares SQLite/Git y
   sus recibos antes de retirar los originales.
3. Si la validación y la decisión de retirada están cerradas, deshabilitar los
   disparadores exclusivos cuya titularidad esté confirmada. Comprobar el flujo
   FORJA y el de cada consumidor que Dirección haya decidido mantener. Conservar
   cualquier entrada compartida hasta que su sustitución esté verificada.
4. Desde el host, contrastar las rutas absolutas y los destinos reales de enlaces
   con el inventario aprobado. Desvincular primero cada worktree específico con
   Git y sin forzar. Ante trabajo local, revisar y preservar antes de volver a
   intentarlo. Retirar manualmente los launchers y configuraciones exclusivas
   aprobadas. Eliminar únicamente las rutas identificadas de DW Forge que hayan
   superado la restauración de respaldo. Registrar qué se retiró, cuándo y quién
   lo aprobó. Conservar el acceso al archivo privado hasta vencer cada plazo.
