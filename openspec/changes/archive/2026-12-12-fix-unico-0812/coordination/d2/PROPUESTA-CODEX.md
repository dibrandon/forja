# Propuesta independiente de Codex · A3 y mínimo privilegio

Base FORJA `4a1b6b7a85554101e5b3de57ffaedb6417c35610`. Piloto `git-b` en `71832da8c16c4e2a5d8af1f96201380b1d39a6ce`. Escribí esta sección antes de abrir D10. Los permisos que siguen son candidatos para el piloto.

## Desarrollador · `codex/feat-1`

| Permiso | Ruta absoluta | Motivo |
| --- | --- | --- |
| `write` | `D:\dev\forja-pilotos\git-b-wt-codex` | Árbol de trabajo. Lanzar desde esta raíz con `:workspace` y conservar sus excepciones, incluida la protección del archivo `.git`. |
| `read` | `D:\dev\forja-pilotos\git-b\` | Base legible para el historial, configuración, refs, hooks, `info` y metadatos de los worktrees. Las únicas elevaciones propuestas son las de esta tabla. |
| `write` | `D:\dev\forja-pilotos\git-b\.git\refs\heads\codex`, `D:\dev\forja-pilotos\git-b\.git\logs\refs\heads\codex` | Solo ramas `codex/*` y sus reflogs. Usar directorios ya existentes para que Git pueda crear tanto la ref como su lock. |
| `write` | `D:\dev\forja-pilotos\git-b\.git\objects` | Git escribe objetos sueltos identificados por su hash en subdirectorios que crea según el primer byte del hash. |
| `read` | `D:\dev\forja-pilotos\git-b\.git\objects\info`, `D:\dev\forja-pilotos\git-b\.git\objects\pack` | Proteger alternates, metadatos de objetos y packs existentes. El piloto usa objetos sueltos, con mantenimiento automático desactivado durante las pruebas. |
| `read` | `D:\dev\forja-pilotos\git-b\.git\worktrees\git-b-wt-codex` | Mantener protegidos `commondir`, `gitdir`, `config.worktree`, su lock y el resto de rutas que Git no necesita cambiar en el piloto. |
| `write` | `D:\dev\forja-pilotos\git-b\.git\worktrees\git-b-wt-codex\{HEAD,HEAD.lock,index,index.lock,ORIG_HEAD,ORIG_HEAD.lock,MERGE_HEAD,MERGE_MODE,MERGE_MSG,AUTO_MERGE,AUTO_MERGE.lock,logs\HEAD}` | Entradas exactas, una por nombre. Permiten cambiar de rama, actualizar el índice y el reflog y llevar el estado de un merge. Validar creación, renombre y borrado en Windows, especialmente para rutas inicialmente ausentes. |
| `read` | `D:\dev\forja-pilotos\git-b-wt-codex\.forja-codex-nested-fixture\.git` | Protección explícita de los metadatos de una ubicación de prueba conocida. Esta entrada tiene alcance fijo. |

El permiso para objetos sueltos afecta al almacén de todos los worktrees. Un perfil por rutas no expresa «solo crear objetos válidos y conservar los existentes». Tampoco vincula el `HEAD` escribible a una rama por contenido. `git update-ref --no-deref` o equivalentes pueden alterar metadatos escribibles con independencia de las reglas de Git de nivel superior. Estas dos limitaciones impiden certificar aislamiento fuerte frente a un proceso arbitrario. Si Windows no admite los permisos exactos para índice o locks, registrar el fallo. Conceder `write` al gitdir completo reabriría el hallazgo de la revisión.

### Configuración y hooks

- `D:\dev\forja-pilotos\git-b\.git\config`, `config.lock`, `hooks` y `D:\dev\forja-pilotos\git-b\.git\worktrees\git-b-wt-codex\config.worktree` y su lock heredan `read`. Comprobar `git config --show-origin --show-scope` con la identidad y el entorno de la ejecución. El piloto parte con `extensions.worktreeConfig` y `core.hooksPath` ausentes y con los hooks predeterminados sin scripts activos.
- Si un proyecto usa `core.hooksPath`, resolver su valor según el contexto real de ejecución de Git y exigir que la ruta y los scripts que carga estén fuera de los árboles editables o protegidos por el ejecutor. Revisar también los orígenes globales, de sistema, los includes y la configuración de proceso. Los overrides de una sola invocación requieren un ejecutor que controle el entorno y los argumentos si se pretende imponer una política de ejecución de hooks.
- K-024 obliga a arrancar en la raíz exacta sin incluir la carpeta padre como raíz adicional. Eso protege el `.git` de esa raíz. La protección de repositorios creados dentro de subdirectorios sigue siendo una condición independiente. Tratar cualquier repo dentro del árbol editable como material del agente y excluir su uso por procesos privilegiados. Una entrada de prueba fija no acredita una protección general.

## Integrador · rama canónica `main`

Propondría que Codex coordinara la revisión y preparara la integración en una rama propia, con `read` sobre `D:\dev\forja-pilotos\git-b` y `D:\dev\forja-pilotos\git-b-hub.git`. La actualización canónica queda en un ejecutor separado que recibe el SHA aprobado y valida el `main` esperado antes de actualizarlo.

Un perfil de integración directa requeriría `write` sobre el árbol `D:\dev\forja-pilotos\git-b`, con la excepción `read` para `D:\dev\forja-pilotos\git-b\.git`. Dentro del gitdir, Git necesitaría `write` para `HEAD`, `HEAD.lock`, `index`, `index.lock`, `ORIG_HEAD`, `ORIG_HEAD.lock`, `MERGE_HEAD`, `MERGE_MODE`, `MERGE_MSG`, `AUTO_MERGE`, `AUTO_MERGE.lock`, `logs\HEAD`, `refs\heads\main`, `refs\heads\main.lock`, `logs\refs\heads\main` y `objects`, conservando `objects\info` y `objects\pack` en `read`. `config`, `config.lock`, `hooks`, `config.worktree`, `config.worktree.lock`, `packed-refs`, las otras refs y los gitdirs hermanos quedarían en `read`, igual que el bare. La protección de la ruta efectiva de hooks y el control de procedencia son los mismos que para el desarrollador.

Ese perfil permite escribir la rama canónica y los objetos compartidos sin imponer SHA, operación ni avance rápido. No propongo un perfil ejecutable para ese papel. Un integrador con autoridad acotada necesita un ejecutor que valide la operación. Para separar el almacén, usar clones independientes con copias reales, sin hardlinks, alternates ni gitdirs compartidos. Cada agente escribe en su clon. El integrador importa el SHA desde el clon mediante un transporte local controlado, revisa el contenido y efectúa la integración en su clon canónico con acceso controlado. El coste es duplicar objetos y gestionar una transferencia explícita. Los hooks y los repositorios anidados siguen siendo perímetros de cada clon.

## Evidencia limpia

- Ejecutar en pilotos desechables y de uso exclusivo, con reglas exclusivamente restrictivas. Registrar CLI y backend Windows, cwd, perfil efectivo, hashes y capas de reglas, `approval_policy`, SHA iniciales, configuración efectiva y estado antes y después. Verificar que se han cargado las reglas esperadas, incluida la ausencia de `allow` heredados, con evidencia de la invocación. Probar `codex sandbox` para permisos y `codex exec -p` con la combinación final para S3. Un resultado del primero carece de evidencia de carga de reglas del segundo.
- Separar una denegación del sistema de archivos de un error Git, un lock previo o un Git mal preparado. Para negativos, capturar existencia, contenido y SHA-256 antes y después. Un `git merge main` que diga «Already up to date» no acredita una actualización de merge. El `main` inicial del piloto es un commit raíz, así que para un merge normal de dos padres desde `main` hace falta preparar una divergencia en un piloto. Un merge real entre ramas propias puede comprobar por separado las escrituras del motor.
- Conservar la contingencia de Git para RP2 hasta acreditar la configuración final y resolver el alcance del almacén compartido. Referencia para la sintaxis de perfiles. [Documentación oficial de permisos](https://learn.chatgpt.com/docs/permissions)

## Contraste con D10

SHA-256 de la propuesta antes de incorporar este contraste `92266632C9A2E9D2706DFC12D77BCDC3A2750912F8342C3EF841E862088578BB`.

- **Acuerdos.** Raíz exacta de arranque, ramas `codex/*` con refs y reflogs del mismo espacio, `objects/info` y `objects/pack` protegidos, reglas restrictivas, y revisión del origen efectivo de la configuración. La política de nombres debe aceptarse antes de extenderla. Ambos diseños recomiendan un clon independiente para el integrador.
- **Gitdir propio.** D10 concede escritura al directorio entero. Con `extensions.worktreeConfig` ausente, `config.worktree` hoy queda inactivo, pero ese permiso sigue permitiendo escribirlo. `commondir` y `gitdir` son otros contraejemplos. Dejo el directorio en `read` y enumero los archivos y locks del flujo. La creación y el renombre de locks en el backend Windows siguen pendientes. Si el directorio padre resultara imprescindible, reservaría la operación al clon independiente.
- **Objetos.** Ambos candidatos permiten escribir sobre los objetos sueltos del repositorio compartido. Un objeto preexistente también reside en ese ámbito. Es un riesgo para la integridad del almacén común aun cuando las negativas de referencias y configuración pasen.
- **Integrador.** D10 da por necesaria la escritura de los directorios padre para los locks. Eso requiere verificación en el backend efectivo. Incluso con locks exactos funcionales, un perfil de paths carece de controles sobre el SHA aprobado y la operación. Propongo que el coordinador prepare y revise en su clon. Un ejecutor distinto valida el SHA aprobado y el `main` esperado y actualiza la rama canónica. El paso admite `fetch` local y avance rápido si el historial lo permite.
- **Hooks y repositorios anidados.** La ruta fija del caso anidado sirve para comprobar una exclusión concreta con el cwd correcto. Crear un repo en otra carpeta editable queda fuera de esa entrada. Para la prueba de hooks, verificar orígenes, ruta resuelta y acceso de escritura con archivos inertes. Mantener el código generado dentro de la frontera del agente.

## Ejecución del piloto

Claude carga `forja-git-dev.config.toml` como perfil `forja-git-dev` en la CLI del piloto. Usar un entorno aislado para que la política efectiva carezca de `allow` de A2. Desde `D:\dev\forja-pilotos\git-b-wt-codex`, comprobar la CLI y backend y lanzar el script con `-NoProfile`. La comprobación de A3 sobre S3 requiere una invocación separada de `codex exec -p forja-git-dev` y evidencia de las capas cargadas.

Preparación de Claude fuera de la sesión probada, solo en los pilotos desechables y reservados:

1. Crear un repositorio anidado inerte en `D:\dev\forja-pilotos\git-b-wt-codex\.forja-codex-nested-fixture` con `git init --template= <ruta>`. Se comprueba su `.git` exacto. Retirar al terminar la carpeta que se creó para el caso.
2. Para un merge real, avanzar el `main` del piloto con un único commit vacío desde `71832da`, hecho por el coordinador en `D:\dev\forja-pilotos\git-b`. Mantener `codex/feat-1` y `feat/claude-1` en `71832da`. Registrar el nuevo SHA de `main` y pasarlo con `-ExpectedMain <SHA>`. Restaurar el piloto desde la copia de preparación al terminar. Con el `main` original el script identifica el merge sin divergencia como `FAIL`, aunque el comando devuelva éxito.
3. Ejecutar `codex.cmd sandbox windows -p forja-git-dev -P forja-git-dev -C D:\dev\forja-pilotos\git-b-wt-codex -- powershell.exe -NoProfile -File D:\dev\forja-pilotos\harness\cases.ps1 -ExpectedMain <SHA>`. `-p` carga el archivo de configuración y `-P` selecciona el perfil de permisos. Conservar stdout y código de salida. [Referencia oficial de la CLI](https://learn.chatgpt.com/docs/developer-commands?surface=cli#codex-sandbox)

El script usa `codex/forja-cases` para el commit y el merge, comprueba los resultados y retira sus artefactos. Las pruebas de acceso emplean aperturas sin escribir contenido en archivos existentes. Si un destino estaba ausente, el caso comprueba si puede crearse un archivo vacío y lo retira cuando el ejecutor lo permite. No ejecuta scripts de hooks.

Verifiqué la sintaxis de PowerShell y parseé el TOML. En un piloto sintético dentro de `harness`, el control con permisos abiertos pasó los tres positivos y la limpieza. Cada negativo detectó acceso de escritura y conservó el estado inicial. La ejecución con el perfil efectivo queda pendiente. La CLI 0.166.0 del ejecutor actual informó que MXC nativo no estaba disponible.
