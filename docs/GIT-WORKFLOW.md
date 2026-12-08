# Flujo Git de FORJA

Documento canónico. AGENTS.md, CLAUDE.md y las plantillas de proyecto lo referencian y no lo
repiten. Origen: enmienda obligatoria del responsable (06/12/2026). El historial Git es
documentación técnica y se trata con el mismo rigor que el código.

## 1. Identidad

- El responsable (Alejandro) figura como **autor y committer** de todo commit hecho bajo su
  responsabilidad, también cuando lo ejecuta un agente.
- La identidad se configura **en el repositorio** (`git config user.name` / `user.email`), no en
  la configuración global, y debe ser el correo real asociado a su cuenta de GitHub. Nunca
  correos `noreply`, identidades ficticias, cuentas genéricas ni identidades de Claude o Codex en
  su lugar.
- Antes del primer commit en un repositorio: `git config user.name`, `git config user.email`,
  `git var GIT_AUTHOR_IDENT`, `git var GIT_COMMITTER_IDENT` y la cuenta de `gh auth status`. Si el
  correo no puede determinarse con fiabilidad, se pregunta; no se inventa.
- La firma GPG o SSH es independiente de la identidad: se preserva si existe y no se configura una
  nueva sin autorización.

Identidad vigente en FORJA: `dibrandon <diazbrandonalejandro@gmail.com>` (correo público del
perfil GitHub `dibrandon`, comprobado el 06/12/2026; es también la identidad de RP2 y DW Forge).

### Participación de los agentes (trazabilidad, desde v0.3.1)

Tras Context/Changes/Validation/Notes, el cuerpo del commit termina con un párrafo de líneas
`Clave: valor`, compatible con los trailers de Git. Se incluyen las líneas que procedan:

```text
Implementation: <agente real>
Implementation model: <modelo verificado | unknown>
Reasoning effort: <nivel verificado | unknown>
Review: <agente revisor | pending | not performed>
Review model: <modelo verificado | unknown>          (si hubo revisión)
Review effort: <nivel verificado | unknown>          (si hubo revisión)
Commit materialized by: <agente que ejecutó el commit>
Integration: <agente>                                (solo en commits de integración)
Authorization / scope: <referencia de misión>        (cuando sea pertinente)
```

- Solo se registra lo que se puede verificar. El modelo no se deduce de la configuración por
  defecto si la ejecución efectiva pudo ser otra, y el trabajo de subagentes no se atribuye a un
  modelo concreto. Lo demás se marca `unknown` o `pending`.
- Si la revisión llega después, se registra en el commit de integración o en su evidencia. El
  commit anterior no se reescribe.
- Si Codex implementa y Claude materializa el commit (contingencia de §8), se dice así:
  `Implementation: Codex` y `Commit materialized by: Claude Code`. Esto sustituye a la línea
  antigua `Implemented by Codex, reviewed and committed by Claude.`, que se conserva en los
  commits anteriores.
- Claude Code mantiene su trailer `Co-Authored-By: Claude …` cuando su participación es real. A
  Codex no se le inventa una identidad de coautoría.
- No se guardan razonamientos, transcripciones ni estadísticas. La identificación de un agente
  nunca sustituye la identidad principal.

## 2. Ramas

`main` está limpia y estable: solo recibe integraciones aprobadas. El trabajo se hace en ramas
con prefijo: `feat/`, `fix/`, `refactor/`, `docs/`, `test/`, `chore/`, `experiment/`, `release/`.

- Cada rama responde a trabajo real; no se crean ramas para decorar el árbol.
- Las ramas se conservan, también las experimentales descartadas: forman parte de la historia.
- Si dos agentes trabajan a la vez, cada uno en su rama y en su worktree (docs/COLLABORATION.md).

## 3. Integración

- Solo con autorización. Siempre `git merge --no-ff`, con un mensaje que explica el propósito de
  la integración y las validaciones. FORJA fija `merge.ff=false` en el repositorio.
- Prohibido salvo autorización expresa: squash merge, fast-forward de ramas de desarrollo, rebase,
  `push --force`, reescritura del historial, `--amend` sobre commits publicados, `--no-verify`,
  borrado de ramas locales o remotas y de commits.
- No se impone historial lineal. En GitHub: merge commits permitidos; squash merge, rebase merge y
  borrado automático de ramas desactivados.
- Revisar con frecuencia: `git log --graph --oneline --decorate --all`.

## 4. Commits

Conventional Commits con scope y asunto técnico en inglés; cuerpo con cuatro apartados:

```
type(scope): concise technical description

Context:
- Problem or requirement motivating the change.

Changes:
- What was implemented and which components are responsible.

Validation:
- Tests and checks actually executed, with their actual results.

Notes:
- Decisions, limitations, remaining work, references.
```

- **Validation solo contiene comprobaciones realmente ejecutadas** y su resultado. Si algo no se
  pudo comprobar, se dice en Notes.
- Unidades coherentes: no mezclar funcionalidades independientes ni trocear artificialmente.
- Prohibidos los mensajes genéricos (`update`, `changes`, `fix stuff`, `wip`, `final changes`).
- Los merges también llevan un mensaje explicativo.

## 5. Antes de cada commit

1. `git status` y rama activa.
2. Revisar el diff y detectar cambios de otros agentes.
3. Añadir **solo** las rutas del trabajo (nada de `git add .` indiscriminado) y revisar
   `git diff --cached --stat`.
4. Ejecutar las validaciones pertinentes.
5. Verificar autor y committer (`git var GIT_AUTHOR_IDENT`).
6. Mensaje con el formato anterior.
7. Comprobar el resultado (`git log -1`, `git status`).

Nunca entran en Git: secretos, credenciales, `.env`, registros privados, datos de uso de las
cuentas, configuraciones personales ni archivos temporales. No se usan plugins que hagan commits
automáticos.

## 6. Remoto

- FORJA: `github.com/dibrandon/forja`, **privado**. Nunca cambiar la visibilidad sin autorización
  expresa.
- El push inicial y la publicación de las ramas de FORJA se autorizaron el 06/12/2026. Los
  siguientes push, merges y despliegues requieren la autorización correspondiente.
- Quién publica y con qué autorización: [COLLABORATION.md](COLLABORATION.md) §5 (autorización de
  la misión, preferencia de Codex, relevo de Claude, verificación del remoto).

## 7. Trazabilidad de agentes (resuelto en v0.3.1)

La investigación K-009 queda resuelta con el párrafo de trazabilidad de §1 (D-018). No se añaden
hooks, recolectores ni bases estadísticas.

## 8. Capacidades Git de los agentes y contingencia

**Restricción observada** (rectificada el 08/12/2026: K-001, K-014 y K-017 a K-019).

- En el sandbox `workspace-write`, Codex protege como solo lectura `.git` y el directorio
  administrativo que apunta el archivo `.git` de un worktree. Cada worktree tiene su propio índice
  y `HEAD`; los objetos, las referencias y la configuración común viven en el repositorio
  principal.
- Dentro del sandbox no hay stage, commit, rama ni merge. Fuera del sandbox solo se escribe con
  una escalada aprobada (`on-request`) o con una regla de ejecución `allow`.
- Las reglas `allow` globales se sanearon el 08/12/2026: 73 de 104 retiradas; quedan 31 cmdlets de lectura con argumentos fijos (D-016, v5 aprobada por la revisión independiente de Codex).

**Capacidad por superficie.** Se registra la prueba de cada superficie: cliente, versión y
política efectiva. No se certifica una superficie por el resultado de otra.

| Superficie | Estado (08/12/2026) |
| --- | --- |
| Claude Code (shell nativa) | Git con los permisos de la cuenta, según su modo de permisos [V] |
| Codex · VS Code (`on-request`) | Commits y push con escalada aprobada por una persona [V RP2 03/12]; sin certificar en el piloto |
| Codex · plugin de Claude (`never`) | Sin escritura Git: el plugin envía `--sandbox` y no aplica perfiles. Se usa para revisiones; para escribir, contingencia [V piloto 08/12] |
| Codex · `codex exec` (`never`) | Sandbox `workspace-write` predeterminado: sin escritura Git; contingencia. **Cierre 08/12:** A3 sobre worktrees no es certificable, porque el almacén de objetos compartido es borrable. A4 (clon independiente con perfil) pasa el papel desarrollador en S3 y prepara integraciones; el avance canónico necesita un integrador con escritura. Pendiente de revisión independiente; no instalado (`docs/PILOTO-GIT.md`, cierre). Candidato A3 (perfil por proyecto, `templates/project/codex/`): escritura dentro del sandbox demostrada para add, commit y switch con `codex sandbox`, pero **rechazado por la revisión de seguridad 5** (alcance de escritura sobre `.git` demasiado amplio, `core.hooksPath`) y pendiente de decisión de Dirección. No se instala en proyectos reales |

**Contingencia** hasta que una superficie quede validada:

1. Codex entrega los cambios sin commit e informa del fallo.
2. El integrador revisa y materializa el commit, con atribución fiel (§1).
3. Nadie busca rutas alternativas para ejecutar una operación que un control obligatorio deniega.

La contingencia no equivale a simetría resuelta. Ninguna configuración que permita escrituras Git
a un agente se implanta en un proyecto real sin superar el piloto y una revisión independiente.
