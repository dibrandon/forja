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

### Participación de los agentes

- Claude Code añade su trailer de coautoría (`Co-Authored-By: Claude …`) cuando su participación
  es real.
- Codex no tiene todavía una identidad de coautoría verificada. Mientras tanto se usa la
  convención comprobada en RP2, en el cuerpo del mensaje: `Implemented by Codex, reviewed and
  committed by Claude.` (o la variante que corresponda).
- La identificación de un agente nunca sustituye la identidad principal.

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

## 7. Pendiente de investigación (no implementar todavía)

Estándar de trazabilidad de agentes y modelos por commit: qué agente desarrolló, ejecutó el commit
y revisó; modelo y razonamiento efectivos; sesión; trabajo conjunto; relación con el Quota
Monitor. Opciones a evaluar: trailers Git, coautoría, metadatos estructurados. Sin hooks ni
automatizaciones hasta decidirlo, y sin inventar modelos o niveles de razonamiento sin evidencia.
Seguimiento: [knowledge/README.md](knowledge/README.md) (K-009).
