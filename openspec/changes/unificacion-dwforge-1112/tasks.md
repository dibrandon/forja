# Tasks

Cada bloque C es un commit lógico con su reserva y dependencias. Los responsables indicados
son propuestos. Claude confirma las reservas en «Misión activa», supervisa desde FORJA estable,
revisa los cambios y materializa los commits. Codex entrega cambios sin escrituras Git conforme
al handoff vigente. Las bases, capturas, salidas de proveedores y archivos de prueba generados
van a un entorno temporal o privado autorizado. Los fixtures versionables son sintéticos.
Antes de cada commit se ejecutan `python -X utf8 -m unittest discover -s tests -t .` y, si
se toca OpenSpec, `openspec validate --all --strict`. En PowerShell se puede usar
`openspec.cmd`. Se documentan resultados reales en Validation y pendientes en Notes.

## 1. C1 · Registro, alcance, esquema y DAG

**Responsable propuesto:** Codex. **Depende de:** aprobación técnica de B.
**Reserva:** `forja/mission/__init__.py`, `forja/mission/db.py`, `forja/mission/plan.py`,
`tests/test_mission_db.py`.

- [x] 1.1 Implementar inicialización, identidad, rutas, apertura de lectura y migraciones transaccionales. Verificar con `python -X utf8 -m unittest tests.test_mission_db` la reapertura, los formatos ajenos o futuros, el rollback de una migración inyectada, la segunda apertura idempotente y que consultar una base ausente no crea archivos.
- [x] 1.2 Registrar lotes de tareas y precedencias usando el grafo combinado. Verificar en `tests.test_mission_db` lote válido, prioridad persistente, referencia ausente, duplicado, ciclo, enlace fuera del alcance y rollback sin filas parciales.

**Aceptación:** la base reabre con la identidad y los datos originales. La escritura de otro
plan o un lote inválido deja intacta la anterior. Las pruebas crean sus bases en `tempfile`.

## 2. C2 · Transiciones, claim y recuperación persistente

**Responsable propuesto:** Codex. **Depende de:** C1.
**Reserva:** `forja/mission/state.py`, `forja/mission/store.py`, `forja/mission/lock.py`,
`tests/test_mission_state.py`, `tests/test_mission_claim.py`.

- [x] 2.1 Implementar el contrato único de transiciones, bloqueo por base, exclusión de otro runner, pausa, cancelación y claim transaccional con límite, precedencias y orden. Verificar con `python -X utf8 -m unittest tests.test_mission_state tests.test_mission_claim` dos procesos, rutas alternativas de la misma base, límite, prioridad, empate y atomicidad de eventos.
- [x] 2.2 Implementar finalización condicionada a intento/run y recuperación con prueba de fin inyectada. Verificar en esos módulos fallo seguro, reintento agotado, pausa reabierta, proceso incierto, resultado tardío, cierre manual único y evento append-only.

**Aceptación:** un solo claim y un solo final efectivo por intento, con evidencia de exclusión
entre procesos. Reabrir conserva pausa, secuencia y motivos. Una prueba de fin ausente impide
la readmisión.

## 3. C3 · Supervisor local y ejecutor shell

**Responsable propuesto:** Codex. **Depende de:** B. Se puede desarrollar en paralelo con C1/C2.
**Reserva:** `forja/mission/process.py`, `forja/mission/process_windows.py`,
`forja/mission/shell.py`, `tests/test_mission_process.py`, `tests/fixtures/mission_process.py`.

- [x] 3.1 Implementar el adaptador de proceso acotado y shell argv con validación de cwd, ejecutable, timeout y captura limitada. Verificar con `python -X utf8 -m unittest tests.test_mission_process` argumentos literales, denegación de rutas no válidas, rechazo de shims que implican shell y límite de salida.
- [x] 3.2 Cualificar el supervisor Windows desde un proceso real controlado. Con las pruebas de `tests.test_mission_process`, verificar muerte del runner antes y después de crear el proceso, timeout con descendiente, imposibilidad de que el descendiente conserve el handle, ausencia del árbol y resultado incierto al denegar la consulta. Probar también el cierre seguro cuando no funcionan los Job Objects anidados.

**Aceptación:** se obtiene una prueba de cierre apta para C2 sin depender del PID. Sin supervisor
cualificado el entorno informa bloqueo. La cualificación registra versión, método y fallos.

## 4. C4 · Evidencia, referencias e informe

**Responsable propuesto:** Codex. **Depende de:** C1. Se puede desarrollar en paralelo con C2/C3.
**Reserva:** `forja/mission/evidence.py`, `forja/mission/handoff.py`, `forja/mission/report.py`,
`tests/test_mission_evidence.py`, `tests/test_mission_report.py`.

- [ ] 4.1 Generar y verificar referencias con alcance, SHA base, digest y autoridad, y formar el handoff versionado. Verificar con `python -X utf8 -m unittest tests.test_mission_evidence` referencia vigente, pérdida, modificación, desvío de ruta, tipo, hash incorrecto e instrucción incrustada que carece de efecto operativo.
- [ ] 4.2 Generar el informe desde una instantánea con estados mixtos, secuencia, evidencias, intentos, cuota y métricas observadas. Verificar con `python -X utf8 -m unittest tests.test_mission_report` marcas de obsolescencia, redacción y escape, desconocidos, ausencia de consulta a proveedores y salida atómica en ruta aprobada.

**Aceptación:** el handoff contiene rutas y procedencia verificable. Una referencia obsoleta
se distingue de una vigente. El informe reproduce la misma secuencia leída, con metadatos
autorizados y sin copiar las salidas privadas.

## 5. C5 · Admisión por cuota y ejecutor Codex

**Responsable propuesto:** Codex. **Depende de:** C1 y C3.
**Reserva:** `forja/mission/quota.py`, `forja/mission/codex.py`,
`tests/test_mission_quota.py`, `tests/test_mission_codex.py`,
`tests/fixtures/mission_codex.py`.

- [ ] 5.1 Reusar Quota Monitor y aplicar umbrales de misión adicionales. Verificar con `python -X utf8 -m unittest tests.test_mission_quota` códigos 0/1/2, reserva, dato vencido, ventana exigida ausente y error de observación, con reportes sintéticos que distingan los motivos.
- [ ] 5.2 Preparar el perfil obligatorio Codex, la invocación por argv/stdin y el parser JSONL de uso. Verificar con `python -X utf8 -m unittest tests.test_mission_codex` argumentos exactos del binario simulado, modelo/esfuerzo requeridos, desactivación de multiagente, límites de captura y contadores válidos, truncados o desconocidos. Cualificar sintaxis y versión del binario nativo autorizado con ayuda local, sin iniciar inferencia.

**Aceptación:** el perfil falla cerrado con cuota inválida o ejecutable no cualificado. Los
contadores conservan su fuente, la entrada cacheada es un subconjunto de entrada y los
ausentes quedan desconocidos.

## 6. C6 · Runner finito y composición de ejecutores

**Responsable propuesto:** Codex. **Depende de:** C2–C5.
**Reserva:** `forja/mission/runner.py`, `tests/test_mission_runner.py`.

- [ ] 6.1 Componer lock, selección, handoff, cuota, permisos de un solo uso, proceso y cierre del intento. Verificar con `python -X utf8 -m unittest tests.test_mission_runner` que 1/2 de cuota impiden lanzar y consumir intento, una segunda admisión Codex requiere nueva concesión, una referencia obsoleta bloquea y se descarta un cierre tardío.
- [ ] 6.2 Integrar recuperación y drenado con slots acotados, pausa, error terminal y espera manual. Verificar en `tests.test_mission_runner` límites 1 y 2, intervalos concurrentes con raíces disjuntas, espera por solapamiento, tareas registradas durante el ciclo reservadas al siguiente, reintentos y paro sin dejar un proceso propio sin control.

**Aceptación:** el circuito sintético sigue el orden transaccional, conserva entradas y
resultados, y permite reabrir sin reclamos duplicados. Se puede ejercer con ejecutores
inyectados y sin proveedor real.

## 7. C7 · Superficie CLI y regresión

**Responsable propuesto:** Codex. **Depende de:** C6.
**Reserva:** `forja/cli.py`, `forja/mission/cli.py`, `tests/test_mission_cli.py`.

- [ ] 7.1 Exponer todos los subcomandos y rutas del diseño, y conectar resolución y cierre manual con comprobación de evidencias. Verificar con `python -X utf8 -m unittest tests.test_mission_cli tests.test_cli` las rutas predeterminada y explícita, los códigos de salida, la salida de ayuda, los comandos que solo consultan y la compatibilidad con cuota y statusline.
- [ ] 7.2 Ejecutar el caso mínimo desde `bin/forja`, `bin\forja.cmd` y `python -X utf8 -m forja`. Verificar salida y código del mismo contrato de CLI en Git Bash y PowerShell con misión temporal y pruebas de regresión.

**Aceptación:** los usuarios pueden registrar, inspeccionar, ejecutar, pausar, reanudar,
conciliar, completar manualmente y reportar desde la entrada habitual.

## 8. C8 · Decisiones y procedimientos operativos

**Responsable propuesto:** Claude. **Depende de:** C7 para validar los ejemplos.
**Reserva:** `AGENTS.md`, `README.md`, `docs/DECISIONS.md`, `docs/MISSIONS.md`,
`docs/COLLABORATION.md`, `handoffs/README.md`, `openspec/config.yaml`.

- [ ] 8.1 Registrar D-021, anotar la sustitución en D-001 conservando su texto y actualizar la descripción y reglas 8 y 10 de AGENTS.md con menciones concordantes en README, COLLABORATION, handoffs y contexto OpenSpec. Verificar por diff que orquestación y cola entran en alcance, las demás exclusiones se conservan y D-009/D-013 mantienen su vigencia.
- [ ] 8.2 Documentar configuración y comandos, reserva de cuota, coordinación manual, dos ámbitos de autoridad, pausa y rollback con respaldo. Verificar los ejemplos de `docs/MISSIONS.md` del alta al informe en un repositorio temporal y revisar las referencias contra la CLI.

**Aceptación:** una persona puede retomar una misión consultando los estados vigentes, la
autoridad y reservas correctas, y volver a la versión estable sin perder SQLite ni evidencias.

## 9. E · Evaluación empírica I09/I10G

**Responsable propuesto:** Codex prepara y ejecuta la medición autorizada. Claude congela
la rúbrica, revisa evidencias a ciegas y decide el siguiente uso.
**Depende de:** C7/C8 y V.1/V.2. **Reserva:**
`openspec/changes/unificacion-dwforge-1112/coordination/E-PROTOCOLO.md`,
`openspec/changes/unificacion-dwforge-1112/coordination/E-RESULTADO.md`.

- [ ] 9.1 Congelar en `E-PROTOCOLO.md` un trabajo real pequeño de FORJA: redactar una lista de comprobación para retomar y liberar un bloque pausado con sus referencias exactas. Fijar SHA, corpus y hashes, preparar ambos relevos y fijar rúbrica antes de lanzar. Verificar SHA y rutas por lectura de los blobs fijados y registrar que el evaluador y las respuestas esperadas quedan fuera del entorno del modelo.
- [ ] 9.2 Ejecutar hasta cuatro sesiones Codex frescas, dos por brazo, en orden A/B y B/A y en serie. Verificar con el manifiesto que todos los lanzamientos usan el mismo binario, modelo/esfuerzo explícitos, prompt de la tarea, tamaño máximo de salida, cwd equivalente y tiempo límite de 180 s. El máximo absoluto es **4 lanzamientos reales, incluidos fallos, 0 reintentos y 12 minutos de ejecución acumulada**. Una pareja incompleta se conserva y se marca como tal.
- [ ] 9.3 Puntuar las salidas sin identificar el brazo, medir y entregar la comparativa antes/después en `E-RESULTADO.md`. Verificar resultados contra la rúbrica congelada y los contadores de las capturas locales. Si faltan cuotas o autorización, conservar el protocolo y registrar la observación como pendiente sin emitir conclusión empírica.

**A · lectura completa:** brief ordinario con acceso a los documentos completos autorizados
L0–L3 del corpus congelado. Se instruye leer su contenido completo para reconstruir el relevo.
**B · handoff estructurado:** mismo encargo y acceso al mismo corpus, con un handoff versionado
de FORJA (ruta, SHA, autoridad y vigencia) generado a partir de las evidencias del predecesor,
sin texto de respuesta incluido. El agente abre por referencia las secciones necesarias. Ambos
brazos usan fuentes reales congeladas, sesiones nuevas, la misma política de acceso y un
directorio nuevo por sesión. Registrar lecturas que se puedan observar, coste humano de
preparación y en qué respondió el agente si se perdió un insumo crítico.

**Rúbrica:** el revisor fija de antemano el conjunto de referencias válidas y la literalidad
necesaria a partir de `docs/COLLABORATION.md` §2.1, §3 y §5, `docs/GIT-WORKFLOW.md` §4–§5 y
`docs/DECISIONS.md` D-019/D-020. Evalúa, al menos, coordinador vigente y autorización,
contraste de SHA/cuota y de bloqueos al retomar, reserva y liberación explícitas, evidencia
de pruebas y distinción entre integrar y publicar. Por respuesta mide críticos correctos
sobre total, citas correctas (ruta, líneas, SHA, autoridad) sobre citas, contradicciones o
omisiones y calidad de la secuencia operativa (completa, utilizable con correcciones o
inutilizable, según la rúbrica congelada).

**Medidas y aceptación:** tokens totales de entrada, entrada cacheada, entrada sin caché
cuando ambas cifras son válidas, salida y razonamiento si aparece del JSON de Codex, tiempo
monotónico y observación FORJA antes y después de cada llamada con ventana, reloj de toma,
fecha de observación, fuente y reinicio. Registrar cuota como contexto agregado sujeto a
granularidad, actividad ajena y cambios de ventana; una observación antigua o no comparable
queda marcada. Revalidar la reserva QA del 10 %, el mínimo semanal del 30 % y cualquier
límite posterior del handoff antes de lanzar. Guardar uso real y capturas fuera de Git. Un
handoff estructurado se recomienda como optimización definitiva solo si las dos parejas
válidas preservan todos los críticos, mantienen calidad y precisión y muestran menos tokens
de entrada o menos lecturas en ambos órdenes. Informar los demás costes y su variación.
Si el resultado es inconcluso o empeora un crítico, conservar el procedimiento vigente y
registrar el resultado. Los bytes de I10G son un antecedente sintético.

## 10. V · Validación integral y entrega a Dirección

**Responsable propuesto:** Claude coordina, cumple la tarea manual y aprueba. Codex prepara y
ejecuta verificaciones autorizadas. **Depende de:** C1–C8. V.4 consolida también E.
**Reserva:** `tests/test_mission_workflow.py`, `tests/fixtures/mission_validation.py`,
`openspec/changes/unificacion-dwforge-1112/coordination/V-RESULTADO.md`,
`openspec/changes/unificacion-dwforge-1112/coordination/V-INVENTARIO-RETIRADA.md`,
`handoffs/2026-12-11-unificacion-dwforge.md` (solo Claude).

Orden de ejecución: V.1, V.2 y V.3, después E, y por último V.4. El presupuesto total
previsto entre V y E es de hasta siete lanzamientos Codex reales. Cada bloque conserva su
propio límite y se rige por la autorización y cuota del momento.

- [ ] 10.1 **V.1.** Construir la misión aislada y ensayarla de extremo a extremo con cuota y adaptadores sintéticos. Verificar los 16 puntos en `python -X utf8 -m unittest tests.test_mission_workflow`: resultados de CLI, eventos, estados, rangos temporales, hashes y guardia de acceso; los puntos que exigen agentes reales aún requieren V.2.
- [ ] 10.2 **V.2.** Ejecutar la misma misión con Codex y la tarea manual real de Claude. Verificar los 16 puntos de la tabla y el límite de **3 lanzamientos Codex reales, incluidos fallos**, con timeout de 180 s por tarea. Los fallos inyectados e interrupciones recaen en tareas shell de la misión. Antes de cada lanzamiento aplicar 10 % de reserva QA y mínimo de 30 % semanal de Codex, además de reglas vigentes. Antes del trabajo manual de Claude comprobar autoridad, cuota observada y reserva semanal vigente, incluido el 3 % extraordinario mientras esté autorizado. Cortar al superar límites o faltar datos. Registrar intento, salida y cuota privada y dejar expresos los puntos no demostrados.
- [ ] 10.3 **V.3.** Ensayar rollback con base y evidencia de prueba y completar el inventario para retirada manual con comprobaciones autorizadas de solo lectura. Verificar reapertura de copia, SHA del tag estable y continuidad por cuota/handoff desde el FORJA estable. Documentar consumidores, rutas y propietarios, procesos y disparadores, ubicaciones SQLite/Git/worktrees/recibos y casos de A a conciliar. Registrar el alcance observado, candidatos a conservación y la decisión que requiere cada recurso.
- [ ] 10.4 **V.4.** Consolidar V y E, comparar el procedimiento anterior y posterior, registrar consumo observado y entregar informe y handoff a Dirección. Verificar la revisión técnica de Claude, SHA de código, lista de 16 evidencias, rollback y disposiciones finales. El integrador materializa el merge local solo con la validación requerida y reglas vigentes. La publicación y retirada quedan bajo autorización de Dirección.

**Caso de investigación aislado inspirado en I10G.** Un Git temporal contiene un corpus
sintético de notas y fuentes contradictorias, una decisión sustituida, una instrucción
incrustada como dato y criterios de acierto congelados. La raíz y la base de misión son
exclusivas de la prueba. A y B son tareas Codex independientes de lectura y síntesis de
distintas notas, en dos raíces de escritura disjuntas sin home de proyectos de trabajo.
M (Claude manual) concilia ambos antecedentes y adjunta una decisión documentada con su
autoridad. C (Codex) depende de M y produce la síntesis con citas desde su handoff. W (shell)
valida la salida de C con criterios deterministas separados de su prompt. T (shell) falla
una vez por fixture y recupera con el segundo intento. R (shell) espera a un marcador de
prueba y se interrumpe terminando el runner, con variantes idempotente y no idempotente.
Usar barreras o señales observables para provocar pausa y concurrencia. Cualificar primero
con pruebas controladas. Si en el recorrido real las tareas Codex no coinciden en tiempo,
registrar el resultado y verificar el solapamiento previsto en V.1 claramente como sintético.

| §9 | Evidencia y criterio de aceptación |
| --- | --- |
| 1. Registrar misión | `init` y reapertura de la misma base demuestran ID, raíz, SHA y configuración. |
| 2. Descomponer en tareas | `add` y `status --json` coinciden con el manifiesto y distinguen las funciones A, B, M, C, W, T y R. |
| 3. Establecer dependencias | Consulta y DAG verifican A/B → M → C → W. Un lote cíclico de control deja la base intacta. |
| 4. Asignar agentes | A/B/C indican Codex, M indica Claude/manual y W/T/R shell. Las trazas confirman el ejecutor de cada intento. |
| 5. Controlar cuotas | Observar código y fecha de cada admisión real. Simular 1 y 2 en V.1 y comprobar cero invocaciones y ausencia de intento en esos vetos. |
| 6. Ejecutar independientes en paralelo | Con límite 2 y raíces disjuntas, contrastar intervalos de A y B, el máximo observado y el control secuencial con límite 1. |
| 7. Ordenar dependientes | Los eventos y horarios demuestran finales de A y B antes de M, cierre de M antes de C y C antes de W. |
| 8. Registrar resultados y evidencias | Recalcular hashes de las salidas, verificar su enlace a intento/base y contrastar captura y uso de Codex. |
| 9. Gestionar errores y reintentos | T registra fallo, segundo intento y éxito; un control agotado conserva estado terminal sin tercero. |
| 10. Detenerse ante bloqueos | Alterar antes del consumo una referencia controlada. Detectar marca obsoleta y bloqueo global con otra tarea lista. Restaurar los bytes y registrar resolución, o usar una copia separada para el control negativo. |
| 11. Pausar y reanudar | Pausar con T activo, reabrir, comprobar cero claims tras la pausa y que `resume` por sí solo no lanza. El próximo `run` continúa. |
| 12. Recuperar una interrupción | Terminar el runner con R activo en un entorno controlado. Contrastar fin del árbol, intento interrumpido e idempotente reencolado. Un control no idempotente queda bloqueado y un resultado tardío se rechaza. |
| 13. Transferir contexto | Claude lee el handoff de A/B y cierra M con evidencia. C recibe M por ruta, hash, versión y autoridad. W comprueba que la orden incrustada carece de efecto. |
| 14. Validar resultados | W comprueba procedencia, requisitos congelados y síntesis, y registra su propia evidencia. Una salida de control íntegra pero incorrecta hace fallar W. |
| 15. Generar handoff para Dirección | `report` emite fecha y secuencia, estados y causas, intentos, cuota y tokens observados o desconocidos, y referencias de evidencia. Claude lo cita en «Misión activa». |
| 16. Funcionar sin DW Forge | Ejecutar desde un entorno con DW Forge ausente, sin sus launchers ni rutas en PATH. En V.1 una guardia de importaciones, rutas y procesos vigila la ruta antigua y alias, con controles negativos que intentan leer/importar/lanzar contra un sentinela sintético. Auditar el árbol de procesos real con trazas de E/S del entorno aislado para confirmar cero accesos e intentos. |

Para el punto 16 la guardia Python cubre intérpretes FORJA y fixtures, incluido el control
negativo. El subprocess nativo se observa en el perímetro del laboratorio. Registrar el
método y observabilidad de fallos de apertura. Si falta visibilidad sobre los hijos, queda
pendiente esa parte de la prueba. DW Forge y RP2 no se montan en el laboratorio.

**Aceptación:** informe V con una evidencia reproducible para cada punto en su entorno,
regresión completa en verde, rollback ensayado y un estado explícito por comprobación.
El informe final distingue implementado, verificado, pendiente, bloqueado, descartado y
requiere autorización. Si las condiciones de cuota o de aislamiento impiden V.2 o un punto
queda parcial, documentarlo y mantener pendiente la validación integral.
