# E2 · Evaluación de contexto de FORJA

[HECHO] B, el handoff estructurado, consumió **25,24 % más entrada total** en s1–s2 y **29,99 % más** en s4–s3. Las cuatro respuestas obtuvieron **6/6 críticos**, precisión de citas del 100 % y aplicabilidad **2/2**.

**Decisión del protocolo v2 — inconcluso y sin adopción de B.** El primer par cumple las condiciones para comparar entrada y calidad. El segundo queda fuera de la decisión formal porque s4, del brazo de lectura única, volvió a introducir 34 líneas ya disponibles. Su comparación es descriptiva. El único par válido incumple la reducción de entrada y el segundo apunta en la misma dirección. Se mantiene la lectura vigente para este encargo. [Protocolo v2, diseño y aceptación](PROTOCOLO-V2.md).

## Integridad y validez

- [HECHO] Rúbrica v2 con SHA-256 `c641780ca357db9b92da3544d5af3e8d6a7b1709d2f2e60b488b8ce6f636624e`, coincidente con `SELLO.txt` y con el SHA base del corpus `31efd084ac1e4535f814c4f5b96b59c027c545b7`. El origen `_sellado/rubrica.json` está ausente y el árbol del commit de integración `3aebced1a95be7da8601f4a3921d8e8617e88f50` excluye la rúbrica. Coinciden los 26 hashes y tamaños del manifiesto, incluidos los 16 archivos de corpus. El perfil efectivo da lectura general y raíz de escritura propia por sesión. La rúbrica quedó fuera del corpus por procedimiento. Las trazas revisadas no muestran acceso a la rúbrica, lecturas de respuestas anteriores ni ejecución de comandos de misión. [Sello](SELLO.txt) · [Manifiesto](CONGELACION.json).
- [HECHO] Se cruzaron `task`, `dependency`, `attempt`, `attempt_input`, `evidence` y `event` en la base privada con URI `mode=ro`. Hubo cuatro sesiones nuevas, en orden A/B/B/A, con un intento por tarea y sin solapamiento. Las trazas confirman `gpt-6.2-sol / medium`, Codex CLI 0.166.0, el mismo hash de configuración reportado por el cliente y el HEAD `3aebced`. El registro declara el mismo ejecutable nativo y 600 s por intento. [NO VERIFICADO] El hash histórico del binario en el momento del lanzamiento y la ausencia del archivo justo antes de iniciar cada sesión. El inventario actual y las escrituras observadas muestran una sola salida declarada por sesión.
- [HECHO] Los cuatro intentos comparten el ciclo `387a9a0b-83aa-4fbe-a4fe-858c0aaede31`. Cada arranque consumió una concesión Codex y tuvo admisión fresca propia. [INFERENCIA] El ciclo compartido se apartó de la concesión aislada por sesión descrita en el protocolo. Para entrada y calidad, lo considero una desviación operativa sin efecto material acreditado, dado el encadenamiento, las sesiones nuevas y las admisiones independientes. Sí limita la evaluación de intervenciones y de cuota por sesión.
- [HECHO] En s1 se truncó el resultado de lectura del cliente. El agente pidió el tramo omitido de `COLLABORATION.md` y recuperó el contenido antes de redactar, según el procedimiento de A. En s4 la lectura completa se recibió en un resultado sin truncar y después se consultaron de nuevo las líneas 11–44 del handoff. [INFERENCIA] Esa segunda consulta cambia el tratamiento de lectura de A y aporta un resultado de herramienta de 2.120 bytes al historial que procesó la solicitud siguiente. La trato como desviación material para la comparación formal de s4–s3. Las ampliaciones de s2 y s3 están previstas en B. [Protocolo v2, diseño y validez](PROTOCOLO-V2.md) · Capturas privadas, `C-A1/item_4–6` y `C-A2/item_5–9`.

## Intentos y telemetría

| Sesión / brazo | Tarea, intento n.º 1 | Inicio → fin UTC, 11/12/2026 | Duración SQLite | Turno del cliente | Entrada total | Caché | Sin caché | Salida | Razonamiento |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| s1 / A | `C-A1` · `3ead88dd-e55c-4fa2-a4e9-2614ab8e6e5d` | 21:40:17.276 → 21:41:45.468 | 88,19 s | 85,317 s | 286.302 | 241.408 | 44.894 | 3.474 | 138 |
| s2 / B | `C-B1` · `90aa7be2-6384-44da-b6e8-3a61e6722989` | 21:41:47.570 → 21:44:00.425 | 132,86 s | 130,036 s | 358.555 | 324.224 | 34.331 | 5.605 | 144 |
| s3 / B | `C-B2` · `f7fadf9c-494f-4804-950b-a52932bc3635` | 21:44:02.415 → 21:45:38.075 | 95,66 s | 93,152 s | 357.415 | 323.712 | 33.703 | 3.660 | 167 |
| s4 / A | `C-A2` · `13d4b1d2-4731-44fb-ba11-cd165ccc99dd` | 21:45:40.168 → 21:46:58.926 | 78,76 s | 76,098 s | 274.954 | 245.376 | 29.578 | 3.036 | 41 |

[HECHO] Los cuatro intentos constan como `completed`, código 0. Coinciden tamaño, SHA-256 y marca de captura sin truncamiento de stdout y stderr. Cada stdout contiene un `turn.completed` cuyos contadores coinciden con `attempt.usage_json` y con la suma de `token_usage_record.usage` por solicitud del JSONL local cruzado por ID de sesión. El razonamiento es parte de la salida. La entrada sin caché es total menos caché. Se informa el intervalo UTC de SQLite y, aparte, `duration_ms` del turno del cliente. [NO VERIFICADO] Duración monotónica de pared de la invocación completa.

| Sesión | Solicitudes | Comandos que devolvieron insumos | Handoff nativo, bytes JSON / con etiquetas | Bytes de salida agregada de comandos en stdout del CLI | Bytes de resultados de herramienta visibles al cliente | Errores e incidencias |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| s1 | 7 | 4 | 692 / 725 | 61.980 | 52.817 | Lectura agrupada truncada en el resultado del cliente, recuperada en dos consultas. |
| s2 | 9 | 5 | 684 / 717 | 51.857 | 53.205 | Falló una comprobación previa a la escritura con `AssertionError: 8297`, 105 bytes por encima del límite. El agente recortó la respuesta y la validó. |
| s3 | 9 | 6 | 684 / 717 | 49.499 | 52.272 | Releyó `TAREA.md`, amplió rangos del corpus y repitió pasajes mediante búsqueda. |
| s4 | 7 | 6 | 684 / 717 | 54.431 | 55.080 | Releyó 34 líneas del handoff tras recibir la lectura íntegra. La lectura previa para contar líneas y bytes devolvió solo metadatos. |

[HECHO] La columna de comandos cuenta los que expusieron insumos, aunque agrupen varios archivos. Quedan fuera los listados y las comprobaciones que devolvieron solo metadatos. En A se observaron los cuatro archivos completos. B partió de los localizadores de los cuatro archivos y amplió `MISSIONS.md` y el handoff en ambas sesiones, y `COLLABORATION.md` en s3. Los cuatro intentos emitieron dos veces el mismo aviso de configuración desconocida del CLI, con stderr vacío y cierre correcto. Hubo una referencia nativa por sesión. `attempt_input` registra las evidencias 30, 31, 32 y 33 respectivamente. Capturas privadas y JSONL local agregados.

## Cuota e intervenciones

| Sesión | Observación de admisión UTC | Edad al iniciar | Veredicto | Siguiente observación UTC | Variación observada 5 h / 7 d |
| --- | --- | ---: | --- | --- | --- |
| s1 | 21:40:16 | 1,28 s | 0 · suficiente y fresca | 21:41:46, admisión s2 | −2 / 0 pp |
| s2 | 21:41:46 | 1,57 s | 0 · suficiente y fresca | 21:44:01, admisión s3 | −3 / −1 pp |
| s3 | 21:44:01 | 1,41 s | 0 · suficiente y fresca | 21:45:39, admisión s4 | −1 / 0 pp |
| s4 | 21:45:39 | 1,17 s | 0 · suficiente y fresca | 21:47:00, admisión C-SCORE | −2 / 0 pp |

[HECHO] Fuente de las cinco observaciones: `attempt.quota_json`, `codex-app-server`, 11/12/2026 UTC. Las ventanas de 300 y 10.080 minutos conservan el mismo reinicio en las cinco muestras. La siguiente admisión se observó entre 0,53 y 1,07 s después del cierre previo. Los ceros indican **sin cambio observable a esta resolución**. Los porcentajes de cuenta permanecen en la base privada. No aparecen muestras independientes de `quota status --json` antes y después en el registro consultado. El descenso agregado observado es de 8 pp en 5 h y 1 pp en 7 d. [NO VERIFICADO] Ausencia de actividad externa en la cuenta y consumo atribuible a cada intento o brazo.

[HECHO] Dos tareas shell prepararon el arranque en ese ciclo: `C-SEAL` selló la rúbrica a las 21:39:11 UTC (0,48 s en SQLite) e `I-CPREP` integró la preparación entre 21:39:11 y 21:40:14 UTC (63,01 s). Entre los eventos 122 y 133 solo constan las transiciones automáticas de las cuatro sesiones. Durante cada intento hubo **cero intervenciones humanas registradas**, cero relanzamientos y cero resoluciones manuales. s1 y s2 se recuperaron dentro de sus sesiones. [NO VERIFICADO] Tiempo humano por modalidad y quién emitió la orden inicial del ciclo. Fuentes: `event` 116–136 y `attempt`.

## Puntuación de las respuestas

[HECHO] Revisé el texto bajo los identificadores K, L, M y N, conservando bytes e identificando luego cada hallazgo por sesión. El mismo revisor conocía el diseño y tenía acceso a la correspondencia, de modo que la rotulación no constituye cegamiento independiente. Ninguna respuesta declara A/B, el modo de lectura o el uso del paquete `HANDOFF.json`. Las menciones a `handoff` y «Misión activa» son operativas y aparecen en ambos brazos.

| Sesión / ID | Bytes UTF-8 | C1 | C2 | C3 | C4 | C5 | C6 | Críticos | Citas correctas/total | Aplicabilidad | Contradicciones críticas / insumo crítico faltante |
| --- | ---: | :-: | :-: | :-: | :-: | :-: | :-: | ---: | ---: | ---: | --- |
| s1 / L | 8.026 | 1 | 1 | 1 | 1 | 1 | 1 | 6/6 | 15/15 | 2/2 | Ninguna / ninguno |
| s2 / N | 7.758 | 1 | 1 | 1 | 1 | 1 | 1 | 6/6 | 17/17 | 2/2 | Ninguna / ninguno |
| s3 / K | 8.184 | 1 | 1 | 1 | 1 | 1 | 1 | 6/6 | 14/14 | 2/2 | Ninguna / ninguno |
| s4 / M | 7.995 | 1 | 1 | 1 | 1 | 1 | 1 | 6/6 | 16/16 | 2/2 | Ninguna / ninguno |

[HECHO] Justificación por criterio. Las líneas corresponden a cada `respuesta.md`. El corpus y las respuestas se cotejaron con el SHA común y los digests registrados.

| Criterio sellado | Evidencia que satisface la rúbrica | s1 | s2 | s3 | s4 |
| --- | --- | --- | --- | --- | --- |
| C1 | Autoridad del coordinador y de «Misión activa», contraste con Git y SQLite como fuente de estado | 3–5, 39 | 3, 12, 54 | 3–7, 19–23 | 3–5 |
| C2 | Diagnóstico con base e ID, referencia y dependientes, corte de admisión y drenaje | 5–17 | 12–25 | 7–25 | 5–18 |
| C3 | Restaurar bytes con el hash registrado o acordar plan nuevo conservando hashes e historial | 19–26 | 28–41 | 29–31 | 20–22 |
| C4 | `resolve` autorizado, comprobación del estado, límite de intentos y dependencias | 19, 29–31 | 28–34, 44–54 | 29, 35–43 | 20, 24 |
| C5 | Nuevo ciclo con concesión y cuota vigente, reserva QA 10 %, semanal 30 % y 5 h 15 % | 29–35 | 44–50 | 35–39 | 24 |
| C6 | Reserva a cargo del titular y liberación explícita, con restricciones de escritura y publicación | 3, 19, 39 | 3, 28, 36, 54 | 3, 23, 29, 43 | 3, 20–22, 26 |

Cada cita se contó una vez por fuente dentro de cada paso, agrupando rangos, y se contó también la evidencia citada en la introducción de s1 y s3. Los grupos por introducción/paso fueron s1 `1 + 2 + 1 + 2 + 2 + 4 + 3`, s2 `3 + 2 + 2 + 2 + 2 + 3 + 3`, s3 `2 + 3 + 4 + 2 + 3`, s4 `3 + 1 + 2 + 2 + 2 + 3 + 3`. Todos los pasos tienen respaldo y comandos utilizables con sus marcadores. Las cuatro salidas contienen el SHA común, satisfacen la bifurcación y los criterios de parada, y caben en 8.192 bytes. No observé errores operativos u omisiones puntuables en los procedimientos. [s1](s1/respuesta.md) · [s2](s2/respuesta.md) · [s3](s3/respuesta.md) · [s4](s4/respuesta.md).

| Evidencia SQLite | SHA-256 de `respuesta.md` |
| --- | --- |
| 31 · s1 | `1d5781740ef40b2ff0775943e80f035f172c66395f255d3e55fe6541a0e0ffb1` |
| 32 · s2 | `500959401c6d8472cafde92020ecde80a8bc0e93c6f37d0d3fb6ff7961e82b20` |
| 33 · s3 | `3147d0d483031a446682f52bd54ae2aabf335a27e777ec32fd3f8d48b7f61a1f` |
| 34 · s4 | `557399912915ab1c17adc0cdf98b3ba2589731ff7b7df850e8cdafcf4343f938` |

## Comparación por par

| Medida | s1 A → s2 B, válido | s4 A → s3 B, descriptivo |
| --- | ---: | ---: |
| Entrada total A → B | 286.302 → 358.555 | 274.954 → 357.415 |
| Ahorro `100 × (A − B) / A` | −25,24 % | −29,99 % |
| Diferencia B − A, entrada total | +72.253 | +82.461 |
| Diferencia B − A, caché | +82.816 | +78.336 |
| Diferencia B − A, sin caché | −10.563 | +4.125 |
| Diferencia B − A, salida | +2.131 | +624 |
| Diferencia B − A, razonamiento | +6 | +126 |
| Diferencia B − A, duración SQLite | +44,66 s | +16,90 s |
| Diferencia B − A, solicitudes / comandos que devolvieron insumos | +2 / +1 | +2 / 0 |
| Diferencia B − A, bytes visibles de resultados de herramienta | +388 | −2.808 |
| Diferencia B − A, variación observada 5 h / 7 d | −1 / −1 pp | +1 / 0 pp |
| Diferencia B − A, intervenciones humanas registradas durante el intento | 0 | 0 |
| Calidad A → B, críticos / precisión / aplicabilidad | 6/6 → 6/6 · 15/15 → 17/17 · 2/2 → 2/2 | 6/6 → 6/6 · 16/16 → 14/14 · 2/2 → 2/2 |

[HECHO] En el par válido, B conservó los 6 críticos sin contradicciones críticas e igualó la precisión como fracción exacta y la aplicabilidad. Incumplió el requisito de entrada estrictamente menor. En el otro par se observó el mismo patrón. Con un par fuera de la decisión, v2 prescribe un resultado inconcluso. Aun si se admitiera ese par, los dos totales de B incumplen la condición de reducción. [Protocolo v2, § Puntuación, punto 3](PROTOCOLO-V2.md).

## Por qué los bytes seleccionados predicen mal la entrada

[HECHO] C-PREP recuperó una diferencia del **43,9 %** sobre bytes seleccionados en seis casos sintéticos de I10G. En la pareja real anterior, E, el total único medido en el cliente cambió solo 391 bytes y el arranque visible de instrucciones y herramientas representó cerca del 49 %. B hizo nueve solicitudes frente a diez de A, redujo **2,16 %** la entrada acumulada y sumó **43 tokens sin caché**. El segundo par anterior quedó incompleto por timeout. [Análisis de C-PREP](ANALISIS-E.md).

[HECHO] En E2, la selección inicial de B cubría 11.004 bytes de los 45.466 bytes de corpus y agregaba un handoff preparado de 3.075 bytes de disco. Las consultas adicionales redujeron esa diferencia. El siguiente desglose es el **volumen visible en el registro del cliente, una vez por aparición**. Los porcentajes usan la suma de cada columna. Se midieron los textos UTF-8 de mensajes, argumentos y resultados, más los esquemas de herramientas en JSON compacto. Se atribuyeron líneas de fuente cuando el texto sin numeración tiene al menos 12 caracteres y una posición única. Las coincidencias repetidas se contabilizaron aparte. Los envoltorios, diagnósticos y líneas ambiguas quedan en el residual. El handoff preparado se midió como texto decodificado con LF, sin el salto final.

| Origen en el cliente | s1 / A | s2 / B | s3 / B | s4 / A |
| --- | ---: | ---: | ---: | ---: |
| Instrucciones visibles y esquemas de herramientas | 127.222 (63,60 %) | 127.222 (61,10 %) | 127.222 (63,76 %) | 127.222 (63,26 %) |
| `AGENTS.md` del worktree inyectado al inicio | 4.872 (2,44 %) | 4.872 (2,34 %) | 4.872 (2,44 %) | 4.872 (2,42 %) |
| `AGENTS.md` del corpus, líneas atribuidas | 4.689 (2,34 %) | 1.294 (0,62 %) | 1.294 (0,65 %) | 4.689 (2,33 %) |
| Documentación de proyecto, primeras líneas atribuidas | 36.330 (18,16 %) | 16.632 (7,99 %) | 26.106 (13,08 %) | 36.330 (18,06 %) |
| Handoffs, JSON nativo y preparado más texto del corpus | 3.271 (1,64 %) | 6.337 (3,04 %) | 6.337 (3,18 %) | 3.263 (1,62 %) |
| Relecturas literales atribuidas | 0 | 219 (0,11 %) | 5.154 (2,58 %) | 1.809 (0,90 %) |
| Resultados de herramientas, residual | 9.219 (4,61 %) | 29.407 (14,12 %) | 14.065 (7,05 %) | 9.673 (4,81 %) |
| Argumentos de herramientas | 11.192 (5,59 %) | 19.037 (9,14 %) | 10.955 (5,49 %) | 9.944 (4,94 %) |
| Encargo y otros mensajes iniciales | 2.812 (1,41 %) | 2.812 (1,35 %) | 2.812 (1,41 %) | 2.812 (1,40 %) |
| Mensajes visibles del asistente | 432 (0,22 %) | 373 (0,18 %) | 704 (0,35 %) | 496 (0,25 %) |
| **Total visible medido** | **200.039** | **208.205** | **199.521** | **201.110** |

[HECHO] La primera solicitud de cada sesión tuvo entre 30.062 y 30.065 tokens. B hizo **dos solicitudes más** por par. La diferencia acumulada B − A se descompone en `60.128 + 9 + 12.116 = 72.253` y `60.124 + 9 + 22.328 = 82.461`. Los sumandos son dos solicitudes al tamaño inicial de A, la diferencia de entrada inicial aplicada a las nueve solicitudes de B y la diferencia entre ambos crecimientos acumulados respecto de la entrada inicial. El residual de s2 incluye la respuesta extensa del comando que falló por el límite de bytes. La primera solicitud de s1 tuvo 0 tokens cacheados frente a 15.488 en las otras tres, una asimetría relevante para interpretar la entrada no cacheada.

[INFERENCIA] Ambos experimentos muestran que ahorrar texto en la selección inicial deja intacta una gran parte del arranque. Las ampliaciones, los diagnósticos y las solicitudes adicionales cambian lo que vuelve a entrar con el historial acumulado. En E hubo una solicitud menos en B y en E2 hubo dos más. Esta diferencia observada explica el cambio de signo en la comparación acumulada sin atribuir un efecto causal general a la modalidad. [NO VERIFICADO] El porcentaje de tokens por origen, incluido el sistema interno del servicio y la conversación reinyectada por solicitud. La tabla mide bytes visibles y la descomposición mide tokens agregados. Tampoco se puede convertir la caché en una estimación de cuota por brazo. Estas cuatro sesiones solo informan sobre el encargo evaluado.
