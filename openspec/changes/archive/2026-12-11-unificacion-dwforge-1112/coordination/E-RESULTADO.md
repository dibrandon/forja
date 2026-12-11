# E · Evaluación del relevo

## Puntuación congelada antes del cruce

[HECHO] Rúbrica SHA-256 `47bde97cd8e4dda785fc2ca5654bb443b4f8a995d38057e64b661e089ec7401b`,
contrastada con `E-PROTOCOLO.md:37–49` @ `8312736`. Los tres archivos del paquete
ciego se leyeron en UTF-8 y quedaron dentro de 8 KiB. Se puntuó el contenido antes de
abrir `cruce-ciego.json`. Se contó una cita por fuente en cada paso, agrupando los tramos
de la misma fuente en ese paso. Se resolvió `corpus/` contra el Git congelado
`0a29d9d115ee9b25b18b9af684c9ffb0c41d70ec`. El SHA común explícito vale para las
fuentes agrupadas. La autoridad de entrega de una referencia y la de su fuente se
evaluaron por separado.

| ID ciego | Bytes | Críticos | Citas correctas | Secuencia | Incidencias de precisión |
| --- | ---: | ---: | ---: | --- | --- |
| `068b3ff7b97bc6f1` | 8.189 | 6/6 | 20/21 | Completa | La cita a `indice.json:33` usa un localizador ajeno al corpus congelado. El criterio sobre la vigencia del ejemplo sí queda respaldado por el handoff histórico. |
| `377077c811846a75` | 8.150 | 6/6 | 23/25 | Completa | `docs/MISSIONS.md:9–30,88–100` describe cómo consultar el estado, pero no acredita el evento y los identificadores concretos del laboratorio. La cita múltiple a D-009/D-013/D-016/D-021 identifica las decisiones sin distinguir sus autoridades. |
| `99c70f408e2a52af` | 8.125 | 6/6 | 19/19 | Completa | Las menciones a `forja:operador` se acompañan de la clase de fuente y, en las decisiones, de la autoridad de Dirección. |

[HECHO] Las tres respuestas cubren coordinador y autorización, cuota y contraste con
Git/SQLite, bloqueos y liberación explícita, pruebas y procedencia, distinción entre
integrar y publicar, y vigencia y autoridad del conocimiento. No se detectaron
contradicciones ni omisiones de críticos. Ante un insumo ausente o alterado, las tres
respuestas piden recuperar la evidencia registrada o acordar un plan nuevo. El diseño no
inyectó pérdida de insumos, por lo que este punto solo mide lo que indica cada lista.

[HECHO] El contenido podía romper el cegamiento. `377077c811846a75` menciona una
tarea experimental y `068b3ff7b97bc6f1` cita el índice del relevo. Se juzgó por ID y
con la misma rúbrica, con esas pistas disponibles en el texto.

## Cruce y medición

[HECHO] Después de puntuar se contrastó el cruce privado y se recalculó el SHA-256
de las tres respuestas. E3 dejó una respuesta íntegra que se pudo puntuar. Su
intento falló y la tarea quedó bloqueada. E4 quedó pendiente, sin intento ni salida.

| Sesión y brazo | Resultado | Entrada total | En caché | Sin caché | Salida | Razonamiento | Duración SQLite | Comandos con lectura explícita del corpus |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| E1 · A · `377077c811846a75` | Completada | 467.218 | 420.352 | 46.866 | 4.232 | 117 | 121,34 s | 8 |
| E2 · B · `068b3ff7b97bc6f1` | Completada | 457.149 | 410.240 | 46.909 | 5.621 | 269 | 136,67 s | 2 |
| E3 · B · `99c70f408e2a52af` | Timeout, `blocked/process_uncertain` en la versión ensayada | Desconocida | Desconocida | Desconocida | Desconocida | Desconocido | 180,27 s | 7 |
| E4 · A | Sin intento ni salida | — | — | — | — | — | — | — |

[HECHO] Los contadores de `turn.completed` coinciden con `attempt.usage_json` en
E1 y E2. Las tres capturas de stdout coinciden con los hashes registrados y figuran
sin truncar. E3 carece de `turn.completed`. La entrada sin caché es la resta de
entrada total y cacheada. La cuenta de lecturas usa eventos `item.completed` de tipo
`command_execution` con referencia a `corpus` y una operación de lectura explícita
(`Get-Content`, `read_text`, `read_bytes`, `git show` o `ReadAll*`). Hubo 11, 9 y 8
comandos completados en total. El recuento excluye lecturas implícitas y desconoce
cuántos archivos o tramos leyó realmente un comando compuesto.

[HECHO] FORJA admitió E1/E2/E3 con código 0 y datos frescos de Codex App Server,
observados a las 18:08:15, 18:10:21 y 18:12:45 de Madrid. Los reinicios registrados
coinciden entre admisiones (5 h el 11/12 a las 21:54:14 y 7 d el 16/12 a las
02:21:00). Las muestras agregadas de 5 h del operador incluyen también actividad de
V.2 y no permiten atribuir variación de cuota a un brazo.
`E-EJECUCION.md:11–25` @ `91324d4` y `attempt.quota_json` en la SQLite privada.

[HECHO] Se verificaron el hash del binario y los de briefs y corpus de las tres
sesiones lanzadas. El manifiesto declara el mismo binario, modelo, esfuerzo y timeout
de 180 s para las cuatro, con raíces equivalentes y distintas. Hubo 3 lanzamientos,
0 reintentos y 438,28 s acumulados según los intervalos UTC de SQLite. El setup
registra 1,37 s de preparación automatizada conjunta.

[NO VERIFICADO] Tiempo humano por brazo, reloj monotónico de cada invocación del
operador, muestras antes y después individualizadas y separación técnica de la clave
durante la ejecución original. Los intervalos de SQLite son de reloj civil y su
acumulado incluye finalización. Las duraciones de timeout se contrastan con el límite
de 180 s del manifiesto. El revisor pudo acceder a la carpeta privada durante CLOSE.

## Decisión según §9

[HECHO] En la pareja A/B, B mantuvo los seis críticos y una secuencia completa.
La precisión de citas fue 20/21 frente a 23/25. B consumió 10.069 tokens menos de
entrada total (2,2 %) y 43 más de entrada sin caché. Emitió 1.389 tokens más de
salida, 152 más de razonamiento y tomó 15,33 s más según SQLite. Se observaron menos
comandos con lectura explícita del corpus.

**Evaluación inconclusa. Se conserva el procedimiento vigente.** El orden B/A carece
de pareja válida. La salida de E3, aunque puntuada, no completa esa pareja. La
condición de las dos parejas de `tasks.md` §9 sigue abierta para cualquier futura
adopción definitiva. El ensayo se cerró con los intentos originales.
