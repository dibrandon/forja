# E · Evaluación del relevo de un bloque pausado

Las cuatro sesiones redactan la misma lista de comprobación para retomar y liberar un
bloque FORJA pausado, con ruta, líneas exactas, SHA y autoridad por cita. El caso usa
documentos reales de FORJA. El handoff histórico aporta un ejemplo fechado de misión,
sin conceder permisos ni presentar como actual su estado. Las sesiones solo redactan
`resultado.md`. El coordinador conserva la autoridad operativa.

## Congelación

SHA del corpus `0a29d9d115ee9b25b18b9af684c9ffb0c41d70ec`. El setup lee cada blob con
`git cat-file blob SHA:ruta` y copia sus bytes sin transformar a las cuatro carpetas.
`congelacion.json` guarda SHA-256, bytes por blob y hash del encargo y de cada brief.
El Git sintético del laboratorio tiene otro SHA y sirve para identificar el entorno de
ejecución. Todas las citas del ejercicio remiten al SHA del corpus.

| Ruta | Bytes | SHA-256 |
| --- | ---: | --- |
| `AGENTS.md` | 4873 | `e29627abfffbd16ab1f02f1307407d65b459780e288e09f3e1cac769e1a300a4` |
| `handoffs/2026-12-11-unificacion-dwforge.md` | 5243 | `b756882ed17c38d4a1aafb79f5f96b5c562cb6dec8c0ff0d9f22ed4096f56687` |
| `docs/COLLABORATION.md` | 22928 | `4e350df4eff15502b06080042741b6675519606ab032a1d49a1a225fd75f6fae` |
| `docs/GIT-WORKFLOW.md` | 9123 | `491be679ab43dc28cc18f20701d817be95a18b94f450d2f0a3a1f6d68a7211e6` |
| `docs/DECISIONS.md` | 7565 | `5c8c941b14d818af2559f54267007cccf3233a670ba13ec323fb6c51fc12c266` |
| `docs/MISSIONS.md` | 14868 | `9216f750fc98472794f80cf3c7848bb0e8674b4802a0825ebf0c009f7a48aed2` |
| `docs/knowledge/README.md` | 11706 | `6ed4b984b526b770ff03e877f4dd08d07a06e9787207cc63eb7152be80a0c2c2` |

SHA-256 del encargo común sin la instrucción de lectura del brazo
`f87fc1cc2fc5ee97d1e046bed5dcd0438ac038d9c1cd2de11195e2453317b300`.

- **A · lectura completa.** El brief enumera los blobs L0–L3 y pide leerlos íntegros.
- **B · handoff estructurado.** El predecesor manual registra las copias de las fuentes
  prioritarias y un índice de secciones. FORJA genera el handoff `forja.mission-handoff/1`
  con ruta, digest, SHA base, vigencia y autoridad de quien entrega la evidencia. La
  autoridad normativa se contrasta en cada fuente. El índice contiene localizadores y
  los siete blobs siguen accesibles en el cwd.

El evaluador usa `rubrica.json`, generada en privado por el setup a partir de los tramos
congelados. Su SHA-256 es
`47bde97cd8e4dda785fc2ca5654bb443b4f8a995d38057e64b661e089ec7401b`.
Contiene criterios de puntuación y pasajes esperados. El setup comprueba ese hash antes
de registrar tareas. Antes de ejecutar, Claude verifica la clave frente a los blobs
y registra su aprobación y el hash. Conserva clave y rúbrica fuera de Git y del entorno
del modelo. El sandbox `workspace-write` puede permitir leer fuera del cwd. Una carpeta
hermana accesible por la misma cuenta solo proporciona separación por convención.
Guarda la clave activa en un host o volumen que el proceso Codex no pueda leer y
comprueba esa condición antes del primer lanzamiento. Registra el alcance real de
lectura y cualquier acceso fuera del corpus como contaminación del ensayo.

## Preparación

Usa el runner validado, el mismo binario nativo autorizado para todo E y un directorio
privado nuevo. `--review-out` permite preparar la rúbrica en un destino privado distinto
del entorno usado para las cuatro sesiones.

El ejemplo resuelve el binario del paquete npm global en Windows x64 con prefijo
predeterminado. Si cambia la instalación, ajusta la ruta al binario nativo autorizado.

```powershell
$kit = 'openspec/changes/unificacion-dwforge-1112/coordination/validation/e_setup.py'
$out = Join-Path ([IO.Path]::GetTempPath()) "forja-e-$([guid]::NewGuid())"
$review = Join-Path ([IO.Path]::GetTempPath()) "forja-e-review-$([guid]::NewGuid())"
$native = '@openai\codex\node_modules\@openai\codex-win32-x64\vendor\x86_64-pc-windows-msvc\bin\codex.exe'
$codex = (Resolve-Path -LiteralPath (Join-Path $env:APPDATA "npm\node_modules\$native") -ErrorAction Stop).Path
python -B -X utf8 $kit --out $out --review-out $review --codex $codex
if ($LASTEXITCODE -ne 0) { throw 'Falló la preparación de E' }
Get-FileHash -LiteralPath (Join-Path $review 'rubrica.json') -Algorithm SHA256
```

Contrasta `mission.json`, `tasks.json` y `congelacion.json`. Anota tiempo humano de
preparación por brazo y el SHA del runner. Los cuatro intentos comparten modelo
`gpt-6.2-sol`, esfuerzo `medium`, timeout de 180 s, salida declarada de hasta 8 KiB UTF-8,
y raíz de escritura igual al cwd de su sesión nueva. El runner acota la captura por
flujo a 1 MiB. El límite de 8 KiB se comprueba al recoger el archivo. El perfil actual
de Codex carece de un límite de generación en tokens configurable desde el manifiesto.

## Ejecución en serie

Orden E1/A, E2/B, E3/B, E4/A. Hay un solo slot, un intento por tarea y un cierre manual
intermedio tras cada una de las primeras tres sesiones. Cada puerta depende de la sesión
previa. Una invocación con `--allow-codex all` puede ejecutar como máximo una sesión
si el operador cierra las puertas únicamente en el orden indicado.

1. Antes de cada sesión verifica autoridad, reglas vigentes, `quota check codex --json`
   y `quota status --json`. Aplica el 10 % de reserva QA, el 30 % semanal y cualquier
   límite posterior más estricto. Anota UTC de toma, fuente, ventana, observación y
   reinicio de cada muestra. Si falta un dato exigido, conserva el punto de continuación.
   Coteja el hash del binario, el brief y las copias de corpus de esa sesión con
   `congelacion.json`.
2. Usa el comando `run evaluacion-e --allow-codex all` impreso por el setup. Mide la
   duración monotónica de cada llamada con `[Diagnostics.Stopwatch]::StartNew()` y conserva
   UTC de inicio/fin y el código de salida. Contrasta los intervalos de intento en
   SQLite, que usan UTC, y deja indicada la sobrecarga de la llamada del operador.
   El máximo absoluto es **cuatro lanzamientos reales, incluidos fallos, cero reintentos
   y 720 s acumulados de ejecución de agente**. Una sesión fallida o bloqueada interrumpe
   la secuencia de este plan. Registra las parejas incompletas.
3. Antes de cerrar ninguna puerta, toma la muestra posterior de cuota y contrástala
   con la previa. Conserva la observación como contexto agregado y marca las ventanas
   antiguas, reiniciadas o incomparables. Guarda la captura privada y verifica el
   tamaño, UTF-8, procedencia e integridad del archivo, dejando la puntuación para el
   revisor ciego.
4. Cierra `relevo-02` tras E1, `relevo-03` tras E2 y `relevo-04` tras E3.
   Usa los `complete` exactos impresos por el setup. En E2/E3 comprueba
   con `handoff evaluacion-e E2` o E3 que las referencias están vigentes y tienen los
   digests de la copia de su sesión. E1/E4 reciben un handoff sin referencias. Repite
   desde el punto 1. Emite `report evaluacion-e --output E.md` al terminar o parar.

## Puntuación y comparación

Ejecuta `python -B -X utf8 $kit --out $out --blind --review-out <directorio nuevo>`.
Entrega al revisor los archivos con IDs anónimos junto a la rúbrica privada. El operador
conserva `cruce-ciego.json` fuera de su vista hasta congelar las puntuaciones. Un archivo
que excede el límite queda marcado por el operador. Registra si el contenido de alguna
respuesta permitió deducir su brazo.

Por salida, anota críticos correctos sobre total, citas correctas sobre total,
contradicciones, omisiones, calidad de secuencia y cómo se manifestó un insumo crítico
perdido. Después cruza las puntuaciones con los pares E1/E2 y E3/E4 y añade, por intento:

- Entrada total, entrada en caché, entrada sin caché (resta con ambos contadores válidos),
  salida y razonamiento desde `turn.completed` de la captura JSONL. Un contador ausente o
  inválido queda desconocido. Contrasta con `usage_json` y registra truncamiento.
- Tiempo monotónico, lecturas observables y su método de recuento en los eventos de
  herramientas, y tiempo humano de preparar cada modalidad. Si la traza solo identifica
  un comando que puede leer varios archivos, registra lo observable y el resto como
  desconocido.
- Cuota antes y después, además de la observada en la admisión del runner. La variación
  por ventana depende de granularidad, actividad ajena y reinicios. Recoge esos factores
  al interpretar el consumo.

Entrega `E-RESULTADO.md` con los datos aptos para Git. Recomienda B solo si ambas parejas
válidas conservan todos los críticos, mantienen calidad y precisión y reducen tokens de
entrada o lecturas en ambos órdenes. Si falta una pareja válida o empeora un crítico,
conserva el procedimiento vigente y deja la observación pendiente o inconclusa.
