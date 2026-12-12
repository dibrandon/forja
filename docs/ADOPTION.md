# Protocolo universal de adopción de FORJA

Documento canónico. Lo ejecuta igual Claude Code o Codex cuando el responsable escribe
**«Implementa FORJA en este proyecto»** (o pide adoptar, incorporar o actualizar FORJA), aunque el
proyecto todavía no mencione FORJA. No hace falta ningún otro prompt: si algo no está aquí ni en
los documentos que se enlazan, no está decidido y se pregunta.

FORJA aporta metodología, herramientas y plantillas. Cada proyecto conserva sus especificaciones,
código, documentación, handoffs y reglas funcionales; FORJA no guarda copias de los proyectos.

## Registro de proyectos

### Proyectos adoptados

| Proyecto | Versión adoptada | Fecha · agente | Evidencia | Estado |
| --- | --- | --- | --- | --- |
| Reparto Bike 2 (RP2) | v0.3.0 (`bbbba66`) | 06/12/2026 · Claude Code | `docs/FORJA.md` del proyecto; encargo del responsable «RP2 — Sprint 2 · Misión de desarrollo FORJA» (06/12/2026) | Adoptado. v0.4.0-rc.1 (antes «v0.3.1 candidata»): instalada en local, pendiente de validar en el Sprint 3 (misión `fix-unico-0812`) |

En un proyecto adoptado, «Implementa FORJA en este proyecto» sigue la **actualización controlada**
(abajo). Una versión candidata preparada en una rama no se registra como adoptada hasta que se
valida.

### Proyectos en espera

Adopción **no autorizada todavía** en: NensGo, BrunoMath y CallejeroCAT, incluidos sus worktrees y
copias. Se reconocen por el nombre del proyecto, de su carpeta o de su remoto (sin distinguir
mayúsculas: `nensgo`, `brunomath`, `callejero`). Ante la duda, se tratan como protegidos. La
presencia de archivos aislados de FORJA no significa que estén adoptados.

Ningún agente los adopta por iniciativa propia. Si Dirección pide expresamente adoptar FORJA en
uno de ellos, esa invocación es la autorización (D-022): adóptalo y retíralo de esta lista en el
mismo cambio. Ante una instrucción ambigua o indirecta, no modifiques nada y pregunta.

## Reglas durante la adopción

- **FORJA solo se lee.** Las mejoras que descubras van al informe final; nunca se editan durante
  la adopción.
- **Nada se sobrescribe ni se borra.** Lo que FORJA añade a un archivo existente va en un bloque
  con marcas estables (sección «Bloques delimitados») o en un archivo nuevo.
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
| OpenSpec | `openspec.cmd` (en PowerShell, `openspec` puede fallar por la política de scripts) | `openspec` |

En este documento `forja` significa el lanzador por ruta absoluta (no está en el PATH, D-005).

## Instalación y actualización del ejecutable

Usa Git y Python 3.11 o superior. FORJA se ejecuta desde un checkout y usa la biblioteca
estándar. Para instalarlo, obtén el repositorio central desde la copia o el remoto autorizado
y prepara un checkout del tag publicado (`git clone https://github.com/dibrandon/forja.git`
y `git checkout v0.5.0`). La operación habitual usa `D:\dev\forja` en `main`.

Desde el checkout elegido, comprueba los comandos básicos en PowerShell o con el lanzador
equivalente `bin/forja` en Bash.

```powershell
python --version
git rev-parse --verify HEAD
.\bin\forja.cmd --version
.\bin\forja.cmd mission --help
.\bin\forja.cmd quota status --offline
```

La versión estable devuelve `forja 0.5.0`. Usa un `FORJA_HOME` local, privado y escribible,
fuera de Git. Si necesitas seleccionar otro intérprete, configura `FORJA_PYTHON` con
su ruta completa para esa sesión. La lectura offline comprueba la CLI de cuota con
las observaciones locales disponibles. Los arranques necesitan la comprobación de
cuota y la autorización indicadas en la [guía de operación](MISSIONS.md).

Para actualizar una instalación en uso:

1. Identifica el SHA anterior y conserva su checkout. Revisa el
   [changelog](../CHANGELOG.md) y registra con el coordinador qué misiones cambiarán
   de ejecutable. Pausa y drena cada misión activa y respalda base, evidencias e
   informe según el [procedimiento de rollback](MISSIONS.md#pausa-y-vuelta-a-la-versión-estable).
2. Prueba los comandos anteriores en el checkout aprobado. Sobre una copia de la
   base y con el lanzador nuevo, comprueba `mission --db <copia> status <id> --json`.
   Coteja identidad, SHA base, pausa, secuencia y raíces con el informe anterior.
   Usa una base privada nueva para el [ejemplo de operación](MISSIONS.md#ejemplo-en-powershell).
3. Cambia la ruta del lanzador que usa el operador (`drive` sustituye a los drivers
   privados). La primera apertura de escritura de una base v1 la migra a v2 y deja una
   copia `<base>.v1-*.sqlite3` junto a ella. Conserva una sola instancia de ejecución por misión. Verifica
   `status` sobre la base operativa antes de levantar la pausa. Si falla una
   comprobación, conserva la pausa y aplica el rollback.

La adopción o actualización de plantillas en un proyecto sigue el protocolo de abajo
y su [actualización controlada](#segunda-ejecución-actualización-controlada).

## Bloques delimitados

Todo lo que FORJA añade a un archivo que no es suyo va entre marcas con identificador:
`<!-- forja:start <id> -->` y `<!-- forja:end <id> -->`. Identificadores: `discovery` (archivo
global de cada agente), `agents` (AGENTS.md), `claude` (CLAUDE.md), `mision-activa` (handoff).

- `discovery`, `agents` y `claude` son contenido de plantilla: una actualización los sustituye
  completos, conservando los datos del proyecto ya rellenados en ellos.
- `mision-activa` contiene estado vivo: nunca se sustituye por la plantilla; solo se añaden los
  campos que falten y se corrigen los datos que Git contradiga (COLLABORATION.md §2.1).
- `docs/FORJA.md` es el registro de FORJA en el proyecto: sus datos se corrigen cuando dejan de
  ser ciertos (rama, estado, pendientes resueltos), sin borrar filas del historial.
- Si un archivo tiene marcas duplicadas, sin cierre o con otro identificador, detente y pregunta.

## Pasos

### 1. Localizar FORJA, su versión y tus capacidades

1. Comprueba que existe `D:\dev\forja`. Si no existe, detente y pregunta.
2. Versión: `git -C D:/dev/forja describe --tags --always`, `git -C D:/dev/forja branch
   --show-current` y `git -C D:/dev/forja status --porcelain` (detecta también archivos sin
   seguimiento). El detalle de cada versión está en `CHANGELOG.md`. Lo normal es `main` sin cambios
   locales; si no, no pares: registra la rama y el SHA exactos (`git -C D:/dev/forja rev-parse
   --short HEAD`) en `docs/FORJA.md` y avísalo al principio del informe.
3. Lee este documento entero. Consulta [GIT-WORKFLOW.md](GIT-WORKFLOW.md) y
   [COLLABORATION.md](COLLABORATION.md) cuando un paso lo pida.
4. Cuota propia: `forja quota check claude` o `forja quota check codex`. 0: continúa. 1: avisa y
   para. 2 (desconocido o antiguo) o la consulta no puede ejecutarse en tu entorno: repite con
   `--offline`, anota el resultado como «no comprobado» y continúa (la adopción no delega trabajo
   en el otro agente).
5. Capacidades: ¿puedes escribir en el proyecto y en su `.git` (`git status`; crear la rama es la
   primera escritura)? ¿Están `openspec` y `node`? Si no puedes escribir archivos, entrega solo el
   diagnóstico (pasos 2 a 4) y el punto de relevo. Si solo `.git` está bloqueado, sigue y deja los
   cambios sin commit, diciéndolo en el informe.

### 2. Identificar el repositorio y elegir modo

1. `git rev-parse --show-toplevel`. Si no es un repositorio Git, detente y pregunta.
2. Si el proyecto está en «Proyectos en espera», detente y pide confirmación.
3. `git status --short` y `git diff --cached --stat`. Si hay cambios sin confirmar que no son de
   una adopción anterior de FORJA, no los toques: pregunta.
4. **Modo**:
   - `docs/FORJA.md` existe: **actualización** (sección «Segunda ejecución»).
   - No existe, pero hay marcas `forja:start`, una rama `chore/forja-adoption*` o cambios sin
     confirmar de FORJA: **adopción interrumpida**. Sigue en esa rama, comprueba qué pasos están
     hechos y reanuda desde el primero incompleto; no rehagas lo hecho.
   - Ninguna de las anteriores: **adopción inicial**.
5. Inventario: README, AGENTS.md, CLAUDE.md, `.claude/`, `.agents/`, `.codex/`, `openspec/`,
   `docs/`, handoffs (`HANDOFF*`, `handoffs/`), carpeta de coordinación, gestor de paquetes,
   comandos de prueba y CI.

### 3. Leer lo existente

Lee todas las instrucciones de agentes, la configuración y las specs de OpenSpec, los cambios
activos, el handoff vigente y la documentación de desarrollo. Anota las reglas del proyecto que
afectan a la metodología: Git (identidad, integración, idioma de los commits), quién integra o
publica, políticas de cuota, datos prohibidos, revisión, evidencias. Captura el estado previo:
`openspec validate --all --strict` y la verificación del proyecto, si existen.

### 4. Detectar incompatibilidades y preparar Git

1. Compara lo anotado con FORJA:

   | Tipo | Ejemplo | Qué hacer |
   | --- | --- | --- |
   | Falta en el proyecto | sin flujo Git escrito | Se incorpora la convención de FORJA |
   | Ya cubierto | AGENTS.md ya exige pruebas antes de commit | No se duplica; se enlaza |
   | Choque | el proyecto exige squash; usa otra identidad Git | Se conserva lo del proyecto y se registra como desviación |
   | Duda | no se sabe quién es el responsable | `PENDIENTE` en `docs/FORJA.md` y se pregunta |

2. Identidad efectiva según [GIT-WORKFLOW.md](GIT-WORKFLOW.md) §1: `git config user.name`,
   `git config user.email`, `git var GIT_AUTHOR_IDENT`, `git var GIT_COMMITTER_IDENT`, firma
   (`git config commit.gpgsign`) y `gh auth status`. Si falta, configúrala **en el repositorio**
   con la identidad del responsable que fija GIT-WORKFLOW. Si hay otra configurada, no la cambies:
   pregunta. No toques la firma.
3. `git config merge.ff false` en el repositorio, salvo que el proyecto tenga otra política
   (entonces, desviación).
4. Rama: `git switch -c chore/forja-adoption` (actualización: `chore/forja-update`). Si existe y
   no es una adopción interrumpida, usa un sufijo con la fecha (`-AAMMDD`).

### 5. Incorporar las convenciones sin destruir

Plantillas en `D:\dev\forja\templates\project\`. Sustituye cada `{{…}}` con datos reales del
proyecto; lo que no puedas saber queda como `PENDIENTE: <qué falta>`.

| Pieza | Si no existe | Si existe |
| --- | --- | --- |
| `AGENTS.md` | Copiar la plantilla y completarla | Añadir al final solo el bloque `agents` de la plantilla; no duplicar lo que el archivo ya cubre |
| `CLAUDE.md` | Copiar la plantilla | Si no contiene la importación `@AGENTS.md` (un enlace no basta: Claude Code solo carga el archivo con `@`), añadir el bloque `claude` de la plantilla, que la incluye |
| Handoff | `docs/HANDOFF.md` desde la plantilla | Mantener el del proyecto y añadir arriba el bloque `mision-activa`; anotar su ruta en `docs/FORJA.md` |
| Coordinación | `docs/coordination/` con `BRIEF.md` y `REVIEW.md` | Usar la carpeta existente y añadir las plantillas que falten |

Mantén AGENTS.md normativo y breve (unas 120 líneas): el detalle se enlaza.

### 6. OpenSpec

- **Sin `openspec/`**: `openspec init --tools claude,codex --language es --scope project`; después
  sustituye el `openspec/config.yaml` generado por la plantilla y complétala.
- **Con `openspec/`**: **nunca** ejecutes `openspec init` ni `openspec update` en el proyecto (en
  modo no interactivo pueden migrar o limpiar archivos). No toques `specs/`, `changes/` ni
  `changes/archive/`. Si faltan las skills de uno de los dos agentes (`.claude/skills/openspec-*`,
  `.agents/skills/openspec-*`), genera las integraciones en un directorio temporal vacío
  (`openspec init --tools claude,codex --scope project <tmp>`) y copia al proyecto **solo** los
  archivos que falten. Incorpora a `openspec/config.yaml` solo las reglas de la plantilla que
  falten y no contradigan las suyas, sin cambiar su idioma.
- Si falta la CLI de OpenSpec, no la instales: registra `PENDIENTE` y sigue.

### 7. Quota Monitor

Nunca se copia al proyecto: se invoca por ruta absoluta. Anota en el registro `forja quota status`
(o `--offline` si tu entorno no puede lanzar procesos externos). `forja quota doctor` es opcional:
diagnostica el equipo, no el proyecto. Si el proyecto tiene su propia política de cuota (por
ejemplo, «no lanzar bloques si Codex supera el 80 %»), se conserva y se cita en `docs/FORJA.md`.

### 7b. Permisos de los agentes

Preflight de la política efectiva de cada superficie, registrado por superficie:

- reglas de ejecución de Codex cargadas (archivo global y de proyecto);
- política de aprobación (plugin y `codex exec`: `never`; VS Code: `on-request`);
- modo de permisos de Claude Code.

Se registra en `docs/FORJA.md`, sin copiar secretos.

- **Hooks.** Comprueba `git config --show-origin --get core.hooksPath` (y `config.worktree` si
  `extensions.worktreeConfig` está activo). Si los hooks apuntan a una ruta del árbol de trabajo,
  cualquier agente que escriba en el árbol podría plantar un hook que otro ejecutará fuera del
  sandbox. Regístralo como riesgo y consulta al responsable.
- **No se conceden permisos globales nuevos.** Si el preflight encuentra reglas globales que
  escriben, publican, despliegan, tocan credenciales o ejecutan código variable fuera del
  sandbox, se informa al responsable. Solo se sanean con su autorización, con copia y
  restauración (FORJA D-016).
- **Reglas o perfiles de proyecto.** Solo se instalan si FORJA tiene una plantilla validada en su
  piloto. Plantillas candidatas de v0.3.1, **rechazadas por la revisión de seguridad 5 y pendientes de decisión de Dirección: no se instalan**:
  `templates/project/codex/forja-permissions.config.toml` (perfil, fuera del repositorio) y
  `templates/project/.codex/rules/forja-git.rules` (reglas solo de restricción). Resultados en
  FORJA `docs/PILOTO-GIT.md`. En ese caso: copia previa, aplicación idempotente (una segunda ejecución no duplica
  reglas), verificación por superficie (`codex execpolicy check` y caso real) y procedimiento de
  restauración documentado en `docs/FORJA.md`.
- **Mientras no haya plantilla validada**, se registra la capacidad Git de cada superficie y se
  aplica la contingencia de FORJA `docs/GIT-WORKFLOW.md` §8.

### 8. Coordinación, revisión y handoffs

Comprueba que, entre AGENTS.md y su bloque `agents`, quedan descritos:

- un coordinador vigente intercambiable y la autorización de publicación en «Misión activa»;
- rama por bloque, worktrees y registro único de reservas con liberación explícita;
- revisión cruzada en una ronda;
- integración con `--no-ff`;
- las órdenes cortas;
- la contingencia Git con el párrafo de trazabilidad (FORJA GIT-WORKFLOW §1 y §8).

Las instrucciones antiguas del proyecto que contradigan estas reglas comunes se reconcilian **dentro de los bloques
delimitados**. Por
ejemplo, «Claude integra siempre» frente a coordinador vigente, o el estado en un archivo distinto
de «Misión activa». Las responsabilidades particulares legítimas se conservan y se registran como
particularidad (p. ej., quién escribe en Jira). Si la reconciliación exige tocar texto del proyecto
fuera de los bloques, se registra como desviación y se pide decisión al responsable, salvo que una
orden expresa lo autorice.

### 9. Registrar

Crea `docs/FORJA.md` desde la plantilla **antes de validar**, para que entre en el mismo commit:
versión de FORJA, fecha, agente, modo, ruta del handoff y de la coordinación, estado de OpenSpec,
particularidades, desviaciones con su motivo, pendientes y una fila de historial.

### 10. Validar y confirmar

1. `openspec validate --all --strict` y la verificación del proyecto; compáralas con el estado
   previo del paso 3. Si no puedes ejecutar algo, dilo.
2. Preservación: `git status --short` (incluye archivos nuevos y preparados) muestra solo lo que
   añadiste; `git diff --diff-filter=D --name-only HEAD` vacío; en cada archivo previo,
   `git diff HEAD -- <archivo>` solo contiene líneas añadidas, salvo dentro de los bloques
   delimitados y en `docs/FORJA.md` (modo actualización).
3. Commit `chore(forja): adopt FORJA <versión> conventions` con Context/Changes/Validation/Notes,
   la identidad del responsable y el párrafo de trazabilidad según GIT-WORKFLOW §1. Si tu
   sandbox no puede escribir en `.git`, deja los cambios sin commit y dilo. El agente que después
   revise y confirme esos cambios (integrador) crea la rama, aplica lo que el sandbox no pudo
   (por ejemplo, `merge.ff`) y corrige en `docs/FORJA.md` y en «Misión activa» lo que deja de ser
   cierto (rama, commit pendiente) en el mismo commit.
4. `git status` limpio tras el commit. Sin push ni integración en `main` salvo autorización.
5. Informe al responsable: modo, cambios, desviaciones, pendientes, validación real, lo no
   comprobado y siguiente paso.

## Segunda ejecución (actualización controlada)

Con `docs/FORJA.md` presente, «Implementa FORJA en este proyecto» es una **comprobación**, no una
reinstalación:

1. Pasos 1 a 3 igual, **sin escrituras**: el paso 4 (rama, `merge.ff`) solo se ejecuta si el
   diagnóstico encuentra algo que cambiar.
2. Compara la versión registrada con la vigente y lee en `CHANGELOG.md` lo que ha cambiado.
3. Comprueba las piezas de los pasos 5 a 8. Repara solo lo que falte o esté roto, actualiza los
   bloques de plantilla y corrige los datos desactualizados de `docs/FORJA.md` y «Misión activa»
   según «Bloques delimitados». Nunca vuelvas a copiar una plantilla sobre un archivo existente
   ni dupliques secciones.
4. **Sin nada que cambiar**: no crees rama, commit ni fila de historial; informa de que está al día
   y de lo que comprobaste.
5. **Con cambios**: rama `chore/forja-update`, fila de historial (y versión nueva si cambió),
   validación y commit como en el paso 10.
6. **Idempotencia**: repetir la actualización justo después no produce cambios: ni bloques ni
   reglas duplicados, ni filas de historial nuevas.
7. **Candidato frente a adoptado**: si la versión nueva queda preparada en una rama sin integrar ni
   validar, `docs/FORJA.md` la registra como candidata, con su base y la validación pendiente.

## Las instrucciones cortas

En un proyecto adoptado, cualquiera de los dos agentes las entiende igual. Detalle en
[COLLABORATION.md](COLLABORATION.md) §2 y §2.1.

| Instrucción | Qué hace el agente |
| --- | --- |
| «Implementa FORJA en este proyecto» | Este protocolo (inicial, interrumpida o actualización) |
| «Inicia <misión>» (p. ej. «Inicia el Sprint 2») | Lee AGENTS.md y el handoff, consulta cuotas, propone en OpenSpec si cambia el comportamiento, divide en bloques con archivos reservados, rellena «Misión activa» como coordinador y empieza o delega |
| «Continúa la misión» | Lee «Misión activa» y la contrasta con Git (`git worktree list`, ramas, cambios sin confirmar). Comprueba cuota, autorización, reservas y permisos, verifica el punto de continuación y sigue desde ahí |
| «Asume la coordinación» | Lo mismo, y además registra el relevo en «Coordinador vigente» y en el historial, sin que haya dos coordinadores a la vez. Respeta las reservas del anterior (liberación explícita) |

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
