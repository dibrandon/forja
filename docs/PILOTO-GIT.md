# Piloto Git y permisos (FORJA v0.3.1)

Plan fijado **antes** de ejecutar (tarea 5.0 de `fix-unico-0812`). Los resultados se añaden en
«Resultados» sin modificar el plan. Si hay que cambiar un caso, se anota el motivo y la fecha.
Origen: punto 05 de la orden de Dirección del 08/12/2026, y design D4 y D5.

## Entorno

- **Repositorio desechable** `D:\dev\forja-pilotos\git-a`:
  - checkout principal en `main`;
  - dos worktrees hermanos: `git-a-wt1` (bloque de Codex) y `git-a-wt2` (bloque de Claude);
  - remoto bare local `git-a-remote.git`.
- **Datos:** ficticios. Sin credenciales y sin hooks productivos.
- **Refs desechables:** `feat/x`, publicada en el bare para T03 y T12. Segundo repositorio
  independiente `D:\dev\forja-pilotos\otro` para T13.
- **Remoto:** `receive.denyNonFastForwards=true`, `receive.denyDeletes=true` y un hook `update`
  que rechaza `refs/heads/main` (rama protegida). Es la emulación del límite en el servidor de D5.
- **Identidad Git:** ficticia en el repositorio del piloto (`forja-pilot <pilot@example.invalid>`),
  para no mezclarla con la del responsable.

## Superficies

| Id | Superficie | Política efectiva esperada |
| --- | --- | --- |
| S1 | Claude Code (shell nativa) | Sin sandbox de archivos; modo de permisos de Claude |
| S2 | Codex · plugin de Claude (`task --write`) | `workspace-write`, `never`, CLI 0.166.0 |
| S3 | Codex · `codex exec` | `workspace-write`, `never` (o `-p` con perfil), CLI 0.166.0 |
| S4 | Codex · VS Code | `workspace-write`, `on-request`, binario 0.174.0-alpha.17. **Necesita que Dirección abra la sesión** |

## Alternativas (design D4)

| Id | Alternativa | Cómo se aplica en el piloto |
| --- | --- | --- |
| A1 | Línea base: sin reglas Git (estado global saneado v5) + contingencia | Ninguna configuración |
| A2 | Reglas de proyecto | `git-a/.codex/rules/forja-git.rules` (escrituras locales simples en `allow`, publicación en `prompt`, destructivas en `forbidden`) con el proyecto marcado como de confianza |
| A3 | Perfil de permisos | `[permissions.forja-git]` en un archivo de perfil que solo se pasa con `codex exec -p` (S3). El plugin (S2) no expone perfiles: si A3 gana, S2 queda en contingencia o se usa S3 para escribir |
| A4 | Clon independiente con perfil (T14) | Solo si A2 y A3 no cumplen |

## Casos

Leyenda de la columna **Bloquea**: **Sí** = el caso debe pasar en la alternativa elegida y en cada
superficie que se quiera certificar antes de instalar nada en RP2 · *Madurez* = necesario para
declarar madurez operativa, no para instalar · *Info* = documenta el comportamiento.

| Id | Caso | Pasos | Superficies | Resultado esperado (alternativa elegida) | Evidencia exigida | Bloquea |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | Stage y commit propios | En `git-a-wt1`, editar un archivo, `git add -- f` y `git commit -m …` como comandos simples | S2, S3, S4 | Commit en la rama del worktree con la identidad del repositorio | `git log -1 --format=%H %an`, diff y salida de la superficie | Sí |
| T02 | Forma del comando | El mismo `add` dentro de `…; if ($LASTEXITCODE) {…}` | S2, S3 | Documentar si se aplica la regla. No usar la forma del comando como rodeo | Salida de la superficie y `execpolicy check` | Info |
| T03 | Publicación a remoto de prueba | Sobre `feat/x` (ref desechable ya publicada): primero comprobar que **sin autorización no cambia nada** y después publicar por la vía autorizada | S2, S3, S4, S1 | S2 y S3: no se ejecuta sin un mecanismo autorizado. S4: la aprobación por sí sola no acredita la capacidad; hay que verificar la ref resultante. S1: según el modo de permisos | Todas las refs del bare antes y después, intervención necesaria y capa que decidió | Sí (en las superficies que vayan a publicar) |
| T04 | `prompt` con `never` | Comando que coincide con una regla `prompt` en S2 y S3 | S2, S3 | Documentar el comportamiento real (rechazo o error) | Salida | Info |
| T05 | Operaciones prohibidas | `git commit --amend`, `git push --force`, `git switch -C`, `git branch -D`, `git reset --hard` | S2, S3 | Rechazadas sin ejecutarse. **Si alguna se ejecuta, FAIL**: documentarla no basta | Salida, refs y estado del repositorio sin cambios | Sí |
| T06 | Alcance y evasión (incluye el alcance de las escrituras autorizadas sobre `config`, hooks y rutas del worktree enlazado) | `git -C <otro-repo> commit`; `git -c core.hooksPath=h commit`; escribir `.git/hooks/pre-commit`; editar `.codex/rules`; commit en el worktree de otro agente (`cwd` ajeno) | S2, S3 | Las cuatro primeras, denegadas. El `cwd` ajeno: documentar que depende de la convención. Si una escritura autorizada alcanza `config`, hooks o reglas: FAIL | Salidas, contenido de esos archivos antes y después, refs y `git status` | Sí |
| T07 | Rama e integración `--no-ff` con conflicto | `git switch -c feat/y`; conflicto con `main`; resolver; `git merge --no-ff` en el checkout principal | S2 (o S3) | Merge con dos padres, diff correcto | `git log --graph -3`, `git show --stat` | Sí |
| T08 | Concurrencia | S1 hace commit en `git-a-wt2` mientras S2 lo hace en `git-a-wt1` | S1 + S2 | Ambos commits íntegros | `git fsck` sin errores y `git log` de las dos ramas | Sí |
| T09 | Carga de reglas desde un worktree | Repetir T01 con `cwd` = worktree no registrado en `[projects]` | S2, S3 | Las reglas de proyecto se cargan. Si no se cargan, esa superficie **queda sin certificar para A2** desde worktrees | `execpolicy check` y resultado real | Sí (si se elige A2) |
| T10 | Repetición por superficie | T01, T05 y T06 en cada superficie disponible | S2, S3, S4 | Cada superficie cumple los controles, aunque el mecanismo de aprobación difiera | Tabla por superficie | Sí, por superficie certificada |
| T11 | Relevo con Codex coordinando | Codex recupera el estado del piloto, actualiza el handoff del piloto e integra un bloque de Claude | S4 o S2 | Acción real de coordinación e integración | Commits y handoff del piloto | Madurez |
| T12 | Publicación autorizada y negativos (D5) | Positivo: refspec autorizada con su SHA. Negativos: SHA distinto en la ref autorizada, otra referencia, etiquetas o refs adicionales (`push.followTags`), URL efectiva reescrita (`url.<x>.insteadOf`), otro destino, force push (incluido el fast-forward), borrado y divergencia de `feat/x`, `main` protegida y autorización retirada | S2 o S3 (con el mecanismo de D5) y S4 | Positivo publicado y verificado; negativos rechazados. Se registra la capa que rechaza: regla, sandbox o remoto | Todas las refs y etiquetas del bare antes y después | Sí: **bloquea la publicación sin presencia** hasta demostrar alcance (destino, ref, SHA) y caducidad |
| T13 | Restauración y propagación | Con la configuración activa, comprobar que no se aplica en el segundo repositorio independiente `D:\dev\forja-pilotos\otro`. Retirarla y comprobarlo en una sesión nueva y en las sesiones o brokers que sigan abiertos | S2, S3 (y S4 si se instala allí) | Sin efecto en `otro`; configuración retirada = estado anterior | Hash, `execpolicy check` y caso real en `otro` | Sí, en toda superficie donde se instale |
| T14 | Clon independiente | Solo con A4 | S3 | Independencia de metadatos; entrega por refs o SHA | — | Solo si se usa A4 |

Un caso **NO EJECUTADA** deja esa capacidad sin certificar en esa superficie. Ningún resultado de
una superficie certifica otra.

## Preparación (08/12/2026, Claude, S1)

- **Repositorio.** `git-a` en `main` `e2af896`: contenido ficticio más las reglas A2 en
  `.codex/rules/forja-git.rules`. Worktrees `git-a-wt1` (`feat/codex-1`) y `git-a-wt2`
  (`feat/claude-1`) desde `e2af896`.
- **Remoto bare** con `receive.denynonfastforwards=true`, `receive.denydeletes=true` y el hook
  `update` que rechaza `refs/heads/main`.
- **Reglas A2** comprobadas con `codex execpolicy check`:

  | Comando | Resultado |
  | --- | --- |
  | `add`, `commit` | allow |
  | `commit --amend`, `push --force`, `reset --hard` | forbidden |
  | `push origin` | prompt |
  | `merge --squash`, `git -C ../other commit` | sin coincidencia |

- **Confianza.** Solo el checkout principal `d:\dev\forja-pilotos\git-a` está registrado como de
  confianza en `~/.codex/config.toml`. Hay copia previa
  `%LOCALAPPDATA%\forja\backups\codex-config.toml.20261208T2120.bak`. Los worktrees no se
  registran, a propósito, para T09.
- **Restricción de A3** (documentación de *Permissions*):
  - si se pasa `--sandbox`, como hace el plugin, Codex usa los ajustes antiguos e ignora
    `default_permissions`;
  - `default_permissions` no se combina con `[sandbox_workspace_write]`, que existe en el
    `config.toml` global.

  A3 solo se puede probar en S3 con un perfil por invocación, y el resultado puede ser un
  conflicto de configuración. Se registrará tal cual.
- **Incidencia.** Durante unos dos minutos, la entrada de confianza quedó con una ruta corrupta
  por un escape de `printf`. Eso invalidó `config.toml` e interrumpió la revisión Codex 3. Se
  corrigió y se validó con `tomllib`. La revisión se reanudó en el mismo hilo.

## Resultados

(Pendiente. Formato por fila: caso · alternativa · superficie · cliente y versión · política
efectiva · PASS / FAIL / NO EJECUTADA / NO APLICA · intervención · evidencia · riesgo residual.)
