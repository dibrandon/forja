# Resultado B-AUD

**Estado** COMPLETADO para la auditoría. La suite completa queda pendiente de una ejecución con temporales fuera del worktree.

**Base SHA** `31efd084ac1e4535f814c4f5b96b59c027c545b7`. `HEAD` observado `15b5ed7a0406e5b4ec69b365c00af0454d774efa`, rama `feat/estabilizacion-v050`. Los 41 blobs cotejados del motor, pruebas y contratos de la base coinciden con el contenido local.

## Archivos creados

- `openspec/changes/estabilizacion-v050/research/B/AUDITORIA.md`
- `openspec/changes/estabilizacion-v050/research/B/RESULT.md`
- `openspec/changes/estabilizacion-v050/research/B/repro/repro_mission.py`

## Qué se hizo

Se auditaron todos los ejes de la Orden §5. El [informe](AUDITORIA.md) documenta cada defecto con la ruta, el escenario, la reproducción, el cambio mínimo y su riesgo. Las pruebas usaron datos desechables. La recomendación para B-FIX es la siguiente.

| Prioridad | Severidad | Defecto reproducido | Cambio mínimo propuesto |
|---|---|---|---|
| FIX-01 | Alta | Una lectura lenta del informe impide el commit de un intento exitoso. Al recuperar, el runner puede ejecutarlo de nuevo. | Cerrar la instantánea SQLite del informe antes de leer archivos. |
| FIX-02 | Alta | Un insumo se vuelve obsoleto entre el cotejo y el inicio, o mientras se recogen las salidas antes de cerrar. | Revalidar justo antes del inicio y después de recoger las salidas. Registrar el bloqueo de evidencia si falla. |
| FIX-03 | Media | Un timeout no idempotente con efecto parcial queda terminal y pierde la vía de reconciliación. | Reutilizar `effect_uncertain` cuando el supervisor confirma el cierre del árbol. |
| FIX-04 | Media | Un Job vacío antes de la señal de la raíz puede convertir una salida normal en un fallo. | Esperar brevemente la señal en la rama de salida normal y conservar el límite de espera. |
| FIX-05 | Media | `init` persiste una política de cuota inválida que el mismo comando impide corregir. | Validar la política antes del alta, con las reglas existentes. |
| FIX-06 | Baja | El ID Codex `all` se admite y la CLI lo interpreta como concesión global. | Reservar ese ID al dar de alta tareas Codex. |

## Pruebas ejecutadas

| Comando | Resultado observado |
|---|---|
| `python -B -X utf8 repro/repro_mission.py` desde `research/B/` | Salida 0. Ocho casos en 6,242 s. Siete observan el defecto indicado y uno verifica migración, respaldo e integridad SQLite. En FIX-01 se respetó el timeout SQLite de cinco segundos. FIX-04 controla el orden de respuestas Win32 con dobles. |
| `python -B -X utf8 -m unittest -v tests.test_mission_quota tests.test_mission_process` desde la raíz con `PYTHONPATH` del repo y temporales en B | 23 casos. Pasaron 21. Dos casos que inicializan una base terminaron en «La base debe quedar fuera de un árbol de Git». Al excluir esos dos, el subconjunto de 21 repitió en verde. Casos excluidos `test_runner_dies_after_create_and_tree_is_confirmed_closed` y `test_shell_timeout_is_certain_when_job_empties_before_root_signal`. |
| `python -B -X utf8 -m unittest discover -s <repo>/tests -t <repo>` desde B, con `TEMP`, `TMP` y `TMPDIR` en B | 206 casos, 6 fallos, 103 errores y 1 omitido. Este intento encontró el guard de ubicación de SQLite, la resolución de módulos de algunos hijos y los errores de timeout de subprocesos de cuota ya registrados en el sandbox. El expediente `evidence/INTEGRACION-A2-RUN.txt:1` registra por separado 206 casos en verde, 3 omitidos, en una ejecución externa previa. |
| `openspec.cmd validate --all --strict` desde la raíz | Salida 0. 6 válidos de 6. |
| `git rev-parse HEAD`, `git symbolic-ref --short HEAD`, `git diff --name-status <base> HEAD -- <alcance>`, `git ls-tree -r <base> -- <alcance>` y contraste de blobs | Rama y SHA identificados. El diff entre commits incluye dos pruebas nuevas de A1/A2 y el motor coincide. Los 41 blobs de la base se comprobaron contra el disco. `git status --short --branch` quedó bloqueado por la resolución del worktree y el permiso de entrada de Git en este contexto. |

## Decisiones, riesgos y desviaciones

- Se usó Windows con SQLite real y dobles locales de los ejecutores. Para poder usar bases desechables dentro de B, solo el fixture sustituye en memoria su comprobación de ancestros Git. Los controles de Job Object del subconjunto sí lanzaron procesos sintéticos nativos.
- Se priorizaron pérdida de resultado y vigencia de insumos por su efecto sobre la cola. Las lagunas de política efectiva del sandbox, comportamiento del modelo ante contenido incrustado y frescura de cuota bajo latencia siguen documentadas como riesgos separados.
- La comprobación de cuota se hizo con fixtures. La lectura normal de Quota Monitor consulta configuración e historial de agentes o lanza sondas fuera del alcance de este bloque. Se conservó la cuota de P0 como observación histórica.
- El efecto incierto de FIX-03 cambiaría el código del ciclo de 1 a 2. FIX-06 rechazaría un ID antes aceptado. Ambos cambios requieren documentar su alcance durante B-FIX.

**Requiere decisión de Dirección** El coordinador selecciona los FIX que pasan a `APROBACION.md` y registra la decisión que corresponda sobre el comportamiento de timeout. Este informe deja las propuestas listas para esa revisión.

## Mensaje de commit propuesto

```text
Context:
Audit the mission engine against the stabilization order.

Changes:
Record six prioritized findings, reproducible cases, and remaining risks.

Validation:
Eight audit cases, 21 focused baseline cases, and six OpenSpec items passed.
Full discovery was limited by the audit sandbox and fixture placement.

Notes:
Keep all audit artifacts within the B-AUD research directory.
```

**Siguiente paso** Revisar FIX-01 y FIX-02 primero. Materializar los fixes aprobados con regresiones y repetir la suite del integrador con una base temporal fuera de Git.
