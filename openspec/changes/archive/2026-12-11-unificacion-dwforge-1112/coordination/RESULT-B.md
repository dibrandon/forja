# Resultado B

Estado: PARCIAL

Base SHA: `02993fc9c4c4b0a3f3596c5bafd7248a55f260f2` (`feat/unificacion-dwforge`).
[HECHO] El tag local `pre-unificacion-20261211` apunta al mismo commit. Los entregables
de planificación están completos. La regresión Python completa sigue en rojo en esta superficie.

## Archivos creados/modificados (lista exacta)

- `openspec/changes/unificacion-dwforge-1112/proposal.md`
- `openspec/changes/unificacion-dwforge-1112/design.md`
- `openspec/changes/unificacion-dwforge-1112/specs/mission-execution/spec.md`
- `openspec/changes/unificacion-dwforge-1112/specs/mission-handoff/spec.md`
- `openspec/changes/unificacion-dwforge-1112/tasks.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-B.md`

## Qué se hizo

- [HECHO] Propuesta y arquitectura con diagramas Mermaid de componentes y estados, DDL, CLI,
  mecanismos de autoridad, migración y rollback. [Propuesta](../proposal.md) · [Diseño](../design.md)
- [HECHO] Deltas verificables para ejecución, evidencias y relevo. Se cotejaron
  `quota-monitor` y `forja-adoption` de la base y se conservan sus contratos.
  [Ejecución](../specs/mission-execution/spec.md) · [Relevo](../specs/mission-handoff/spec.md)
- [HECHO] Plan C1–C8 con reservas, dependencias, pruebas y aceptación por commit. E planifica
  dos parejas de relevos con hasta cuatro lanzamientos. V cubre los 16 puntos de Dirección,
  rollback, inventario de retirada y handoff final con hasta tres lanzamientos Codex reales.
  [Plan](../tasks.md) · [Orden §9](ORDEN-DIRECCION.md#L197)
- [HECHO] El alcance de B se mantuvo en planificación. V y E quedan programados para después
  de la implementación. Las refs Git y los expedientes de A conservan su estado.

## Pruebas ejecutadas y resultado

| Comando o comprobación | Resultado |
| --- | --- |
| `openspec.cmd validate unificacion-dwforge-1112 --strict` | [HECHO] Cambio válido. Salida 0. |
| `openspec.cmd validate --all --strict` | [HECHO] Cuatro aprobados, cero fallos. Salida 0. |
| `openspec.cmd status --change unificacion-dwforge-1112` | [HECHO] Los cuatro tipos de artefacto están completos. |
| `python -X utf8 -m unittest discover -s tests -t .` con `PYTHONDONTWRITEBYTECODE=1`, y repetición equivalente con `python -B -X utf8 -m unittest discover -s tests -t .` | [HECHO] Cada corrida ejecutó 63 pruebas y salió con código 1. Tres errores en dos casos: `test_silent_process_times_out` (timeout de cierre y limpieza) y `test_version_timeout_kills_grandchild_through_shim` (timeout del descendiente). Coincide con A. `tests/test_claude_usage.py:78–83` y `tests/test_codex.py:63–75` en la base. |
| `python -B -X utf8 -` con `unittest` discovery y exclusión explícita solo de los dos casos anteriores | [HECHO] 61 pruebas, OK. Salida 0. Diagnóstico parcial. |
| `python -B -X utf8 -` para los artefactos | [HECHO] Cinco artefactos de planificación en UTF-8, enlaces locales y whitespace comprobados, dos deltas con WHEN/THEN, diez bloques y los 16 puntos de V. El DDL propuesto se instanció en SQLite en memoria y `integrity_check` devolvió `ok`. Se rechazaron una FK inválida, un segundo intento activo, un bloqueo sin motivo y la actualización, borrado y reemplazo de un evento. |
| `bin\forja.cmd quota status` y `bin\forja.cmd quota status --offline` | [HECHO] La consulta habitual falló con WinError 5 al reemplazar la caché. El modo offline terminó con código 0 y devolvió una observación local de Codex y Claude desconocido. [NO VERIFICADO] Cuota real actual. |
| `git status --short --untracked-files=all`, `git diff --check` y `git rev-parse` | [HECHO] Base y tag confirmados. Los entregables de B aparecen como archivos nuevos junto a los preexistentes. El diff de archivos ya versionados está vacío. El control de whitespace de los archivos nuevos se hizo aparte. |

[NO VERIFICADO] Los diagramas Mermaid se entregan en fuente, sin comprobación visual en
un renderizador. El DDL ensayado pertenece al diseño. Los ejecutores, el supervisor,
las migraciones y V/E requieren sus bloques de implementación y prueba.

## Decisiones técnicas tomadas y por qué

- [PROPUESTA] Una SQLite por misión en el directorio de datos de FORJA, con `--db` para una
  ruta local autorizada. Mantiene juntas identidad, exclusión, evidencia y recuperación.
  «Misión activa» conserva alcance, autorizaciones, decisiones y reservas. La base manda
  en los estados operativos y el informe es una proyección fechada. La fila de informes
  de A clasifica como duplicado el informe de DW Forge. La proyección cubre lo pedido por
  B sin crear un segundo registro operativo. [Matriz A](A-MATRIZ-MIGRACION.md#L42)
- [PROPUESTA] La fila de paralelismo de A favorece comenzar con reservas y secuencia.
  B exige que pueda paralelizar. Se adopta valor predeterminado 1 y máximo configurable
  hasta 8, con raíces disjuntas, prueba sintética previa y demostración representativa a 2.
  Se mantienen las reservas de «Misión activa» y el alcance autorizado. [Matriz A](A-MATRIZ-MIGRACION.md#L12)
- [PROPUESTA] Lock de SO más claim transaccional y cierre condicionado a intento/run.
  Un reintento tras caída requiere margen, idempotencia y evidencia de fin del árbol.
  Windows es la primera cualificación de subprocesos. La cola y la gestión manual son
  portables. [Matriz A](A-MATRIZ-MIGRACION.md#L15) · [Diseño](../design.md#L207)
- [PROPUESTA] Codex requiere concesión de un solo uso, modelo y esfuerzo explícitos y
  veredicto fresco de Quota Monitor. El permiso de run se vuelve a emitir para otro intento.
  Claude participa por tarea manual siguiendo D-009 y D-013 de la base.
  [Matriz A](A-MATRIZ-MIGRACION.md#L28) · [Decisiones vigentes](../../../../docs/DECISIONS.md#L15)
- [PROPUESTA] Aplicar referencias tipificadas antes de FTS5. I10G logró 9/9 críticos con
  referencias y 8/9 con índice léxico en su ensayo sintético. Se pospone F3 a un prototipo
  aislado si E u observaciones posteriores justifican coste y aportación. El 43,9 % de I10G
  describe bytes seleccionados. I10G `INFORME-FINAL.md:128–170`, expediente 11/12/2026
  con bases FORJA `02993fc` y DW Forge `088d77b`. [Plan E](../tasks.md#L111)

## Dudas, riesgos y desviaciones respecto al brief

- [INFERENCIA] Los dos casos Python reproducen los fallos de cierre observados en A, y la
  base de preflight constaba como verde. El diagnóstico acota el problema a dos casos en
  esta superficie. La causa del sistema y la regresión completa quedan por verificar en
  una superficie que pueda cerrar sus subprocesos. [Resultado A](RESULT-A.md)
- [HECHO] Se ejecutó el comando habitual de cuota exigido por AGENTS.md. Su ruta interna
  entró en la consulta local de `/usage` y falló al actualizar la caché. Para el resto
  del bloque se usó la lectura offline. `forja/quota/service.py:97–142` en la base.
- [NO VERIFICADO] Capacidad efectiva del entorno Windows para crear y consultar el Job Object
  y verificar la muerte de descendientes. Tampoco se cualificó el binario nativo de Codex.
  C3/C5 registrarán estas comprobaciones antes de V. Los estados de Sandbox y Git se
  comprobarán en el entorno de ejecución autorizado. [Plan C3](../tasks.md#L37)
- [NO VERIFICADO] A declara parcial el alcance observado del inventario del host y deja
  la conciliación de recibos pendiente. La migración de comportamiento puede planificarse
  con esas limitaciones. El inventario para retirada manual debe despejarlas por separado.
  [Resultado A](RESULT-A.md) · [Plan V](../tasks.md#L154)
- [PROPUESTA] E usa cuatro ejecuciones emparejadas y V hasta tres. Son presupuestos del
  plan. La validez de las observaciones, la disponibilidad de cuota y la autorización
  se comprobarán en el momento de ejecutar.

## Requiere decisión de Dirección

- [PROPUESTA] Definir si se habilitará `claude -p` y con qué autoridad, modificando D-009/D-013
  si corresponde. B adopta el circuito manual de la norma vigente.
- [PROPUESTA] Resolver destino, retención y eventual retirada de las vías de categoría 6,
  incluida continuidad del laboratorio y el par SQLite/Git con recibos. Estudiar F3 como
  prototipo posterior si se justifica tras E. [Matriz A](A-MATRIZ-MIGRACION.md#L44)

## Mensaje de commit propuesto

```text
docs(openspec): design unified mission execution

Context:
Direction commissioned a single FORJA workflow for local mission execution
and verifiable agent handoffs on 2026-12-11.

Changes:
Add the proposal, target design, execution and handoff specifications,
and scoped implementation, evaluation and validation tasks for block B.

Validation:
OpenSpec 2.2.0 strict change and global validations pass.
Draft SQLite DDL and six negative checks pass in memory.
Full Python suite: 63 cases, 3 errors in 2 existing subprocess tests,
reproduced. Diagnostic run excluding those two cases: 61 pass.

Notes:
Keep Claude manual and defer the optional FTS5 pilot.
Block B contains planning artifacts. Full regression confirmation,
runtime qualification and real V/E trials are pending.
```

## Siguiente paso

Claude revisa B, registra el punto de continuación en «Misión activa», verifica la regresión
completa en una superficie capaz de cerrar los subprocesos y materializa el commit si está
en verde. Después abre C1 y puede reservar C3 en paralelo según el plan aprobado.
