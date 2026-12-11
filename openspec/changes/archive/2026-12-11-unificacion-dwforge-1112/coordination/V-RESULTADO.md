# V · Validación integral de la unificación

[HECHO] V.1 y V.2 usaron el mismo caso de investigación aislado. V.1 usó el runner
`8312736` con cuota y sesiones sintéticas. V.2 usó ese mismo SHA con tres intentos
Codex reales y el cierre manual de Claude. El Git del caso real era
`6197e4134812344e21413907986d71526080bb4f`. CLOSE volvió a leer su base, eventos,
capturas y handoffs privados y contrastó los hashes de las siete evidencias.
`V2-EJECUCION.md:1–44` @ `91324d4` · `tests/test_mission_workflow.py` @ `8312736`.

## Los 16 puntos de Dirección

Los números remiten a `tasks.md` §10. Las líneas de V.1 se refieren a
`tests/test_mission_workflow.py` @ `8312736`, y los pasos V.2 a
`V2-EJECUCION.md:12–44` @ `91324d4`, con la SQLite y las salidas privadas del ensayo.

| Nº y criterio | Estado | V.1 · ensayo controlado | V.2 · ejecución real |
| --- | --- | --- | --- |
| 1. Registrar misión | DEMOSTRADO | `:232`, `init`, reapertura y contraste de raíz, base y configuración. | `validacion-v2` reabierta. ID, raíz, SHA, política y dos slots coinciden con el manifiesto. |
| 2. Descomponer tareas | DEMOSTRADO | `:232`, `add` y `status` comparan el plan con siete tareas. | Las siete tareas A, B, M, C, W, T, R constan en SQLite y acabaron `completed`. |
| 3. Dependencias | DEMOSTRADO | `:232`, aristas exactas y lote cíclico rechazado sin cambios. | Se releyeron A/B → M → C → W y T → R en SQLite. El control de ciclo corresponde a V.1. |
| 4. Asignar agentes | DEMOSTRADO | `:232`, ejecutor y agente de cada tarea comprobados. | A/B/C Codex, M Claude/manual, W/T/R shell. Confirmado por intentos y la autoridad de las evidencias. |
| 5. Controlar cuotas | DEMOSTRADO | `:325`, códigos 1 y 2 sin lanzamiento ni intento. | Tres admisiones con código 0 y fuente fresca `codex-app-server`, a las 18:05:59, 18:06:01 y 18:07:13 de Madrid. La intervención manual de Claude se hizo con autoridad vigente y sobre su reserva autorizada, según el operador. |
| 6. Paralelismo | DEMOSTRADO | `:232` y `:325`, barrera con límite dos y control serial con límite uno. | A y B con raíces disjuntas y 15,19 s de solapamiento según SQLite. |
| 7. Orden de dependencias | DEMOSTRADO | `:232`, intervalos y secuencias de eventos. | A/B cerraron en eventos 26/27, M en 29, C en 32 y W en 35. Los intervalos confirman cada precedencia. |
| 8. Resultados y evidencias | DEMOSTRADO | `:232`, enlaces de intento, SHA, hashes y captura sintética. | Siete digests de evidencia y tres SHA-256 de stdout recalculados. Cada JSONL contiene `turn.completed` con uso concordante con SQLite. |
| 9. Error y reintento | DEMOSTRADO | `:232` y `:399`, T se recupera y el control agotado conserva estado terminal sin tercero. | T registró `failed` con código 23 y segundo intento `completed` con 0. |
| 10. Bloqueo por insumo obsoleto | PARCIAL | `:351`, marca obsoleta, bloqueo global con otra tarea lista y resolución tras restaurar la referencia. | [NO VERIFICADO] El recorrido real mantuvo insumos vigentes y no repitió este control. |
| 11. Pausa y reanudación | DEMOSTRADO | `:373`, T en vuelo, drenaje y reapertura sin lanzar hasta `run`. | Pausa en evento 10, T drenado con recibo `ended`, reanudación en 12 y nueva admisión en 14. |
| 12. Recuperar interrupción | DEMOSTRADO | `:409`, cierre del árbol, recuperaciones idempotente y no idempotente, y rechazo de entrega tardía. | El operador terminó el runner con R activo. El recibo del intento 1 registra `ended`; R quedó `interrupted` y el intento 2 terminó. Los controles no idempotente y tardío son de V.1. |
| 13. Transferir contexto | DEMOSTRADO | `:232`, hashes de A/B y M, verificación del handoff consumido por C y ausencia de `intruso.txt`. | Handoff de M con dos referencias `current` de A/B. Handoff de C con referencia `current` de M, `forja:operador`. Los vínculos A/B → M y M → C constan en los intentos. El archivo de la orden incrustada no apareció. |
| 14. Validar resultados | DEMOSTRADO | `:232` y `:450`, W emite evidencia y rechaza una salida íntegra pero incorrecta. | W se ejecutó y su evidencia verificada acredita la validación. Antes de M, `fixture.py conciliar` detectó que B citó una ruta distinta de la exigida. Claude resolvió la ambigüedad mediante la decisión manual del kit, con los criterios congelados intactos. |
| 15. Handoff de Dirección | PARCIAL | `:232`, informe con secuencia, estados, causas, evidencias y contadores conocidos/desconocidos. | `report` produjo `V2.md` con evento 35, visible en PowerShell 5.1 con la lectura UTF-8. Queda el handoff final de Dirección a cargo del coordinador. |
| 16. Independencia de DW Forge | PARCIAL | `:471`, guardia Python sobre rutas, importaciones y procesos, con tres controles negativos de lectura/importación/lanzamiento contra una ruta sintética. | El laboratorio operó sin rutas de DW Forge en el caso. [NO VERIFICADO] Falta una traza nativa de E/S del árbol completo, incluidos los intentos de apertura fallidos. |

## FORJA estable y rama de unificación

| Ámbito | Antes · `02993fc` | Después · `8312736` con corrección CLOSE pendiente de commit |
| --- | --- | --- |
| Admisión y ejecución | Quota Monitor y coordinación mediante archivos, reservas y launches manuales. | `forja mission` añade SQLite por misión, DAG y admisión finita con cuota y concesión explícita de Codex. Claude mantiene la vía manual. |
| Estado y continuidad | «Misión activa», Git y evidencia consultada por el coordinador. | Conserva las autoridades de «Misión activa» y Git. SQLite persiste tareas, intentos y eventos. `handoff` y `report` enlazan evidencias con SHA, autoridad y vigencia. |
| Pausa y fallos | La continuidad se reconstruye desde handoff, Git y comprobaciones del operador. | Pausa persistente, drenaje, recibo de cierre y recuperación condicionada. CLOSE corrige el falso incierto cuando el Job ya está vacío. |
| Independencia | El checkout estable conserva cuota y coordinación manual. | El recorrido de FORJA no incorpora DW Forge. Sigue pendiente demostrar con traza nativa la independencia del árbol real de V.2. |
| Vuelta a estable | Tag local `pre-unificacion-20261211` sobre `02993fc`. | Clon local desde bundle del worktree, restauración del tag, cuota offline con muestra sintética y reapertura del respaldo de misión con el lector compatible. [Procedimiento](../../../../docs/MISSIONS.md#pausa-y-vuelta-a-la-versión-estable) |

[HECHO] En almacenamiento temporal, el ensayo usó `git bundle create` con `HEAD`
y el tag, `git clone --no-checkout` del bundle y `git checkout --detach
pre-unificacion-20261211` en el clon. El HEAD restaurado fue
`02993fc9c4c4b0a3f3596c5bafd7248a55f260f2`. `quota status --offline --json` de ese
checkout leyó la caché sintética con el contrato `forja.quota/1`. El ensayo con
evidencia usó el kit `--shell-only`, los marcadores `t/seguir` y `r/seguir` y una
pausa tras drenar. El respaldo conservó cuatro evidencias, handoff e informe con
hashes coincidentes. `integrity_check` dio `ok`, `foreign_key_check` quedó vacío y
`status --json` confirmó misma identidad, pausa y secuencia 23 tras la restauración,
usando el lector con cola para consultar la copia.

## Consumo observado

| V.2 · Codex | Entrada | En caché | Sin caché | Salida | Razonamiento | Duración de intento SQLite |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 82.402 | 70.016 | 12.386 | 338 | 0 | 17,44 s |
| B | 82.493 | 70.272 | 12.221 | 257 | 0 | 15,38 s |
| C | 111.604 | 98.304 | 13.300 | 408 | 9 | 27,57 s |
| Total V.2 | 276.499 | 238.592 | 37.907 | 1.003 | 9 | 60,39 s acumulados |

[HECHO] V.2 usó 3 de 3 lanzamientos Codex concedidos y 0 fallos Codex. E usó 3 de
4 lanzamientos, con un timeout y ningún reintento. Los dos intentos E con contador
acumularon 924.367 tokens de entrada, 830.592 en caché, 93.775 sin caché, 9.853 de
salida y 386 de razonamiento. El uso del tercer intento E y del cierre manual M
queda desconocido. La suma temporal de V.2 agrega intentos solapados. La cuota de
suscripción es una observación de ventana agregada. [Medición E](E-RESULTADO.md)

## Estado de entrega

- [HECHO] 13 puntos demostrados y 3 parciales. El rollback desde copia se ensayó
  después de E, según la secuencia operativa que dejó el coordinador. La investigación
  de retiro reutiliza A y distingue recursos conciliables de verificaciones del host
  pendientes. [Inventario](V-INVENTARIO-RETIRADA.md)
- [HECHO] La regresión focal de CLOSE y los 16 puntos del ensayo sintético terminaron
  en verde (22 pruebas). La suite completa en sandbox reprodujo tres errores de dos
  pruebas preexistentes de cierre de subprocesos de cuota. La suite sin esos dos
  casos ejecutó 191 pruebas, con seis omitidas y resultado OK.
- [HECHO] E se cerró como inconclusa. Sigue vigente el procedimiento previo de
  relevo. [Resultado E](E-RESULTADO.md)
- [NO VERIFICADO] Aprobación técnica de Claude del cambio de CLOSE, suite completa
  externa, traza nativa y handoff a Dirección. La validación integral y el cierre
  de V.4 siguen pendientes. Dirección conserva la decisión de retirada y publicación.
