# Design

## Context

Base: FORJA v0.3.0 (`bbbba66`, limpio). RP2 adoptó FORJA v0.3.0 (`docs/FORJA.md`), pero
`docs/ADOPTION.md` lo sigue listando como no autorizado. Las razones del cambio están en
proposal.md, apartado «Why»; las evidencias, en el expediente de las investigaciones 05 y 09.

Hechos que condicionan el diseño (comprobados el 08/12/2026):

- **Protección de `.git`.** El sandbox `workspace-write` de Codex protege `.git` y el gitdir
  resuelto de un worktree. Una regla `allow` de `~/.codex/rules` ejecuta el comando fuera del
  sandbox, también con `approval_policy = never`. Las reglas se aplican por segmentos, según el
  código de 0.166.0 citado por Codex. Sigue sin verificar cómo se trocea en segmentos un script
  de PowerShell.
- **Superficies de Codex:**
  - plugin de Claude 1.0.6: CLI 0.166.0 del PATH, `never`;
  - `codex exec`: 0.166.0, admite `--add-dir`, `-c` y `-p`;
  - VS Code: binario 0.174.0-alpha.17, `on-request`.
- **Contexto.** El problema demostrado es de persistencia y coherencia, no de tamaño. Codex carga
  como máximo 32 KiB de AGENTS.md combinado (documentado, sin comprobar en local); el de RP2 ocupa
  16,2 KB.
- **Cuota (20:13).**
  - Claude: 5 h al 5 %; 7 d al 66 %.
  - Codex: 5 h al 18 %; 7 d al 72 %.
  - Reserva de QA de Codex: 10 %. Umbral de RP2: 80 %. A Codex le quedan unos 8 puntos
    semanales antes de ese umbral.

## Goals / Non-Goals

**Goals:**

- Implementar cada regla de los doce puntos una sola vez, en su fuente operativa, con una matriz
  de cobertura.
- Sanear los permisos globales de forma reversible y verificable antes de los pilotos.
- Elegir la alternativa Git con menos complejidad que supere las pruebas.
- Dejar FORJA lista para una adopción limpia e instalar lo validado en RP2.

**Non-Goals:**

- Medir ahorros de cuota.
- Automatizar relevos.
- Construir herramientas nuevas, salvo que aparezca un defecto reproducido.
- Certificar superficies que no se puedan ejecutar en la sesión.

## Decisions

### D1 · Estado de misión en FORJA: un archivo de misión que se actualiza en su sitio

FORJA usa `handoffs/` con la regla «el más reciente manda». Esta misión usa un único archivo,
`handoffs/2026-12-08-fix-unico-v0.3.1.md`, que se reescribe en cada relevo. No se crea un archivo
por sesión. Contiene «Misión activa» con la tabla de bloques y reservas (registro único, punto 02)
y un «Historial» abreviado.

`handoffs/README.md` documentará esta regla. Así se cumple el punto 01 sin reestructurar los
handoffs anteriores.

*Alternativa descartada:* crear `docs/HANDOFF.md` en FORJA. Duplicaría la convención `handoffs/`.

### D2 · Reservas y liberación en la propia tabla de «Misión activa»

La plantilla añade a la tabla las columnas «Liberación / transferencia» y «Base SHA». El registro
único es esa tabla. No se crea ningún archivo de locks.

### D3 · Saneamiento de `~/.codex/rules/default.rules`

Pasos:

1. Copia en `%LOCALAPPDATA%\forja\backups\` (fuera de Git) con hash SHA-256, y un manifiesto que
   indique qué líneas se retiran y por qué.
2. Clasificación. **Revisada tras la revisión Codex 1, que rechazó la v1.** Una regla global
   `allow` se ejecuta fuera del sandbox con **cualquier** argumento posterior al prefijo. Por eso se
   retiran:

   - las que escriben en Git, sincronizan, publican, despliegan o tocan credenciales;
   - las que ejecutan código variable del proyecto o descargado: `npm install`, `build`, `check`,
     `test`; `npx`; scripts de servidores, Playwright, node o python;
   - las que crean o borran archivos;
   - las «de lectura» cuyos argumentos permiten escribir o ejecutar: `rg --pre`, `git diff` y
     `git log --output`, `git ls-remote --upload-pack`, `git remote -v <subcomando>` y
     `git branch --show-current`.

   La revisión Codex 2 rechazó la v3. `npm view` escribe caché y puede invocar Git; `git status`
   puede refrescar el índice y ejecutar `core.fsmonitor`; `powershell -Command` admite argumentos
   adicionales tras el script.

   La revisión Codex 3 rechazó la v4. `git rev-parse` puede escribir: descargas de un clon
   parcial y trazas trace2. `Select-Object -Property` admite expresiones de PowerShell.

   **v5:** solo quedan `Get-Content` (29 rutas fijas), `Test-Path` y `Write-Output` con argumentos
   fijos. Resultado: de 104 reglas a 31 (73 retiradas). El manifiesto v5 detalla cada línea y la
   historia v1 → v3 → v4 → v5.

3. Verificación con `codex execpolicy check`, que evalúa sin conexión. Las reglas retiradas dejan
   de coincidir y las conservadas siguen coincidiendo. La restauración se prueba en una copia del
   archivo, no en el archivo vivo. Así no se reabre el riesgo durante la prueba.
4. Propagación. Las sesiones de Codex nuevas cargan las reglas al arrancar. A las 20:13 no había
   sesiones de Codex activas. Los brokers del plugin pueden tener las reglas en memoria, así que
   se verifica con una sesión nueva en el piloto (T13).

*Descartado:* reescribir el archivo entero o retirar reglas de otros proyectos sin clasificarlas.

### D4 · Orden de alternativas Git en el piloto

Ubicación: `D:\dev\forja-pilotos\`, fuera de los repositorios reales y bajo `D:\dev`, por las ACL.
Cada repositorio de piloto tiene un checkout principal, dos worktrees hermanos y un remoto bare
local.

Alternativas, de menor a mayor complejidad:

| # | Alternativa | Qué se comprueba |
| --- | --- | --- |
| 1 | Línea base | Contingencia actual y escalada aprobada en VS Code (requiere que Dirección abra la sesión) |
| 2 | Reglas de proyecto en `<repo>/.codex/rules/*.rules` | Proyecto de confianza; carga desde el worktree (T09); escrituras locales en `allow`, publicación con el mecanismo D5, destructivas en `forbidden` |
| 3 | Perfil de permisos (`[permissions.<nombre>]`) | Se prueba junto con la 2, con los mismos casos (resultado del debate O05) |
| 4 | Clon independiente con perfil (T14) | Solo si la 3 falla |

**Debate O05 (punto 06).** Codex propuso de forma independiente probar un perfil de permisos
acotado *antes* que reglas `allow` de proyecto, porque el perfil mantiene la ejecución dentro del
sandbox. La orden pide evaluar primero las reglas de proyecto. Resolución del coordinador: el
piloto prueba **ambas** (alternativas 2 y 3) con los mismos casos y, si las dos cumplen, se
prefiere la que funcione dentro del sandbox. Solo se recurre a reglas que ejecutan fuera del
sandbox si el perfil no consigue las operaciones requeridas.

**Resultado provisional del piloto (08/12/2026, `docs/PILOTO-GIT.md`).** A2 funciona en S2 y S3,
pero ejecuta fuera del sandbox y depende de la forma del comando (el token `--` lo rompe). A3
(perfil por proyecto con `write` sobre `.git` y cada gitdir de worktree, `read` sobre hooks y
`config`) funciona en S3 **dentro del sandbox**. Combinado con reglas de proyecto solo `forbidden`
y `prompt`, bloquea `--amend` y push. Candidato: A3 más esas reglas. S2 no aplica perfiles: se
reserva para revisiones o para la contingencia. **La revisión de seguridad 5 rechazó implantar A3**:
escritura demasiado amplia sobre `.git`, `core.hooksPath`, y evidencia mezclada con las reglas A2.
Se mantiene la contingencia y la decisión se eleva a Dirección (opciones a/b/c en
`docs/PILOTO-GIT.md`).

La elección se basa en T01–T14 (punto 08). La alternativa elegida la implementa un agente y la
revisa el otro, como exige la seguridad (§5.2 de la orden).

*Descartados:* ampliar `writable_roots` al `.git` común (perdería la protección de hooks y
config), desactivar el sandbox y parchear el plugin.

### D10 · A3 refinado con mínimo privilegio: propuesta de Claude (08/12/2026, opción A de Dirección)

Escrita antes de leer la propuesta independiente de Codex (debate, punto 06).

**Principio.** Codex se lanza con `cwd` en la raíz de **su** worktree (K-024: nunca en una carpeta
padre). Así el `.git` del repositorio principal queda fuera de las raíces escribibles y es de solo
lectura por defecto. El perfil no da escritura sobre «`.git`», sino solo sobre las rutas que Git
necesita, separadas por papel.

**Papel «desarrollador»** (Codex en su worktree `wt-codex`, rama propia):

| Ruta | Permiso | Para qué |
| --- | --- | --- |
| `<repo>\.git\worktrees\wt-codex` | write | Índice, `HEAD` y `logs/HEAD` propios |
| `<repo>\.git\objects` | write | Objetos nuevos |
| `<repo>\.git\objects\info` | read | Alternates |
| `<repo>\.git\objects\pack` | read | Sin `gc` ni repack |
| `<repo>\.git\refs\heads\codex` | write | Ramas de Codex en el espacio `codex/` |
| `<repo>\.git\logs\refs\heads\codex` | write | Reflog de esas ramas |
| Resto de `.git` | read | Por defecto: hooks, `config`, `info`, `packed-refs`, refs y reflogs ajenos, gitdirs hermanos |

**Requisitos de preflight:**

- `extensions.worktreeConfig` ausente o `false`, para que `config.worktree` no se lea;
- `core.hooksPath` ausente, o fuera de cualquier ruta versionada o escribible por un agente;
- los directorios `refs/heads/codex` y `logs/refs/heads/codex` creados por el coordinador.

**Consecuencia.** Las ramas de Codex se llaman `codex/<tipo>/<nombre>`: una desviación de nombre
respecto a `feat/` que hay que debatir.

**Papel «integrador»** (Codex coordinador, integra en `main` del checkout principal): hace falta
escribir `index`, `HEAD`, `ORIG_HEAD`, `MERGE_*`, `logs/HEAD`, `refs/heads/main` y su reflog. Los
archivos de bloqueo exigen escribir en el **directorio** `.git` y en `refs/heads`, lo que abre
`packed-refs` y todas las ramas del primer nivel. No veo una forma de mínimo privilegio con perfiles
de rutas. Propongo que la integración la haga Codex en un **clon independiente** (A4), donde el
alcance es su propio repositorio. La rama canónica se actualiza con un `git fetch` más
`merge --ff-only` verificable desde el clon. Pendiente: quién ejecuta ese paso sin reintroducir la
dependencia.

**Casos nuevos sin A2:**

- los bloqueantes T01, T05, T06, T07, T08 y T09 por papel;
- negativos sobre: refs ajenas, `packed-refs`, `objects/info/alternates`, `info/attributes`,
  gitdir hermano, `config.worktree`, `core.hooksPath` y la raíz padre (K-024).

### D5 · Publicación autorizada, ceñida a la autorización y con el límite en el servidor

*Revisado tras la revisión Codex 1: un `allow` persistente de push sobrevivía a la misión y
`origin` es un alias local.*

- **Por defecto no hay ninguna regla que permita push sin aprobación.** Codex publica en una
  superficie con aprobación puntual (VS Code, `on-request`). Si Codex no está disponible, Claude
  publica (punto 04). En ambos casos, solo con autorización registrada en «Misión activa»:
  repositorio, URL efectiva, referencia de destino y SHA revisado.
- **Excepción, todavía no aceptada:** publicar sin la presencia de Dirección. Hasta que el
  piloto demuestre que un mecanismo queda ceñido al destino efectivo, la referencia y el SHA
  autorizados, y que caduca, se mantienen la aprobación puntual o el relevo. Advertencias de la
  revisión Codex 2: Git puede añadir etiquetas por configuración y reescribir la URL
  (`insteadOf`), y rechazar borrados y non-fast-forward no limita cada actualización al SHA
  autorizado. El candidato que se prueba es una regla **de proyecto y de misión** con la URL explícita y la refspec exacta (no el alias
  `origin`). Se retira al cerrar la misión, y T13 lo verifica. Las opciones posteriores al prefijo
  (por ejemplo `--force`) no se pueden acotar, así que el límite técnico está en el remoto: rechazo
  de non-fast-forward y de borrados, y ramas protegidas. En el piloto, el remoto bare local lo
  emula con `receive.denyNonFastForwards`, `receive.denyDeletes` y un hook `update`. En GitHub,
  con reglas de rama, que requieren una orden posterior.
- **T12** cubre el caso positivo (referencia autorizada con su SHA) y los negativos: otra
  referencia del mismo remoto, otro destino o URL, force push, borrado, rama protegida, y
  autorización vencida (regla retirada).
- Si el resultado no es aceptable, se documenta la limitación y se eleva a Dirección. No se diseña
  un atajo.

### D6 · Conocimiento: los niveles L0–L3 sobre lo que ya existe

| Nivel | Dónde vive |
| --- | --- |
| L0 | AGENTS.md (CLAUDE.md lo importa) |
| L1 | «Misión activa» |
| L2 | OpenSpec, `design.md`, DECISIONS, GIT-WORKFLOW y COLLABORATION |
| L3 | Historial, `docs/knowledge`, informes y evidencias |

Las reglas se redactan en COLLABORATION y en las plantillas. Las fuentes canónicas, en una tabla
de COLLABORATION. E06 comprueba en un proyecto sintético el límite real de carga de Codex antes de
darlo por supuesto.

### D7 · Trazabilidad: párrafo final del commit

Tras Context/Changes/Validation/Notes va un párrafo final con líneas `Clave: valor`, compatible con
los trailers de Git:

```
Implementation: …
Implementation model: …
Reasoning effort: …
Review: …
Commit materialized by: …
Integration: …
```

Se rellenan solo los datos que se pueden verificar; el resto se marca `unknown` o `pending`. El
`Co-Authored-By` de Claude se mantiene. Esto sustituye la línea antigua «Implemented by Codex,
reviewed and committed by Claude» como formato canónico; los commits antiguos no se reescriben.

### D8 · Delegación en Codex

Se usa el plugin (`task --write`) o `codex exec`, siempre con modelo y esfuerzo explícitos
(valores iniciales: `gpt-6.2-sol`; `medium` para revisiones, `high` para implementación). En
esta misión no se usa `ultra`, siguiendo la recomendación K-002. Se registra el nivel efectivo cuando es verificable. Cada brief
indica bloque, SHA, alcance, reservas y evidencia esperada.

Las pruebas que solo puede ejecutar Codex en VS Code (T10, superficie VS Code) requieren que
Dirección abra la sesión con un brief acotado. No se simulan.

### D9 · Implantación en RP2

Se hace en una rama `chore/forja-v0.3.1` desde el `main` local de RP2, en un momento sin trabajo
del Sprint 3 en curso. Se limita a instrucciones y estado: AGENTS.md y CLAUDE.md (bloques FORJA y
contradicciones), `docs/FORJA.md` y `docs/HANDOFF.md` (separar el histórico). Las reglas de
proyecto solo se instalan si el piloto pasa. Se integra en local con `--no-ff`. No se hace push.

## Matriz de cobertura

| Punto | Requisitos | Fuente operativa | Prueba o evidencia |
| --- | --- | --- | --- |
| 01 Handoff | `mission-continuity`: estado único, histórico, evidencia con base, cuota, contraste con Git | COLLABORATION §2, plantilla HANDOFF, handoff de la misión | O06, O07, E02 |
| 02 Reservas | `mission-continuity`: registro, liberación, revisión no es reserva | COLLABORATION §3, plantillas HANDOFF y BRIEF | O02, O03, O04 |
| 03 Adopción | `forja-adoption`: registro central, idempotencia, permisos | ADOPTION, plantillas, `docs/FORJA.md` de RP2 | O14, O15 |
| 04 Autoridad | `mission-authority`: coordinador, publicación, preferencia de Codex, verificación | COLLABORATION §1 y §5, GIT-WORKFLOW §3 y §6 | O10, O11, T12 |
| 05 Simetría y permisos | `mission-authority`: saneamiento. `git-workflow`: superficies, diagnóstico, alternativa mínima, contingencia | GIT-WORKFLOW, COLLABORATION §3, knowledge | T01–T14, inventario D3 |
| 06 Debate | `agent-collaboration`: debate y resolución | COLLABORATION §6 | O05 (decisión de permisos) |
| 07 Autonomía | `agent-collaboration`: autonomía | COLLABORATION §2.1 | O02, O03 |
| 08 Experimentación | `agent-collaboration`: validación experimental | COLLABORATION, piloto D4 | Informe del piloto |
| 09 Contexto | `knowledge-management`: niveles, L0, fuentes, persistencia, sesiones, intercambio | COLLABORATION §9, plantillas AGENTS y BRIEF | E02, E06, E07 |
| 10 Experiencias | `knowledge-management`: registro con niveles | `docs/knowledge/README.md` | Entradas de 05 y 09 |
| 11 Trazabilidad | `git-workflow`: trazabilidad, convenciones | GIT-WORKFLOW §1 y §4 | O13, commits de la misión |
| 12 Reanudación | `mission-continuity`: tres situaciones, órdenes cortas | COLLABORATION §2.1, ADOPTION | O06–O09, T11 |

## Risks / Trade-offs

| Riesgo | Mitigación |
| --- | --- |
| El saneamiento deja a un agente sin una vía que usaba | La contingencia del integrador sigue disponible; momento sin sesiones activas; copia verificada |
| Las reglas de proyecto ejecutan fuera del sandbox, sin una frontera fuerte | Documentar lo no controlado; límite de publicación en el servidor (D5); revisión independiente; no implantar en RP2 sin superar T05, T06, T09 y T12 |
| Las reglas de proyecto no se cargan desde un worktree no registrado (T09) | Registrar el worktree como de confianza en el piloto; si no basta, pasar a la alternativa 3. No se vuelve a reglas globales |
| Poca cuota semanal de Codex (unos 8 puntos hasta el 80 %) | Briefs acotados, Sol con esfuerzo `medium` o `high`, combinar casos y reservar el 10 % |
| Superficies que no se pueden probar en la sesión (VS Code) | Marcarlas NO EJECUTADA y pedir a Dirección la acción mínima |
| Normativa duplicada al editar varios documentos | Matriz de cobertura y revisión transversal de la lista del §4 de la orden |
| Sprint 3 de RP2 empieza durante la misión | Implantar en un límite seguro; si no lo hay, dejar la rama preparada y registrarlo |

## Migration Plan

1. FORJA: rama `feat/fix-unico-v0.3.1`, commits por bloque e integración en `main` local con
   `--no-ff` al cerrar. Etiqueta local `v0.3.1-rc` solo si el procedimiento de release lo permite.
   Sin push.
2. Configuración global: copia y manifiesto en `%LOCALAPPDATA%\forja\backups\`.
   - Restaurar: copiar la copia sobre `~/.codex/rules/default.rules` y verificar con
     `execpolicy check`.
3. RP2: rama `chore/forja-v0.3.1` e integración local tras validar.
   - Revertir: `git revert -m 1` del merge, que no reescribe la historia.

## Open Questions

- Si Dirección quiere que, en los proyectos sin publicación autorizada, la regla de push de
  proyecto exista igualmente con `prompt`. No cambia el diseño: es un parámetro de la plantilla.
