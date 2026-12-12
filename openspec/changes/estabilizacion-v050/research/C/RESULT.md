# Resultado C · Consumo de contexto

**Estado** — COMPLETADO para C-SCORE. La evaluación E2 queda **inconclusa según v2**, sin adopción de B.

**Base SHA** — `31efd084ac1e4535f814c4f5b96b59c027c545b7` para el corpus y las tareas. Las cuatro sesiones registran el HEAD de integración de C-PREP `3aebced1a95be7da8601f4a3921d8e8617e88f50`.

**Archivos** — Creado [RESULTADO-E2.md](RESULTADO-E2.md). Actualizado `RESULT.md`.

## Cierre de C-SCORE

- [HECHO] Cuatro intentos completados, cuatro respuestas dentro de 8.192 bytes y cuatro puntuaciones de **6/6 críticos**, **100 % de precisión** y **2/2 de aplicabilidad**. El contenido no revela el brazo. El revisor conocía el diseño, de modo que el cegamiento fue parcial.
- [HECHO] En s1–s2, B pasó de 286.302 a 358.555 tokens de entrada total (**+25,24 %**). En s4–s3 pasó de 274.954 a 357.415 (**+29,99 %**). B hizo nueve solicitudes por sesión y A siete. La diferencia no cacheada fue −10.563 tokens en el primer par y +4.125 en el segundo. La cuota tuvo admisión fresca en los cuatro casos. El consumo por brazo queda [NO VERIFICADO].
- [INFERENCIA] s1–s2 es válido para entrada y calidad. El ciclo compartido se considera una desviación operativa sin efecto material acreditado sobre esas dos medidas. s4–s3 queda como comparación descriptiva porque A releyó 34 líneas tras recibir el corpus completo, fuera de la lectura única prevista. La regla de v2 exige dos pares válidos y menor entrada en ambos. El par válido incumplió la reducción, por lo que se sigue con el procedimiento vigente.
- [HECHO] Se integró la explicación de C-PREP. El 43,9 % correspondía a bytes de selección sintética. En E el 2,16 % correspondía a tokens acumulados de la única pareja completa. En E2, la selección redujo texto explícito del corpus en B, mientras que las consultas adicionales y el contexto acumulado coincidieron con un aumento de entrada total. [C-PREP](ANALISIS-E.md) · [Mediciones y atribución E2](RESULTADO-E2.md).

## Comprobaciones de C-SCORE

| Comando o comprobación | Resultado |
| --- | --- |
| `python -B -X utf8 -`, cotejo de SQLite con `mode=ro`, rúbrica, manifiesto, capturas y JSONL | Coincidieron 26 insumos congelados, cuatro digests de respuesta, ocho capturas y los contadores de las tres fuentes por intento. |
| `openspec.cmd validate --all --strict` | 6 aprobados, 0 fallos. |
| `python -X utf8 -m unittest discover -s ../../../../../tests -t ../../../../../`, con `PYTHONDONTWRITEBYTECODE=1` y `PYTHONPATH` en el worktree | 206 pruebas, 197 correctas, 6 omitidas y 3 errores en dos casos de subprocesos del sandbox. `test_silent_process_times_out` agotó la espera y su limpieza dio WinError 32. `test_version_timeout_kills_grandchild_through_shim` agotó la espera del shim y de su cierre. |

[HECHO] La lectura del directorio Git central identificó la rama `feat/estabilizacion-v050` en `3aebced`. Al cotejar el contenido de `research/C/` con ese árbol, las diferencias son las cuatro respuestas de los intentos y los dos archivos de este cierre. El sello coincide tras normalizar CRLF. [NO VERIFICADO] Estado fuera de `research/C/`. `git status` no pudo acceder a la raíz del worktree desde el ámbito de la tarea.

**Dirección y siguiente paso** — Integrar por el flujo previsto de `I-C`, con la validación del coordinador fuera del sandbox. El cierre documental no requiere decisión adicional. Cualquier repetición del experimento requiere un plan autorizado.

## Mensaje de commit propuesto para C-SCORE

```text
docs(context): score the four FORJA context evaluation sessions

Context:
Protocol v2 tests whether structured handoffs reduce total input while preserving quality.

Changes:
Score all four answers against the sealed rubric, reconcile usage and quota evidence,
and record the two comparisons and the protocol decision.

Validation:
Verified input, evidence and capture hashes, matched closed-turn counters across three
sources and passed OpenSpec 6/6. Two subprocess tests produced three sandbox errors.

Notes:
The single-read deviation leaves one formally valid pair. Structured handoffs used
more total input in both observed comparisons. Quota use remains unattributed.
```

## Registro de C-PREP

**Estado** ? COMPLETADO para C-PREP. Evaluaci?n real de v2 pendiente de sellado, integraci?n y admisi?n de los intentos.

**Base SHA** ? `31efd084ac1e4535f814c4f5b96b59c027c545b7` (base de tarea y corpus). La referencia de rama consultada durante la preparaci?n apuntaba a `15b5ed7`, que ya incorporaba A2-RUN.

### Qu? se hizo

- [HECHO] Cotej? los estados, capturas y tokens de E con su SQLite en solo lectura y con los tres registros de sesi?n legibles. En la ?nica pareja completada, B tuvo **2,16 % menos entrada total** y **43 tokens m?s sin cach?**. El **43,9 %** mide bytes de selecci?n en seis casos sint?ticos. En E las instrucciones y herramientas visibles pesaron cerca del 49 % de los bytes atribuidos por sesi?n en la pareja completa, el total medido del registro de cliente difiri? en 391 bytes y el acumulado de entrada provino de 10 solicitudes en A y 9 en B. La cuota por brazo sigue sin atribuci?n. [An?lisis de E](ANALISIS-E.md).
- [HECHO] E3 agot? los 180 s. El registro local conserva 339.238 tokens de entrada observada en ocho solicitudes; la captura y la base no acreditan un cierre v?lido. E4 no lleg? a lanzarse. Se mantiene la decisi?n inconclusa de `E-RESULTADO.md:72?82` @ `19a51af`.
- [HECHO] Prepar? `s1`?`s4` en orden **A/B/B/A**. Las cuatro usan el mismo encargo y corpus, conservan sus briefs originales y declaran `respuesta.md`. La base confirma **gpt-6.2-sol / medium / 600 s**, ra?ces independientes, un intento por tarea como m?ximo y **cero intentos** en los cuatro casos al cerrar la preparaci?n. La r?brica preparada espera `C-SEAL`. Su SHA-256 es `c641780ca357db9b92da3544d5af3e8d6a7b1709d2f2e60b488b8ce6f636624e`. [Protocolo v2](PROTOCOLO-V2.md) ? [Manifiesto de congelaci?n](CONGELACION.json).

### Archivos creados

- `ANALISIS-E.md`
- `CONGELACION.json`
- `PROTOCOLO-V2.md`
- `RESULT.md`
- `_sellado/rubrica.json`
- `s1/TAREA.md`
- `s1/corpus/AGENTS.md`
- `s1/corpus/docs/COLLABORATION.md`
- `s1/corpus/docs/MISSIONS.md`
- `s1/corpus/handoffs/2026-12-11-estabilizacion-v050.md`
- `s2/TAREA.md`
- `s2/HANDOFF.json`
- `s2/corpus/AGENTS.md`
- `s2/corpus/docs/COLLABORATION.md`
- `s2/corpus/docs/MISSIONS.md`
- `s2/corpus/handoffs/2026-12-11-estabilizacion-v050.md`
- `s3/TAREA.md`
- `s3/HANDOFF.json`
- `s3/corpus/AGENTS.md`
- `s3/corpus/docs/COLLABORATION.md`
- `s3/corpus/docs/MISSIONS.md`
- `s3/corpus/handoffs/2026-12-11-estabilizacion-v050.md`
- `s4/TAREA.md`
- `s4/corpus/AGENTS.md`
- `s4/corpus/docs/COLLABORATION.md`
- `s4/corpus/docs/MISSIONS.md`
- `s4/corpus/handoffs/2026-12-11-estabilizacion-v050.md`

Los hashes de los cuatro `brief.md` coinciden con la comprobaci?n anterior a las escrituras. La preparaci?n qued? dentro de `research/C/` y sin commit propio. El sandbox impidi? que Git cambiara al directorio ra?z del worktree para `git status`; contrast? la referencia de rama y le? los blobs mediante el directorio Git central.

### Pruebas ejecutadas

| Comprobaci?n | Resultado |
| --- | --- |
| `python -B -X utf8 -`, verificador de preparaci?n | Correcto. Los 16 archivos de corpus coinciden con los blobs o el tramo de origen indicado. Se verificaron los hashes, los cuatro briefs iniciales, los seis criterios localizables en ambos brazos, las rutas de salida, la cadena y la ausencia de intentos en SQLite. |
| `openspec.cmd validate --all --strict` | 6 aprobados, 0 fallos, OpenSpec 2.2.0. |
| `python -X utf8 -m unittest discover -s ../../../../../tests -t ../../../../../` con `PYTHONDONTWRITEBYTECODE=1` y `PYTHONPATH` apuntando al worktree | 206 pruebas, 197 correctas, 6 omitidas y 3 errores en dos casos de subprocesos. `test_silent_process_times_out` agot? el timeout del fixture y tambi?n fall? su limpieza con WinError 32. `test_version_timeout_kills_grandchild_through_shim` agot? el timeout del shim y su espera de cierre. La primera pasada, sin `PYTHONPATH`, fall? adem?s en subprocesos que importaban los m?dulos de prueba; se corrigi? esa invocaci?n en la segunda pasada. La suite sigue pendiente de validaci?n por `I-CPREP` fuera del sandbox. |
| `D:/dev/forja/bin/forja.cmd quota status` | Termin? con `PermissionError [WinError 5]` al sustituir la cach? de uso de Claude en el entorno aislado. La consulta no produjo una observaci?n utilizable para admitir v2. Los cuatro intentos permanecieron pendientes. |

### Decisiones, l?mites y continuaci?n

- Eleg? el procedimiento de recuperaci?n de una referencia modificada, una situaci?n operativa de la estabilizaci?n que permite una entrega breve y evaluable. Congel? el alcance y la configuraci?n del handoff a partir de sus l?neas 1?54 para dejar la observaci?n hist?rica de cuota fuera del corpus.
- El handoff B se prepar? localmente con el esquema de FORJA y localizadores. Las tareas ya registradas conservan su propio handoff de ejecuci?n y su cadena de dependencias. Se prev? registrar el tama?o de ese bloque y cualquier lectura cruzada, porque ambos pueden afectar la comparaci?n.
- Los porcentajes de origen en E son de bytes visibles del cliente, con residuales expl?citos. La atribuci?n exacta por origen en tokens, el consumo individual de cuota y el aislamiento efectivo de la r?brica en ejecuci?n quedan [NO VERIFICADO]. La regla de aceptaci?n exige dos parejas completas, ahorro de entrada y calidad conservada en ambas.
- **Direcci?n** ? C-PREP no requiere una decisi?n adicional. La autorizaci?n y la admisi?n de los lanzamientos se rigen por la misi?n activa.
- **Siguiente paso ya registrado** ? `C-SEAL` mueve la r?brica y registra su digest para verificaci?n, seguido de `I-CPREP`. Los cuatro intentos contin?an con admisi?n vigente y `C-SCORE` deja el resultado. Si la cuota impide la admisi?n, la fase queda pendiente en el punto registrado.

### Mensaje de commit propuesto

```text
docs(context): prepare the controlled FORJA context evaluation

Context:
The previous evaluation completed one pair and could not establish a quota saving.

Changes:
Attribute observable historical context and freeze a four-session ABBA protocol,
with identical corpus inputs, a structured handoff arm and a private scoring rubric.

Validation:
Verified briefs, source bytes, SHA-256 digests, rubric coverage and registered task
settings. OpenSpec passed 6/6. Two subprocess tests errored in the sandbox.

Notes:
The experiment sessions remain unlaunched. Seal the rubric outside Git before
integration and preserve the mission quota gates.
```
