# Protocolo universal de adopción de FORJA

Documento canónico. Lo ejecuta igual Claude Code o Codex cuando el responsable escribe
**«Implementa FORJA en este proyecto»** (o pide adoptar, incorporar o actualizar FORJA), aunque el
proyecto todavía no mencione FORJA. No hace falta ningún otro prompt: si algo no está aquí ni en
los documentos que se enlazan, no está decidido y se pregunta.

`forja adopt` hace la parte determinista; el agente, la que exige criterio. Cómo se trabaja
después de adoptar: [ENGINEERING.md](ENGINEERING.md).

FORJA aporta metodología, herramientas y plantillas. Cada proyecto conserva sus especificaciones,
código, documentación, handoffs y reglas funcionales; FORJA no guarda copias de los proyectos.

## Registro de proyectos

### Proyectos adoptados

| Proyecto | Versión adoptada | Fecha · agente | Evidencia | Estado |
| --- | --- | --- | --- | --- |
| Reparto Bike 2 (RP2) | v0.3.0 (`bbbba66`) | 06/12/2026 · Claude Code | `docs/FORJA.md` del proyecto; encargo del responsable «RP2 — Sprint 2 · Misión de desarrollo FORJA» (06/12/2026) | Adoptado. v0.4.0-rc.1 (antes «v0.3.1 candidata»): instalada en local, pendiente de validar en el Sprint 3 (misión `fix-unico-0812`) |

En un proyecto adoptado, «Implementa FORJA en este proyecto» es una **actualización**. Una versión
candidata preparada en una rama no se registra como adoptada hasta que se valida.

### Proyectos en espera

Adopción **no autorizada todavía** en: NensGo, BrunoMath y CallejeroCAT, incluidos sus worktrees y
copias. Se reconocen por el nombre del proyecto, de su carpeta o de su remoto (sin distinguir
mayúsculas: `nensgo`, `brunomath`, `callejero`). Ante la duda, se tratan como protegidos. La
presencia de archivos aislados de FORJA no significa que estén adoptados.

Ningún agente los adopta por iniciativa propia. Si Dirección pide expresamente adoptar FORJA en
uno de ellos, esa invocación es la autorización (D-022): adóptalo con `--allow-protected` y
retíralo de esta lista en el mismo cambio. Ante una instrucción ambigua o indirecta, no modifiques
nada y pregunta.

## Reglas durante la adopción

- **FORJA solo se lee.** Las mejoras que descubras van al informe final; nunca se editan durante
  la adopción.
- **Preservación.** Lo que FORJA añade a un archivo existente va en un bloque con marcas estables
  o en un archivo nuevo. No se borra nada del proyecto, salvo las skills de OpenSpec idénticas a
  las generadas, que sustituye la skill `forja`.
- **Precedencia**: las reglas funcionales y las decisiones explícitas del proyecto prevalecen. La
  metodología de FORJA se aplica donde el proyecto no dice nada. Si chocan, no cambies la regla del
  proyecto: regístrala como desviación e infórmalo.
- **Git según FORJA**: rama propia, commits con Context/Changes/Validation/Notes, sin push, sin
  integrar en `main` y sin borrar ramas salvo autorización.
- **Verdad**: lo no comprobado se marca como no comprobado; un dato desconocido nunca se rellena
  con un valor que parezca real.

## Rutas

| | Windows (PowerShell/cmd) | Git Bash |
| --- | --- | --- |
| FORJA | `D:\dev\forja` | `/d/dev/forja` |
| Lanzador | `D:\dev\forja\bin\forja.cmd` | `/d/dev/forja/bin/forja` |

En este documento `forja` significa el lanzador por ruta absoluta (no está en el PATH, D-005).

## Instalación y actualización del ejecutable

Se hace una vez por equipo. Necesita Git, Python 3.11 o superior y, para las especificaciones,
Node 22.20 o superior con npm. Obtén el repositorio central desde la copia o el remoto autorizado
y prepara un checkout del tag publicado (`git clone https://github.com/dibrandon/forja.git` y
`git checkout v0.6.0`). La operación habitual usa `D:\dev\forja` en `main`.

```powershell
python --version
git rev-parse --verify HEAD
.\bin\forja.cmd --version
.\bin\forja.cmd setup           # instala el OpenSpec fijado en FORJA_HOME; usa la red
.\bin\forja.cmd setup --check
.\bin\forja.cmd quota status --offline
```

La versión estable devuelve `forja 0.6.0`. Usa un `FORJA_HOME` local, privado y escribible,
fuera de Git. Si necesitas otro intérprete, configura `FORJA_PYTHON` con su ruta completa para
esa sesión. La lectura offline comprueba la CLI de cuota con las observaciones locales. Los
arranques necesitan la comprobación de cuota y la autorización indicadas en la
[guía de operación](MISSIONS.md).

Para actualizar una instalación en uso:

1. Identifica el SHA anterior y conserva su checkout. Revisa el
   [changelog](../CHANGELOG.md) y registra con el coordinador qué misiones cambiarán
   de ejecutable. Pausa y drena cada misión activa y respalda base, evidencias e
   informe según el [procedimiento de rollback](MISSIONS.md#pausa-y-vuelta-a-la-versión-estable).
2. Prueba los comandos anteriores en el checkout aprobado. Sobre una copia de la
   base y con el lanzador nuevo, comprueba `mission --db <copia> status <id> --json`.
   Coteja identidad, SHA base, pausa, secuencia y raíces con el informe anterior.
   Usa una base privada nueva para el [ejemplo de operación](MISSIONS.md#ejemplo-en-powershell).
3. Cambia la ruta del lanzador que usa el operador. La primera apertura de escritura de una
   base v1 la migra a v2 y deja una copia `<base>.v1-*.sqlite3` junto a ella. Conserva una sola
   instancia de ejecución por misión. Verifica `status` sobre la base operativa antes de
   levantar la pausa. Si falla una comprobación, conserva la pausa y aplica el rollback.

## Bloques delimitados

Todo lo que FORJA añade a un archivo que no es suyo va entre marcas con identificador:
`<!-- forja:start <id> -->` y `<!-- forja:end <id> -->`. Identificadores: `discovery` (archivo
global de cada agente), `agents` (AGENTS.md), `claude` (CLAUDE.md), `mision-activa` (handoff) y
`version` (`docs/FORJA.md`).

- `discovery`, `agents`, `claude` y `version` son contenido de plantilla: una actualización los
  sustituye completos. Los datos del proyecto van en `docs/FORJA.md`, fuera de ellos.
- `mision-activa` contiene estado vivo: nunca se sustituye; solo se añaden los campos que falten
  y se corrigen los datos que Git contradiga (COLLABORATION.md §2.1).
- `docs/FORJA.md` es el registro de FORJA en el proyecto: sus datos se corrigen cuando dejan de
  ser ciertos, sin borrar filas del historial.
- Si un archivo tiene marcas duplicadas, sin cierre o con otro identificador, detente y pregunta.

## Pasos

### 1. Comprobar FORJA y tu entorno

1. Comprueba que existe `D:\dev\forja`. Si no existe, detente y pregunta.
2. Versión: `git -C D:/dev/forja describe --tags --always`, `branch --show-current` y
   `status --porcelain`. Lo normal es `main` sin cambios locales; si no, registra rama y SHA
   exactos en `docs/FORJA.md` y avísalo al principio del informe.
3. `forja setup --check`. Si falta el OpenSpec fijado, `forja setup` (instalación del equipo). Si
   no puede instalarse (sin Node o sin red), detente y dilo: `forja adopt` lo necesita.
4. Cuota propia: `forja quota check claude` o `forja quota check codex`. 0: continúa. 1: avisa y
   para. 2 (desconocido o antiguo), o si no puede ejecutarse: repite con `--offline`, anótalo como
   «no comprobado» y continúa.
5. Capacidades: ¿puedes escribir en el proyecto y en su `.git`? Sin escritura, entrega solo el
   diagnóstico. Si solo `.git` está bloqueado, `--apply` exige que el integrador cree antes la
   rama; deja los cambios sin commit y dilo.

### 2. Diagnosticar

1. Lee las instrucciones de agentes, `openspec/`, el handoff vigente y la documentación de
   desarrollo del proyecto. Anota las reglas propias: Git (identidad, integración, idioma),
   quién integra o publica, cuota, datos prohibidos, revisión y evidencias. Captura el estado
   previo de la verificación del proyecto.
2. `forja adopt <ruta>` (sin `--apply`, no escribe nada). Con `--json` enumera acciones,
   conflictos y pendientes.

| Código | Significado |
| --- | --- |
| 0 | Al día |
| 1 | Hay cambios pendientes |
| 2 | Hay conflictos que exigen decisión |
| 3 | Precondición incumplida |

| Modo que detecta | Condición | Qué hará `--apply` |
| --- | --- | --- |
| `nuevo` | Sin `openspec/` ni `docs/FORJA.md` | Prepara `openspec/` sin skills de OpenSpec y su `config.yaml`; instala la skill `forja`, los bloques `agents` y `claude`, `docs/FORJA.md`, el handoff y la coordinación de plantilla |
| `openspec` | `openspec/` sin `docs/FORJA.md` | Lo anterior sin inicializar: specs, cambios y archivo intactos; retira las skills de OpenSpec generadas |
| `actualizacion` | Existe `docs/FORJA.md` | Actualiza bloques y skill, retira las skills de OpenSpec generadas y registra la versión |
| `al-dia` | Nada que cambiar | Nada |

El handoff y la coordinación de plantilla solo se crean si el proyecto no tiene ya un bloque
`mision-activa` ni una carpeta de coordinación.

### 3. Preparar Git

`--apply` exige un repositorio Git, un proyecto no protegido y, si hay acciones, el árbol limpio
(sin acciones ni conflictos devuelve 0 aunque haya cambios sin confirmar; con conflictos, 2).

1. Si hay cambios sin confirmar que no son tuyos, no los toques: pregunta.
2. Identidad según [GIT-WORKFLOW.md](GIT-WORKFLOW.md) §1: `git config user.name`,
   `git config user.email`, `git var GIT_AUTHOR_IDENT`, `git var GIT_COMMITTER_IDENT`, firma y
   `gh auth status`. Si falta, configúrala **en el repositorio**. Si hay otra, no la cambies:
   pregunta. No toques la firma.
3. `git config merge.ff false` en el repositorio, salvo política distinta del proyecto
   (entonces, desviación).
4. Rama: `git switch -c chore/forja-adoption` (actualización: `chore/forja-update`). Si existe y
   no es una adopción interrumpida, añade la fecha (`-AAMMDD`).

### 4. Aplicar y decidir

`forja adopt <ruta> --apply`. En una actualización sustituye enteros los bloques `agents` y
`claude`: si los de una versión anterior difieren de la plantilla, `adopt` copia su contenido
literal en la sección «Bloques anteriores preservados por forja adopt» de `docs/FORJA.md`;
traslada desde ahí los datos del proyecto a sus campos (o desde el diff de Git) y deja la copia
como historial. Después, el agente resuelve lo que la herramienta no decide:

- **`PENDIENTE` y marcadores** de `docs/FORJA.md`, `AGENTS.md` (fuera del bloque) y `config.yaml`:
  complétalos con datos reales; lo que no puedas saber queda como `PENDIENTE: <qué falta>`.
- **Conflictos**: una skill `openspec*` personalizada se conserva; pregunta qué hacer con lo que
  tenga de propio. No fuerces un conflicto de marcas.
- **Reglas funcionales y desviaciones.** Compara lo anotado en el paso 2 con FORJA:

  | Tipo | Ejemplo | Qué hacer |
  | --- | --- | --- |
  | Falta en el proyecto | Sin flujo Git escrito | Se incorpora la convención de FORJA |
  | Ya cubierto | AGENTS.md ya exige pruebas antes de commit | No se duplica; se enlaza |
  | Choque | El proyecto exige squash u otra identidad | Se conserva lo del proyecto y se registra como desviación |
  | Duda | No se sabe quién es el responsable | `PENDIENTE` y se pregunta |

- **Coordinación y handoffs.** Entre `AGENTS.md` y su bloque deben quedar claros: coordinador
  vigente intercambiable y autorización de publicación en «Misión activa»; rama por bloque y
  reservas; revisión cruzada; `--no-ff`; órdenes cortas y contingencia Git. Si una instrucción
  antigua contradice esto y reconciliarlo exige tocar texto del proyecto fuera de los bloques,
  regístralo como desviación y pide decisión.
- **`config.yaml` preexistente**: incorpora solo las reglas de la plantilla que falten y no
  contradigan las suyas, sin cambiar su idioma.
- **Cuota**: si el proyecto tiene política propia, consérvala y cítala en `docs/FORJA.md`. Quota
  Monitor no se copia: se invoca por ruta absoluta.

### 5. Permisos de los agentes

Preflight de la política efectiva de cada superficie, anotado en `docs/FORJA.md` sin secretos:
reglas de ejecución de Codex cargadas, política de aprobación y modo de permisos de Claude Code.

- **Hooks.** `git config --show-origin --get core.hooksPath` (y `config.worktree` si
  `extensions.worktreeConfig` está activo). Si apuntan a una ruta del árbol de trabajo, quien
  escriba en el árbol puede plantar un hook que otro ejecutará fuera del sandbox: regístralo como
  riesgo y consulta.
- **No se conceden permisos globales nuevos.** Si hay reglas globales que escriben, publican,
  despliegan, tocan credenciales o ejecutan código variable fuera del sandbox, se informa. Solo se
  sanean con autorización, con copia y restauración (D-016).
- **Reglas o perfiles de proyecto.** Solo si FORJA tiene una plantilla validada en su piloto. Las
  candidatas de v0.3.1 (`templates/project/codex/forja-permissions.config.toml` y
  `templates/project/.codex/rules/forja-git.rules`) fueron **rechazadas por la revisión de
  seguridad 5 y esperan decisión de Dirección: no se instalan** ([PILOTO-GIT.md](PILOTO-GIT.md)).
- Sin plantilla validada, registra la capacidad Git de cada superficie y aplica la contingencia de
  [GIT-WORKFLOW.md](GIT-WORKFLOW.md) §8.

### 6. Validar y confirmar

1. `forja change validate --all` y la verificación del proyecto; compáralas con el estado previo.
   Si no puedes ejecutar algo, dilo.
2. `forja adopt <ruta>` con los cambios aplicados: no quedan acciones pendientes y cualquier
   conflicto que siga está registrado en `docs/FORJA.md` como decisión pendiente.
3. Preservación: `git status --short` muestra solo lo de la adopción;
   `git diff --diff-filter=D --name-only HEAD` solo lista skills de OpenSpec retiradas (y
   `.agents/skills/.openspec-target`); en los demás archivos previos, fuera de los bloques, de la
   skill `forja` y de `docs/FORJA.md`, solo hay líneas añadidas; `openspec/specs/` y
   `openspec/changes/` no cambian.
4. Commit `chore(forja): adopt FORJA <versión> conventions` con Context/Changes/Validation/Notes,
   la identidad del responsable y la trazabilidad de GIT-WORKFLOW §1. Si tu sandbox no puede
   escribir en `.git`, deja los cambios sin commit y dilo; el integrador los confirma y corrige en
   `docs/FORJA.md` y «Misión activa» lo que deje de ser cierto, en el mismo commit.
5. `git status` limpio tras el commit. Sin push ni integración en `main` salvo autorización.
6. Informe al responsable: modo, cambios, desviaciones, pendientes, validación real, lo no
   comprobado y siguiente paso.

## Actualización y repetición

Los mismos pasos. Si `forja adopt` dice `al-dia` (código 0), no crees rama, commit ni fila de
historial: informa de lo que comprobaste. Una segunda `--apply` no cambia nada. Una adopción
interrumpida se reanuda en su rama: confirma o descarta lo aplicado antes de repetir `--apply`,
que exige el árbol limpio. Si la versión nueva queda en una rama sin integrar ni validar,
`docs/FORJA.md` la registra como candidata, con su base y la validación pendiente.

## Migración desde OpenSpec

No se convierten datos: especificaciones, cambios activos y archivo siguen válidos. Sin cola, el
`tasks.md` de un cambio activo sigue siendo la autoridad (nivel 1); al abrir una misión,
`forja change plan` lo enlaza.

| Escenario | Punto de partida | Modo | Qué cambia |
| --- | --- | --- | --- |
| Proyecto nuevo | Sin OpenSpec ni FORJA | `nuevo` | Se crea `openspec/` y se instala FORJA |
| Proyecto con OpenSpec | `openspec/` y skills `openspec-*` | `openspec` | Entra FORJA; la skill `forja` sustituye a las skills generadas |
| Proyecto con FORJA y OpenSpec | Además, `docs/FORJA.md` | `actualizacion` | Bloques, skill y versión; mismo relevo de skills |

El paquete global de OpenSpec, si existe, no se desinstala ni se modifica. Las skills
personalizadas se conservan y se informan.

**Recuperación con Git.** `adopt` solo escribe dentro del proyecto y con el árbol limpio, así que:

- antes del commit: `git restore --staged --worktree .`, revisa `git status` y retira los archivos
  nuevos que creó la adopción;
- con commit sin integrar: vuelve a la rama anterior; la rama de adopción se borra solo con
  autorización;
- ya integrado: `git revert -m 1 <merge>` (o `git revert <commit>`).

### RP2 y CallejeroCAT

Procedimiento preparado; **ninguno de los dos se modifica en v0.6.0**.

| Proyecto | Situación registrada | Escenario |
| --- | --- | --- |
| RP2 (`D:\dev\nuevo-reparto-v2\reparto-bike-2`) | FORJA v0.3.0 adoptado, OpenSpec con un cambio activo, 7 + 7 skills de OpenSpec | FORJA + OpenSpec (`actualizacion`) |
| CallejeroCAT (`D:\dev\callejero-cat`) | OpenSpec sin FORJA, 7 + 7 skills | Proyecto con OpenSpec (`openspec`) |

- **RP2**: cuando se encargue, sigue los pasos en `chore/forja-update`. Comprueba que el cambio
  activo no cambia, traslada a `docs/FORJA.md` los datos que tengan sus bloques `agents` y
  `claude` y revisa lo pendiente de la v0.4.0-rc.1 antes de registrar la versión. Si sus skills
  proceden de otra versión de OpenSpec, `adopt` las conservará y habrá que decidir.
- **CallejeroCAT**: **sigue en proyectos en espera** hasta que Dirección lo ordene. Solo entonces
  se adopta, con `--allow-protected`.

La situación de la tabla se vuelve a comprobar con el diagnóstico antes de aplicar.

## Las instrucciones cortas

En un proyecto adoptado, cualquiera de los dos agentes las entiende igual. Detalle en
[COLLABORATION.md](COLLABORATION.md) §2 y §2.1.

| Instrucción | Qué hace el agente |
| --- | --- |
| «Implementa FORJA en este proyecto» | Este protocolo |
| «Inicia <misión>» | Lee AGENTS.md y el handoff, consulta cuotas, elige nivel ([ENGINEERING.md](ENGINEERING.md)), reserva archivos, rellena «Misión activa» como coordinador y empieza o delega |
| «Continúa la misión» | Lee «Misión activa», la contrasta con Git, comprueba cuota, autorización, reservas y permisos y sigue desde el punto de continuación |
| «Asume la coordinación» | Lo mismo, y registra el relevo sin que haya dos coordinadores. Respeta las reservas del anterior |

## Descubrimiento (instalación una vez por equipo)

Para que la instrucción funcione en proyectos que aún no mencionan FORJA, cada agente carga en
todas sus sesiones un bloque breve que solo indica dónde está FORJA y este documento. Fuente:
[templates/global/forja-discovery.md](../templates/global/forja-discovery.md).

| Agente | Archivo global nativo | Estado |
| --- | --- | --- |
| Claude Code | `%USERPROFILE%\.claude\CLAUDE.md` (memoria de usuario) | Instalado 06/12/2026; no existía antes |
| Codex | `%USERPROFILE%\.codex\AGENTS.md` (instrucciones globales) | Instalado 06/12/2026; estaba vacío (copia `AGENTS.md.forja-backup-20261206T210951`) |

Instalación o actualización (con copia previa, AGENTS.md regla 5):

1. Copia el archivo actual a `<archivo>.forja-backup-AAAAMMDDTHHMMSS` (si no existe, anótalo).
2. Si ya contiene el bloque `discovery`, sustitúyelo; si no, añade al final el contenido de
   `templates/global/forja-discovery.md`.
3. Reversión: borra el bloque entre `forja:start discovery` y `forja:end discovery` (o restaura la
   copia; en Claude Code, borra el archivo si no existía).

El bloque no contiene metodología: los cambios del protocolo no exigen reinstalarlo, salvo que
FORJA cambie de ruta.
