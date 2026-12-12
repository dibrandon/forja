# Misiones locales de FORJA

`forja mission` registra tareas y dependencias en SQLite. El coordinador vigente (Claude,
Codex o una persona) abre ciclos finitos con `run`, o los encadena con `drive`, que espera la
renovación de cuota y se detiene ante cualquier decisión. Claude y Codex son ejecutores
automáticos. La coordinación por archivos sigue disponible para misiones sin cola. Cuándo hace
falta una cola: [niveles de proporcionalidad](ENGINEERING.md#proporcionalidad).

## Misión de un cambio

La misión de un cambio usa **el mismo ID que el cambio**. Recorrido:

1. `forja change plan N --base-sha SHA --write --output lote.json`: genera las tareas desde
   `tasks.md` y enlaza las casillas. Ajusta ejecutores y salidas en el lote.
2. `forja mission init N --manifest FILE` y `forja mission add N --file lote.json`.
3. `forja mission run N` o `drive N`; las tareas manuales, con `start` y `complete`.
4. `forja change sync N --write` al cerrar cada bloque, y confirma `tasks.md` en Git.
5. `forja change archive N`, con la cola terminada.

Las casillas enlazadas no se marcan a mano. Reglas de `plan`, `sync` y `archive`:
[ENGINEERING.md](ENGINEERING.md#autoridad-por-tipo-de-información).

## Autoridad y configuración

| Fuente | Qué consultar |
| --- | --- |
| «Misión activa» | Coordinador vigente, alcance, autorizaciones, decisiones, aceptación de bloques y reservas. Registra el ID de la misión, el SHA base y una referencia para localizar su base privada. |
| SQLite | Estado operativo de las tareas y sus intentos, dependencias, pausa, causas de bloqueo y secuencia de eventos. Consulta `status`, `handoff` o `report`. |

El coordinador contrasta «Misión activa» con Git y con el estado operativo al retomar. Una
tarea completada habilita a sus dependientes cuando se cumplen las demás condiciones.
El coordinador registra en «Misión activa» la aceptación del bloque y cualquier
liberación de reserva. Para publicar, registra la autorización de Dirección con sus
condiciones. Las referencias de evidencia se leen como datos. Una credencial, un
permiso del entorno o una concesión técnica del runner solo habilitan acciones que ya
están autorizadas. [Colaboración](COLLABORATION.md#21-estado-de-misión-continuación-y-relevo)

- **Base.** `<FORJA_HOME>/missions/<id>/mission.sqlite3`. Sin `FORJA_HOME`, en Windows se
  usa normalmente `%LOCALAPPDATA%\forja`. Elige almacenamiento local fuera de Git. Para
  fijar otra ruta, usa `forja mission --db PATH <comando> ID …`. El área privada
  adyacente `<nombre-de-la-base>.private` guarda el lock, capturas e informes. Conserva
  sus permisos de acceso y deja en su sitio el lock mientras pueda haber un runner activo.
- **Manifiesto de `init`.** Un objeto JSON UTF-8 con `project_root`, `scope_root`,
  `handoff_path` y `base_sha`. Las dos raíces y el archivo de misión deben existir.
  `scope_root` puede ser absoluto o relativo al proyecto. `handoff_path` queda dentro del
  proyecto. Usa un SHA Git completo y verifícalo en el repositorio. `max_parallel`
  admite de 1 a 8 y vale 1 por defecto. Los slots simultáneos requieren raíces de
  escritura disjuntas. `quota_policy` es un objeto opcional.
- **Lote de `add`.** Un array JSON UTF-8 de tareas. Cada tarea tiene `id`, `block_id`,
  `base_sha`, `agent` y `executor`. `depends_on` enumera las predecesoras. Por defecto
  `priority` es 0, `idempotent` es falso y `max_attempts` es 1, incluido el primer
  intento. Las prioridades más altas van primero entre las tareas elegibles. Los empates
  se resuelven por orden de alta.
- **`config` y salidas.** Declara `outputs` como lista de objetos `path` y `kind`.
  Expresa las rutas relativas al alcance y mantén cada salida en la raíz de escritura
  aplicable. `shell` y `codex` requieren `cwd`, `write_root` y un `timeout` positivo
  en segundos. Usa directorios existentes con `cwd` dentro de `write_root`. El agente
  `shell` usa el ejecutor `shell` con `argv` literal y un ejecutable absoluto, sin
  expansión de shell ni shims `.cmd` o `.bat`. Aprueba el plan como código local de
  confianza. El entorno de ejecución aplica los permisos efectivos. Los lanzamientos
  automáticos requieren un supervisor cualificado, disponible para Windows.

`init` se puede repetir con la misma identidad y configuración. Valida `quota_policy`
antes de guardar la base. Las tareas son
inmutables tras el alta. Un lote con ciclos, dependencias inexistentes o IDs repetidos
se rechaza entero. Para cambiar el plan, conserva el historial y registra el alcance
revisado con el coordinador.

## Cuota y participación de agentes

- **Codex.** Usa `agent: codex` y `executor: codex`. Añade a `config` el `executable`
  nativo autorizado con ruta absoluta, el `brief` como archivo del alcance y `model` y
  `effort` explícitos. `run ID --allow-codex TASK` concede un intento de esa tarea
  para ese ciclo. Repite la opción con otros IDs autorizados o usa `--allow-codex all`
  por sí solo para conceder uno por cada tarea Codex registrada. El ID `all` se reserva
  para ese selector y se rechaza en el alta de tareas Codex. Cada reintento necesita
  otra concesión explícita. Las concesiones caducan al terminar el ciclo.
- **Claude automático.** Usa `agent: claude` y `executor: claude` (D-023). `config` lleva
  `cwd`, `write_root`, `timeout`, `brief`, `model` y `executable` (ruta absoluta del
  `claude.exe` nativo o `auto`, que usa `FORJA_CLAUDE_BIN`, el PATH o la extensión de VS
  Code más reciente). Opcionales: `effort` (`low`…`max`), `permission_mode`
  (`acceptEdits` por defecto, `dontAsk` o `plan`), `tools` (por defecto
  `Read, Glob, Grep, Edit, Write`), `allowed_tools` y `max_budget_usd`. FORJA lanza
  `claude -p --output-format json --restricted --strict-mcp-config --permission-prompts none`
  con `--session-id` propio y el brief más el handoff por stdin. Lo que pediría permiso se
  deniega. `Bash` o `PowerShell` en `allowed_tools` exigen un patrón acotado, por ejemplo
  `Bash(git diff *)`. Claude Code aprueba por sí mismo los comandos de solo lectura.
  `run ID --allow-claude TASK|all` concede un intento por ciclo, igual que `--allow-codex`.
- **Facturación de Claude.** Antes de cada lanzamiento FORJA exige `claude auth status`
  con `authMethod: claude.ai`, proveedor `firstParty` y un plan de suscripción. Se niega a
  lanzar si existen `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` o variables de Bedrock,
  Vertex o Foundry. El intento solo se da por bueno con subtipo `success`, sin error y con
  la sesión lanzada. El coste que informa Claude es una estimación a precio de lista, no un
  cargo con suscripción.
- **Trabajo manual.** `executor: manual` con `agent: claude` o `codex` es trabajo directo de
  un agente (el coordinador o una sesión abierta por una persona). Consulta `handoff ID TASK`,
  registra el inicio con `start ID TASK` y cierra con `complete`. Una tarea de persona usa
  `agent: manual` y `executor: manual`.
- **Admisión y política de recursos.** Antes de cada inicio de Codex o Claude, FORJA
  consulta Quota Monitor para ese proveedor. `quota_policy` agrupa reglas por proveedor:
  `stale_after_minutes`, `min_remaining_by_window` (por ID), `min_remaining_by_duration`
  (minutos como claves de texto), `weekly`, `reserve_percent` (reserva de la misión, que
  sustituye a la general: 10 % para Codex y 0 % para Claude por defecto) y
  `reserve_priority` (las tareas con esa prioridad o más pueden usar la reserva). Ejemplo:
  `"quota_policy": {"codex": {"reserve_percent": 5}, "claude": {"reserve_percent": 15,
  "reserve_priority": 100}}`. Una observación insuficiente, antigua o inválida bloquea
  **solo esa tarea** (`blocked/quota`) sin consumir intento; las demás siguen. Una tarea
  bloqueada en un ciclo espera a uno nuevo. [Quota Monitor](QUOTA-MONITOR.md)
- **Coordinación.** `coordinator ID` muestra el coordinador vigente y su revisión.
  `coordinator ID --set AGENTE --from VIGENTE --revision N --reason TEXTO` lo asume o
  transfiere por compare-and-swap (`--from none` si no hay). Queda en eventos append-only y
  se refleja en «Misión activa». Nunca hay dos coordinadores. Un intento de FORJA no abre
  ciclos (`FORJA_MISSION_ATTEMPT`), lo que evita recursión y delegación circular.
- **Codex coordinando.** Una sesión de Codex en sandbox lee la cuota con
  `-c 'shell_environment_policy.set.FORJA_HOME="<ruta real>"'`. Su `LOCALAPPDATA` está
  redirigido y la caché es de solo lectura. Para lanzar a Claude necesita además
  `-c sandbox_workspace_write.network_access=true`, y su espacio de trabajo debe incluir la
  base. Los intentos heredan el entorno del runner sin las variables de sesión del Claude
  padre.

## Comandos

Usa `forja mission [--db PATH] <comando> ID …` desde el lanzador habitual.

| Comando | Efecto |
| --- | --- |
| `init ID --manifest FILE` | Registra o comprueba la identidad de la misión. |
| `add ID --file FILE` | Registra un lote de tareas y sus dependencias. |
| `status ID [--json]` | Consulta estados, esperas, bloqueos, pausa, coordinador y ETA. |
| `run ID [--allow-codex TASK]… [--allow-claude TASK]…` | Ejecuta y drena un ciclo finito. |
| `drive ID [--allow-…] [--max-hours H] [--poll-seconds S]` | Encadena ciclos mientras haya progreso. Espera la renovación registrada si solo hay bloqueos de cuota, los revalida y continúa. Se detiene ante otro bloqueo, una espera manual, un cambio de coordinador o el plazo. Fija las concesiones `all` al abrir. |
| `coordinator ID [--set AGENTE --from VIGENTE --revision N --reason TEXTO]` | Consulta, asume o transfiere la coordinación. |
| `pause ID --reason TEXT` | Cierra nuevas admisiones y deja terminar los intentos ya admitidos. |
| `resume ID --reason TEXT` | Levanta la pausa. El siguiente ciclo requiere otro `run`. |
| `handoff ID TASK` | Consulta JSON versionado con referencias de las predecesoras directas completadas y su vigencia. |
| `start ID TASK` | Registra el inicio de una tarea manual lista para medir su duración. Repetirlo devuelve el mismo inicio. |
| `complete ID TASK [--evidence PATH]…` | Cierra una tarea manual lista con los insumos vigentes. Indica una opción por cada salida declarada, incluso durante una pausa. |
| `resolve ID TASK --reason TEXT [--evidence PATH]…` | Recomprueba la causa de un bloqueo o registra la reconciliación de un efecto incierto y conserva el límite de intentos. |
| `cancel ID TASK --reason TEXT [--evidence PATH]…` | Cancela una tarea pendiente, lista o bloqueada. Para un efecto incierto exige evidencia de reconciliación. Para un proceso incierto también exige acreditar el fin del árbol. |
| `report ID [--output FILE]` | Emite un Markdown fechado con la secuencia de eventos, o lo guarda en el área privada. Usa una ruta `.md` relativa a `<base>.private` o absoluta dentro de esa carpeta. |

`status`, `handoff` y `report` consultan la base en solo lectura y prescinden de
consultas de cuota. Un informe es una instantánea. Revisa su fecha y secuencia antes de
usarlo en un relevo. Los logs, las capturas, los informes privados y los datos de cuota
se guardan fuera de Git.

| Código de `run` | Resultado |
| --- | --- |
| 0 | Todas las tareas completadas. |
| 1 | Queda un fallo terminal o una cancelación. |
| 2 | Hay un bloqueo persistente. Consulta `status`. |
| 3 | Queda trabajo en espera, por ejemplo por cierre manual, concesión o pausa. |
| 4 | Otro runner tiene la base. |
| 5 | `drive` alcanzó su plazo máximo. |

Si una tarea no idempotente agota su timeout y el supervisor acredita el cierre del
árbol, queda bloqueada por `effect_uncertain`. En ese caso el ciclo devuelve 2
(antes devolvía 1).

## Progreso y ETA

`status` y `report` calculan el ETA de forma determinista con lo que registra SQLite:
duraciones de intentos completados del mismo bloque y ejecutor (o del ejecutor), camino crítico
de las tareas abiertas, plazas (`max_parallel`), esperas de cuota con la renovación observada y
tareas manuales pendientes. Muestran progreso, tiempo transcurrido, trabajo efectivo (unión de
intentos), trabajo restante y espera como intervalos, ETA, confianza (alta, media o baja) y
motivos. Sin histórico comparable, o con tareas sin camino de finalización, el ETA queda «no
disponible». El trabajo manual pendiente (coordinador directo o persona) no se estima y se
excluye del ETA. Se recalcula en cada consulta.

**Trabajo por clase** (D-035). `status` y `report` desglosan el trabajo efectivo:

| Clase | Qué incluye |
| --- | --- |
| Motor | Tareas `shell` |
| Ejecutores automáticos | Tareas `claude` y `codex` |
| Coordinador directo | Tareas manuales con `agent` `claude` o `codex` |
| Intervención humana | Tareas con `agent: manual` |
| Espera de cuota | Tiempo desde un bloqueo por cuota hasta el siguiente cambio de estado |

Una tarea manual cerrada sin `start` aparece como **no medida**: la duración no se infiere. El
tiempo anterior a `start` (lectura, planificación) tampoco se mide.

## Abrir y continuar un ciclo

1. Coteja «Misión activa» con Git y `status` sobre la base de esa misión. Comprueba
   la versión y el SHA del lanzador autorizado, las raíces, la cuota y las reservas
   vigentes. Apunta cada comando a la misma base mediante `--db` si usas una ruta
   explícita. Si hay tareas Codex, concede solo los IDs autorizados para el ciclo.
2. Ejecuta `run` y revisa su código y `status`. Al aparecer un bloqueo, el ciclo
   cierra la admisión y drena lo ya admitido. Si espera una tarea manual, consulta
   `handoff`, coteja las referencias y cierra con `complete` cuando estén listas
   las salidas. Para el relevo, exporta `report` y registra el punto de continuación
   en «Misión activa».
3. Resuelve según la causa antes de abrir otro ciclo. Si está pausada, `resume` abre
   la admisión y un `run` posterior inicia el ciclo.

| Causa | Acción del operador |
| --- | --- |
| `evidence` | Consulta `handoff` y `report` para localizar la referencia y el motivo. Recupera el archivo en la ruta registrada y coteja su SHA-256. Si el ejecutor llegó a arrancar, revisa sus efectos y salidas antes de resolver. `resolve ID TASK --reason TEXT` vuelve a cotejar los insumos y, en ese caso, las salidas declaradas. Si cambió el insumo legítimo, acuerda un plan revisado con el coordinador. |
| `quota` | Si se recuperan las ventanas exigidas, ejecuta `resolve` para reevaluar la admisión y concede el intento en un ciclo nuevo. Si una base antigua quedó registrada con una política inválida, conserva su historial y prepara una base nueva con el plan y la política corregidos, con autorización del coordinador. |
| `effect_uncertain` / `process_uncertain` | Tras una caída, el siguiente ciclo concilia primero los intentos huérfanos. Los reintentos automáticos requieren árbol cerrado, efecto idempotente e intentos disponibles. Para resolver un efecto incierto, documenta la reconciliación dentro de la raíz de escritura y adjúntala con `resolve --evidence`. Si el cierre del árbol sigue incierto, mantén el bloqueo hasta acreditarlo. |

El cotejo de un insumo se repite antes de iniciar el ejecutor y tras recoger salidas.
Si el motor ya reclamó un intento cuando detecta la obsolescencia, conserva ese
intento y el límite configurado. [Notas de v0.5.0](RELEASE-v0.5.0.md)

## Ejemplo en PowerShell

En Windows, desde la raíz de una versión de FORJA que incluya `mission`, guarda la
ruta del lanzador. Después sitúate en un repositorio temporal con un commit inicial.
El ejemplo prepara una tarea shell y un cierre manual humano, sin consumir cuota de agentes.

```powershell
$forja = (Resolve-Path .\bin\forja.cmd).Path
```

En el repositorio temporal, crea el manifiesto y el lote. El directorio privado queda
fuera del repositorio.

```powershell
$proyecto = (Get-Location).Path
$sha = git rev-parse --verify HEAD
$python = python -X utf8 -c "import sys; print(sys.executable)"
$privado = Join-Path ([System.IO.Path]::GetTempPath()) "forja-mision-$([guid]::NewGuid())"
New-Item -ItemType Directory -Path $privado | Out-Null
$db = Join-Path $privado 'mission.sqlite3'
$manifiesto = Join-Path $privado 'mision.json'
$tareas = Join-Path $privado 'tareas.json'
'# Misión activa', 'Ejemplo local. Bloque demo reservado al operador. Publicación sin autorizar.' |
    Set-Content -LiteralPath 'activa.md' -Encoding UTF8

@{
    project_root = $proyecto
    scope_root = '.'
    handoff_path = 'activa.md'
    base_sha = $sha
} | ConvertTo-Json | Set-Content -LiteralPath $manifiesto -Encoding UTF8

$lote = @(
    @{
        id = 'generar'; block_id = 'demo'; base_sha = $sha
        agent = 'shell'; executor = 'shell'
        config = @{
            argv = @($python, '-c', "from pathlib import Path; Path('resultado.txt').write_text('ejemplo FORJA', encoding='utf-8')")
            cwd = '.'; write_root = '.'; timeout = 30
            outputs = @(@{path = 'resultado.txt'; kind = 'resultado'})
        }
    }
    @{
        id = 'revisar'; block_id = 'demo'; base_sha = $sha
        agent = 'manual'; executor = 'manual'; depends_on = @('generar')
        config = @{outputs = @(@{path = 'revision.txt'; kind = 'revision'})}
    }
)
ConvertTo-Json -InputObject $lote -Depth 8 |
    Set-Content -LiteralPath $tareas -Encoding UTF8

& $forja mission --db $db init demo --manifest $manifiesto
& $forja mission --db $db add demo --file $tareas
& $forja mission --db $db status demo
```

Pausa y reabre la admisión. El primer `run` devuelve 3 por pausa y el segundo
devuelve 3 porque queda el cierre manual. Comprueba en el handoff que `resultado.txt`
está vigente y que su SHA-256 coincide con el archivo.

```powershell
& $forja mission --db $db pause demo --reason 'Comprobar el corte'
& $forja mission --db $db run demo
& $forja mission --db $db resume demo --reason 'Continuar el ejemplo'
& $forja mission --db $db run demo
$relevo = & $forja mission --db $db handoff demo revisar | ConvertFrom-Json
$referencia = $relevo.references[0]
if ($referencia.status -ne 'current' -or
    (Get-FileHash -LiteralPath $referencia.path -Algorithm SHA256).Hash -ne $referencia.sha256 -or
    (Get-Content -Raw -LiteralPath $referencia.path) -ne 'ejemplo FORJA') {
    throw 'La evidencia generada no supera la revisión'
}
'Contenido y SHA-256 verificados' | Set-Content -LiteralPath 'revision.txt' -Encoding UTF8
& $forja mission --db $db complete demo revisar --evidence revision.txt
& $forja mission --db $db run demo
& $forja mission --db $db report demo --output informe.md
```

El último ciclo devuelve 0. El informe queda en `$db.private\informe.md`, con ambas
tareas completadas y sus evidencias.

```powershell
Get-Content -Encoding UTF8 -LiteralPath (Join-Path "$db.private" 'informe.md')
```

## Pausa y vuelta a la versión estable

1. El coordinador registra el motivo y el punto de continuación en «Misión activa».
   Ejecuta `pause ID --reason TEXT`, espera a que vuelva el runner activo y consulta
   `status ID`. Verifica el cierre del árbol de cada intento admitido a partir del
   resultado del supervisor. Si queda un intento huérfano, un ciclo con la base
   pausada concilia la recuperación sin admitir trabajo nuevo. Si el cierre sigue
   incierto, mantén la pausa y registra el bloqueo con su evidencia. Conserva los locks.
2. Con la admisión cerrada y las escrituras detenidas, exporta `report ID --output informe.md`.
   Respalda SQLite con la API `backup`. Copia el informe, el archivo de misión y las
   evidencias y capturas que deban conservarse a almacenamiento privado. Anota ID, SHA,
   secuencia de evento, versión de FORJA y raíces originales. Conserva las rutas
   relativas y coteja los SHA-256 de las copias con los originales y, para evidencias
   registradas, con los digests de la misión. Registra cualquier discrepancia.
3. Para volver desde `v0.5.0` a la candidata anterior, el integrador autorizado prepara un
   checkout separado de `9684326` (v0.5.0-rc.1, antecesor de `v0.5.0` en `main`). Esa
   versión solo lee bases de esquema v1: usa la copia `<base>.v1-*.sqlite3` que dejó la
   migración, o una base nueva. Las tareas con `executor: claude` no existen en v1.
   Para volver más atrás, `pre-estabilizacion-20261211` apunta a
   `15fcfd6731494165f7648782d03fedf2fcb155d0`, que también incluye `mission`.
   Si el objetivo es volver también antes de la unificación, usa
   `pre-unificacion-20261211` (`02993fc`) para cuota y coordinación manual.
   Si corresponde revertir una integración en Git, sigue el
   [flujo Git](GIT-WORKFLOW.md) con el integrador. Conserva el checkout candidato
   y la base original pausada mientras compruebas el retorno.
4. Comprueba una copia del respaldo con `status --json` del lector compatible.
   Coteja pausa, identidad, secuencia, raíces, handoff, hashes y efectos inciertos con
   «Misión activa». Ante una incompatibilidad, conserva el original y coordina por
   archivos hasta recuperar un lector compatible. Si se restaura la cola, conserva
   su área privada y concilia cualquier cambio de rutas antes de operar. Mantén una
   sola base operativa. El coordinador registra el ejecutable aprobado y el punto
   de continuación, conservando las reservas vigentes. Solo tras la autorización,
   ejecuta `resume` y después `run` por separado.

Este ejemplo respalda una base ya pausada y drenada a un archivo nuevo junto al original.
Comprueba integridad y claves foráneas antes de consultar la copia en solo lectura.
Usa el mismo ID que en el ejemplo anterior.

```powershell
$copia = Join-Path $privado 'respaldo.sqlite3'
@'
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

origen, destino = (Path(arg).resolve() for arg in sys.argv[1:])
destino.touch(exist_ok=False)
with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as fuente:
    with closing(sqlite3.connect(destino.as_uri() + "?mode=rw", uri=True)) as respaldo:
        fuente.backup(respaldo)
        if (respaldo.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                or respaldo.execute("PRAGMA foreign_key_check").fetchone() is not None):
            raise SystemExit("Respaldo invalido")
'@ | python -X utf8 - $db $copia
if ($LASTEXITCODE -ne 0) { throw 'El respaldo SQLite no se verificó' }
& $forja mission --db $copia status demo --json
```
