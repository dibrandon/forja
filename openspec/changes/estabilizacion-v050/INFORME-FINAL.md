# FORJA v0.5.0-rc.1 · Informe de estabilización para Dirección

**Borrador de Codex · 12 de diciembre de 2026.** Rama `feat/estabilizacion-v050`, HEAD analizado `b6c2ba5cb4c71b716914641ccf57be5d12754105`. Operación medida hasta la admisión de `FINAL2` (evento 180). La aceptación de Claude y la recomendación final del coordinador corresponden a `Q2`.

## Resumen ejecutivo

[HECHO] FORJA gestionó su propia estabilización desde el motor estable y un worktree aislado. Entregó correcciones, dos kits de validación, estudios de contexto y automatización, un inventario de retirada y una candidata local. La [matriz de la unificación](validation/MATRIZ-VALIDACION.md) documenta **15 de 16 requisitos con evidencia real**. A2 superó **7/7** con el motor real. El punto 15 tiene informe operativo y handoff ejecutivo de la misión anterior. El punto 16 sigue abierto. A1 completó dos recorridos con cobertura de Python y denegación de accesos auditados en uno de ellos. El aislamiento del sistema operativo y la E/S nativa del árbol completo siguen pendientes.

[HECHO] Hasta el corte se cerraron 35 tareas, 33 con Codex o shell y dos manuales de Claude. El driver gestionó dos bloqueos de cuota y acumuló **4 h 40 min 44 s** de espera explícita de **6 h 31 min 49 s** transcurridos desde el registro del plan. La unión de intentos automáticos cerrados ocupó **1 h 47 min 09 s** de pared. Hubo replanificación de A1 y revisión humana de B. El tramo final permanecía en curso.

[PROPUESTA] **GO CON CONDICIONES para usar FORJA en el Sprint 4 de RP2 como piloto supervisado**, sujeto a la aceptación técnica de `Q2` y a autorización de Dirección. El uso como vía autónoma de producción y la retirada definitiva de DW Forge quedan pendientes de sus respectivas comprobaciones y decisiones.

## Cronología

Horas de Madrid (UTC+1). Los eventos SQLite conservan UTC. Las marcas de preflight, cierre manual y registro de Git tienen alcances distintos.

| Fecha y hora | Hito | Fuente |
| --- | --- | --- |
| 11/12, 20:51–20:57 | Preflight, rollback en `15fcfd6`, rama aislada, registro de 32 tareas, cierre de P0 y primer ciclo. | [P0](evidence/P0-PREFLIGHT.md), líneas 1–18, `082ef69`; eventos 1–36 y `driver.log:1`. |
| 11/12, 21:15–22:09 | A1-RUN agota el reintento. Se replantea la cadena, se espera cuota y se integra el diagnóstico A1-RUN2 con veredicto no concluyente. | Eventos 42–79; `driver.log:2–20`; [integración A1-RUN2](evidence/INTEGRACION-A1-RUN2.txt), `d93062b`. |
| 11/12, 22:16–23:02 | A2-RUN2 falla en el arranque del kit. Avanzan B, C, D y CAP con trabajo en paralelo. SQLite registra el cierre de REV-B a las 23:02 y se registran nuevos ensayos A1/A2. El encabezado de la aprobación escrita lleva la hora 23:10. | `15b5ed7`; eventos 98–151; [aprobación REV-B](research/B/APROBACION.md), línea 1, `8542804`. |
| 11/12, 23:02–12/12, 03:03 | Pausa operativa por cuota de B-FIX2, resuelta por el driver. | Eventos 153–156; `driver.log:26–122`. |
| 12/12, 03:17–03:29 | Se integran B-FIX, A1-RUN3, A2-RUN3 y la preparación de la candidata. FINAL2 se admite a las 03:29:17. | Eventos 160–180; `8542804`, `1e2e278`, `afd6cc9`, `b6c2ba5`. |

## Trabajo realizado y evidencias de ejecución

| Fase | Entrega y alcance |
| --- | --- |
| A · Validación de la unificación | A1-RUN3 tuvo 19/19 arranques Python trazados en cada pasada completada y ocho controles denegados deliberadamente en `denied`. LPAC y AppContainer devolvieron `WinError 2` en la ejecución oficial, antes de trazar procesos de misión. A2-RUN3 verificó cambio de digest, identificación, bloqueo de X, espera de Y, motivo, resolución tras restaurar el archivo y continuación hasta completar. A3 coteja los 16 puntos y el cierre documental anterior. [A1](evidence/A1/A1-EVIDENCIA.md), líneas 3–62, `1e2e278); [A2](evidence/A2/A2-EVIDENCIA.md), líneas 3–181, `afd6cc9`; [A3](validation/MATRIZ-VALIDACION.md). |
| B · Estabilidad técnica | Se corrigieron los ocho cambios aprobados, seis del motor y dos de los kits, con 12 regresiones reproducidas. Se preservó el cierre de intentos frente a lecturas lentas, se endureció la vigencia de insumos y se precisaron los bloqueos y altas. [Auditoría](research/B/AUDITORIA.md), `160a274`; [B-FIX](coordination/RESULT-B-FIX.md), líneas 39–69, `8542804`. |
| C · Contexto | Las cuatro respuestas alcanzaron 6/6 críticos, 100 % de precisión de citas y 2/2 de aplicabilidad. El handoff estructurado consumió 25,24 % más entrada total en el par válido. El segundo par (+29,99 %) es descriptivo porque el brazo de lectura única reintrodujo 34 líneas. El protocolo quedó inconcluso y falta un segundo par válido. El ensayo anterior había medido −2,16 % de entrada acumulada y +43 tokens sin caché en su único par válido, frente a una reducción sintética de 43,9 % en bytes seleccionados. Las relecturas y el historial acumulado por solicitud ayudan a explicar la diferencia. La atribución de tokens por origen interno y el ahorro de cuota siguen sin demostrarse. [E2](research/C/RESULTADO-E2.md), líneas 3–5, 78–120, `55474ba`. |
| D · Claude | La ayuda local y las fuentes oficiales permitieron formular un piloto hipotético de CLI finita. Quedan por comprobar facturación efectiva, permisos, cierre del árbol, continuidad y supervisión móvil. Se mantiene la participación manual conforme a D-009 y D-013. [Resultado D](research/D/RESULT.md), líneas 14–36, `c29e469`. |
| E · Operación | Se ejercitaron el plan, sus dependencias, el límite de dos plazas, las admisiones Codex, los cierres manuales, el handoff por referencia y las validaciones de integración. A1 requirió corrección del plan. Los dos bloqueos de cuota se recuperaron mediante el driver. FINAL2, su integración y la aceptación estaban abiertos al corte. [Misión activa](../../../handoffs/2026-12-11-estabilizacion-v050.md), líneas 31–48, `31efd08`; SQLite eventos 1–180. |
| F · Candidata e inventario | El runtime declara `0.5.0rc1` y la documentación denomina la candidata v0.5.0-rc.1. Quedaron preparados changelog, instalación, actualización, operación, rollback, limitaciones e inventario. CAP revisó 47 capacidades y recomienda preservar y conciliar el expediente legado, evaluar Director/Ollama, móvil, continuidad y Task-toolkit según demanda demostrada. [Candidata](../../../docs/RELEASE-v0.5.0-rc.1.md), líneas 1–93, `b6c2ba5`; [CAP](research/CAP/CAPACIDADES.md) e [inventario](research/CAP/INVENTARIO-RETIRADA-ACTUALIZADO.md), `bbd83a7`. |

## Arquitectura y comparación con el estado anterior

[HECHO] Se conservan una base SQLite por misión, ciclos finitos, un coordinador vigente, el cierre manual de Claude y la supervisión local de procesos de Windows. La misión usó `main` en `15fcfd6` como motor estable y ejercitó la rama en desarrollo mediante kits e integración. Esta distinción limita qué mejoras de B se atribuyen al runner que operó la misión.

| Ámbito | Antes · `15fcfd6` | Candidata · `b6c2ba5` |
| --- | --- | --- |
| Lecturas e intentos | Informes con E/S de archivos dentro de la lectura de SQLite. Un cierre podía competir con un informe lento. | Informe desde una instantánea materializada, comprobación de archivos fuera de la lectura y regresión contra doble ejecución. |
| Integridad del handoff | Hashes y bloqueo probado con adaptadores. V.2 mantuvo vigentes los insumos. | Comprobaciones antes de lanzar y tras recoger salidas, causa `evidence` explícita y A2 real reproducido. Queda una ventana entre comprobación y acción. |
| Procesos, plan y cuota | Supervisor Windows y admisión existentes. La auditoría reprodujo un cierre ambiguo y fallos de alta. | Bloqueo ante efecto incierto de timeout no idempotente, espera acotada de señal de raíz, validación previa de política de cuota y reserva del ID Codex `all` para el selector. |
| Operación y versión | V.2 ejercitó un laboratorio de siete tareas. El runtime seguía declarando `0.3.0`. | Misión operativa sobre el propio FORJA y candidata `0.5.0rc1`. El corte da una primera medición de autonomía. No hay un escenario anterior equivalente para medir ahorro humano causal. |

[B-FIX](coordination/RESULT-B-FIX.md), líneas 39–77, `8542804) · [Unificación](../archive/2026-12-11-unificacion-dwforge-1112/coordination/V-RESULTADO.md), líneas 35–54, `19a51af` · [Candidata](../../../docs/RELEASE-v0.5.0-rc.1.md), líneas 18–72, `b6c2ba5`.

## Commits y punto de vuelta

- **Base y rollback.** `15fcfd6` es el merge de la unificación y el destino del tag local `pre-estabilizacion-20261211`, verificado por Git. `31efd08` abre la misión y es la base registrada del encargo. `77f9f34` fija los briefs de C.
- **Kits y primeras rondas.** `082ef69`, `6e7f54e`, `1fb1bbe` y `d93062b` cubren A1 y su diagnóstico. `1b766f9` y `15b5ed7` cubren el kit y la primera integración A2.
- **Auditoría y estudios.** `160a274` (B-AUD), `3aebced` (C-PREP), `55474ba` (C), `c29e469` (D) y `bbd83a7` (CAP).
- **Corrección y candidata.** `8542804` (B-FIX), `1e2e278` (A1-RUN3), `afd6cc9` (A2-RUN3) y `b6c2ba5` (F). El commit de FINAL corresponde al flujo `I-FINAL2`. `main` local seguía en `15fcfd6` al corte de Git. La vuelta de esta candidata sobre una copia de la misión operativa queda por ensayar. [Procedimiento](../../../docs/MISSIONS.md#pausa-y-vuelta-a-la-versión-estable)

## Resultados de pruebas

| Ejecución | Resultado y alcance |
| --- | --- |
| Preflight sobre la unificación | 193 casos de suite reportados con 3 omisiones justificadas por privilegio de enlaces simbólicos en Windows. OpenSpec 6/6. Los casos fueron `test_rejects_handoff_symlink_outside_project`, `test_rejects_actual_link_outside_task_scope` y `test_reported_obsolete_on_path_redirection`. [P0](evidence/P0-PREFLIGHT.md), líneas 11–15, `082ef69`. |
| Integraciones B-FIX, A1-RUN3, A2-RUN3 y F | Cada una registró 218 ejecutadas, 3 omitidas, 215 superadas y salida 0. OpenSpec estricto dio 6/6. El SHA-256 de `INTEGRACION-F.txt` coincide con la referencia del handoff recibido por FINAL2. [B-FIX](evidence/INTEGRACION-B-FIX.txt) · [A1](evidence/INTEGRACION-A1-RUN3.txt) · [A2](evidence/INTEGRACION-A2-RUN3.txt) · [F](evidence/INTEGRACION-F.txt), todos línea 1. |
| FINAL dentro del sandbox | `python -B -X utf8 -m unittest discover -s tests -t .`: 218 casos, 6 omitidos y 3 errores en dos pruebas de subprocesos de cuota. `test_silent_process_times_out` agotó la espera y tuvo un error adicional de limpieza (`WinError 32`). `test_version_timeout_kills_grandchild_through_shim` agotó la espera. La comprobación de integración de FINAL sigue pendiente. |
| FINAL dentro del sandbox, corrida acotada | Mismo descubrimiento con exclusión explícita de esos dos métodos: 216 casos, 6 omitidos, salida 0. |
| Expediente consultado por FINAL | SQLite `quick_check` devolvió `ok` y `foreign_key_check` devolvió cero filas. OpenSpec estricto 6/6. El estado de partida del worktree ya incluía un gitlink de A2 con archivos no rastreados en su repositorio anidado. Su commit sigue siendo el registrado en el árbol. |

## Métricas de autonomía y consumo

[HECHO] Se abrió `D:\dev\forja-misiones\estabilizacion-v050\mission.sqlite3` mediante URI `mode=ro` y se consultó su estado en una transacción de lectura. El corte común usa `event.seq <= 180` y `driver.log:1–122`, que termina con el inicio del ciclo que admitió FINAL2. Se agregó telemetría de la misión y se dejaron los registros privados fuera de Git.

| Medida | Resultado al corte | Cálculo o alcance |
| --- | --- | --- |
| Plan y estado | 51 tareas, 55 dependencias, 35 completadas, 12 canceladas, 1 fallida, 1 en curso, 2 pendientes. | `task` y `dependency`. La replanificación conserva las tareas canceladas y sus sucesoras. FINAL2 estaba en curso, I-FINAL2 y Q2 pendientes. |
| Duración total observada | **6 h 31 min 49 s** desde el alta inicial. **6 h 31 min 32 s** desde el primer ciclo. | `event.at` 1 → 180 (11/12 19:57:28,557 → 12/12 02:29:17,644 UTC). El primer ciclo es `driver.log:1` (11/12 20:57:46 Madrid). El tiempo de preflight anterior y el cierre después del corte quedan fuera de estas duraciones. |
| Trabajo efectivo automático en pared | **1 h 47 min 09 s**. | Unión de intervalos `attempt.started_at` → `finished_at` de 35 intentos automáticos cerrados, incluidos dos fallidos. Pico de 2 simultáneos y 17 min 29,14 s solapados. |
| Tiempo acumulado por ejecutor | **2 h 04 min 38,26 s**: 1 h 47 min 26,93 s Codex y 17 min 11,33 s shell. | Suma de intervalos cerrados. Los dos intentos manuales tienen inicio y fin idénticos al registrar el cierre. El tiempo efectivo de Claude, CPU, memoria y coste monetario no son medibles con estas fuentes. |
| Espera registrada por cuota | **4 h 40 min 44 s** (71,6 % del total desde el alta). | 28 pares `ESPERA_CUOTA inicio/fin`: A1-FIX, 4 y 40 min 08 s (líneas 6–19); B-FIX2, 24 y 4 h 00 min 36 s (líneas 28–121). En SQLite los tramos íntegros bloqueado → pendiente suman 4 h 41 min 24 s (eventos 75→76 y 153→154), e incluyen comprobaciones entre esperas. Transcurrieron 1 h 51 min 05 s fuera de las esperas explícitas, de los que unos 3 min 56 s quedan fuera de la unión de intentos y sin atribución a trabajo humano. |
| Admisión de Codex y cuota | 15 admisiones con código 0 y observación fresca `codex-app-server`, incluida FINAL2. Dos bloqueos con código 1 por reserva de QA. | `attempt.quota_json` y `event` 75 y 153. P0 deja constancia de la consulta de ambas cuentas y los umbrales vigentes. Las observaciones de ventanas de suscripción no permiten atribuir a esta misión el gasto de cuenta ni medir en continuo la reserva manual de Claude. |
| Tokens observados de Codex | **33.519.123** entrada, **32.101.888** cacheados, **1.417.235** sin caché, **267.172** salida, **57.426** razonamiento. | `attempt.usage_json` de los 14 intentos Codex cerrados (14/14 con los cuatro contadores). Entrada sin caché = entrada − caché. El razonamiento está incluido en la salida. El uso de FINAL2 y el de Claude fuera de estos intentos queda desconocido. Las cifras no equivalen a cuota de suscripción. |
| Intentos y fallos de cola | 38 intentos: 35 completados, 2 fallidos y 1 en curso. Cero interrumpidos registrados. | `attempt` por estado. Dos fallos shell de A1-RUN, salida 2. El segundo agotó el reintento. Los veredictos de los kits se leen en sus propios artefactos, aunque el wrapper shell haya cerrado con 0. |
| Salidas del driver | 32 inicios de ciclo, 31 salidas observadas (28 con 2 y 3 con 1), 2 paradas y 1 continuación por progreso. | `driver.log:1–122`. Código del ciclo y estado del intento miden cosas distintas. El último ciclo aún no tenía salida al corte. |

### Intervenciones humanas y recuperaciones

- [HECHO] **Dirección:** una orden inicial documentada en el repositorio. SQLite y el log contienen **0 intervenciones posteriores atribuibles explícitamente a Dirección**. Los dos registros carecen de un campo que identifique a la persona que ordenó cada acción de operador. El total que pudo ocurrir fuera de esos registros queda desconocido. [Orden](coordination/ORDEN-DIRECCION.md), líneas 1–15, 147–167, `31efd08`.
- [HECHO] **Claude:** dos cierres manuales comprobados, P0 (evento 34) y REV-B (147), con dos evidencias de autoridad `forja:operador`. Q2 seguía pendiente. Los tiempos de esos intentos miden el acto de registrar el cierre. [P0](evidence/P0-PREFLIGHT.md) · [REV-B](research/B/APROBACION.md).
- [HECHO] **Acciones de operador visibles:** alta inicial de 32 tareas (eventos 1–32); una replanificación con 12 cancelaciones y 15 altas (47–73); y otra ampliación de cuatro tareas para los ensayos A1/A2 (148–151). El driver volvió a arrancar tras dos paradas, entre las líneas 3→4 y 25→26. [INFERENCIA] La secuencia y el handoff hacen consistente atribuir los dos cambios de plan y los dos reinicios al rol de coordinación de Claude. El registro no autentica el autor del comando ni permite contar estos cinco hechos de planificación y arranque como sesiones humanas independientes. La reanudación por cuota de los eventos 76 y 154 está etiquetada como acción del driver.
- [HECHO] **Recuperaciones:** un reintento automático de A1-RUN falló de nuevo. El operador replanificó esa rama y consiguió evidencia funcional en A1-RUN3 con el criterio de aislamiento todavía abierto. A2 pasó tras corregir la ubicación de la base temporal y la lectura CRLF del kit. El driver reanudó automáticamente las dos tareas que esperaban por cuota y ambas completaron. El recorrido A2 real, en una base de ensayo distinta, también recuperó X/Y tras restaurar el insumo y resolver el bloqueo.

[INFERENCIA] Se observó autonomía para despachar trabajo, integrar entregas rutinarias y esperar cuota. De los 35 cierres, 33 (94,3 %) pasaron por ejecutores automáticos. Esa proporción describe el ejecutor del cierre. La coordinación, replanificación y revisión de Claude fueron necesarias y su tiempo total no quedó instrumentado.

## Capacidades implementadas, verificadas y pendientes

| Estado | Resultado |
| --- | --- |
| Implementadas | Seis correcciones del motor, dos ajustes de kits y preparación de la candidata. Se mantienen los handoffs por referencia y el flujo de revisión manual. |
| Verificadas | 15 criterios en los recorridos acotados de la matriz, A2 7/7, correcciones B cubiertas por regresiones y suite externa de F, y ejecución operativa observada hasta FINAL2. |
| Pendientes | Cierre de FINAL2/I-FINAL2/Q2, una segunda pareja válida de C, rollback de la candidata con una copia operativa y conciliación de consumidores del legado. |
| Bloqueadas en el entorno ensayado | Calificación integral de A1: los dos procesos de prueba restringidos no arrancaron. Falta traza nativa de E/S y una pasada con DW Forge inaccesible a nivel de SO. Las tres pruebas de enlaces simbólicos requieren el privilegio correspondiente para ejecutar sus rutas. |
| Descartadas para esta candidata | Incorporación de FTS5, GraphRAG, LangGraph, Neo4j y recuperación automática de las capacidades legadas. |
| Requieren autorización | Uso en RP2, publicación de la candidata, retirada definitiva de DW Forge y cualquier piloto automático de Claude. |

## Criterios de aceptación de Dirección (§12)

| Nº | Estado al corte |
| --- | --- |
| 1. Independencia | Parcial. Demostrada funcionalmente para el recorrido Python auditado. Falta aislamiento a nivel de SO y traza integral. |
| 2. Validación real pendiente o justificada | A2 7/7, A3 auditado, A1 pendiente con límite y causa documentados. |
| 3. Pruebas existentes | Verde en la última integración F. FINAL reproduce los errores de entorno dentro del sandbox. Integración FINAL pendiente. |
| 4. Omisiones justificadas | Tres casos de enlaces simbólicos justificados en el entorno integrador. El resultado del sandbox conserva sus seis omisiones y tres errores. |
| 5. Defectos relevantes | Ocho cambios aprobados con regresiones y suite de integración. Las brechas de entorno y las limitaciones de diseño están registradas. |
| 6. Misión operativa | Evidencia real disponible hasta el evento 180. La aceptación todavía está pendiente en Q2. |
| 7. Investigación de Claude | Entregada. La activación queda sujeta a revisión y autorización. |
| 8. Consumo de contexto | Experimento entregado con conclusión inconclusa y limitación demostrada. Una de dos parejas perdió elegibilidad protocolaria. Queda formalmente pendiente otra pareja válida. |
| 9. Candidata preparada | F integrada en la rama, candidata local sin publicación. |
| 10. Decisión informada | Informe, matriz, inventario y camino de rollback disponibles. La autorización y el alcance del piloto corresponden a Dirección. |

## Riesgos y decisiones de Dirección

- **Aislamiento y retirada.** Completar A1 en un entorno autorizado con traza nativa, DW Forge inaccesible y el árbol que incluye Codex. Conciliar disparadores, consumidores, referencias y copias conforme al inventario antes de decidir una retirada. P0 registró RP2 y DW Forge limpios. FINAL recibió `Permission denied` al intentar actualizar esa observación desde el sandbox.
- **Integridad y efectos.** Permanece el intervalo entre el cotejo y el inicio o cierre. Un cambio tardío, un timeout no idempotente o un cierre de árbol incierto requieren reconciliación por el operador. La primera migración real y una recuperación por corte eléctrico durante el respaldo quedan por cualificar. [Limitaciones](../../../docs/RELEASE-v0.5.0-rc.1.md#limitaciones-y-deuda-técnica)
- **Operación del Sprint 4.** [PROPUESTA] Condicionar el piloto a que Claude acepte en Q2 un SHA exacto tras repetir la suite externa y OpenSpec, que Dirección autorice un bloque acotado y reversible y que exista un rollback ensayado desde una copia. Mantener a Claude como coordinador y cierre manual, con reservas vigentes y revisión de cambios y bloqueos antes de integrar. Aplazar cualquier uso desatendido de producción hasta cerrar A1 y las comprobaciones operativas del piloto.
- **Publicación y evolución.** Dirección decide por separado si publica la candidata, si autoriza el ensayo de aislamiento requerido para la retirada y si financia con cuota otro par de contexto o un piloto de Claude. Mantener en custodia el legado hasta que se tome y ejecute la decisión de retirada.

## Aceptación técnica y recomendación final del coordinador

[HECHO] Q2 aceptada por Claude Code el 12/12/2026 a las 03:50. Detalle en
[evidence/Q-ACEPTACION.md](evidence/Q-ACEPTACION.md): 218 pruebas OK y 3 omitidas justificadas;
OpenSpec 6/6; A2 7/7 real; A1 con independencia funcional demostrada y aislamiento de SO no
demostrado; rollback de la candidata ensayado en un clon (el revert deja el árbol idéntico a
`15fcfd6`).

**Recomendación: GO CON CONDICIONES**: piloto supervisado en el Sprint 4 de RP2, con
autorización de Dirección, Claude coordinando con cierres manuales, sin ejecución desatendida en
producción ni retirada de DW Forge hasta cerrar A1 a nivel de SO, y rollback disponible.
