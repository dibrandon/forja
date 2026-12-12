## Context

Diseño de la misión `ingenieria-unificada` (orden de Dirección del 12/12/2026, bloques B–G y
medición). Insumos: inventario determinista [A0](evidence/A0-INVENTARIO.md) y matriz de
capacidades [A1](audit/MATRIZ.md). Hechos de partida comprobados en A0:

- OpenSpec 2.2.0, MIT, Node ≥ 22.20, 13 dependencias npm, sin scripts de instalación.
- Las 21 skills de OpenSpec del repositorio son idénticas byte a byte a las que genera hoy
  `openspec init --tools claude,codex`: no hay personalización que preservar en FORJA.
- `openspec init --tools none` crea solo `openspec/config.yaml` y dos `.gitkeep`, sin skills.
- OpenSpec envía telemetría por defecto y busca actualizaciones; se desactivan con
  `OPENSPEC_TELEMETRY=0`, `DO_NOT_TRACK=1` y `OPENSPEC_NO_UPDATE_CHECK=1`.
- `tasks.md` cuenta como hecha una casilla que contiene solo `x` (cualquier caja y espacios).
- Las misiones v0.5 resumían a mano en `tasks.md` el plan que vivía en SQLite (cambio archivado
  `2026-12-12-estabilizacion-v050`): dos registros del mismo estado.

## Goals / Non-Goals

**Goals:** un sistema, una interfaz (`forja`), una adopción, una skill, una autoridad por tipo de
información, migración segura de proyectos existentes, OpenSpec gestionado por FORJA.

**Non-Goals:** reescribir el motor de especificaciones de OpenSpec; un segundo motor de misiones;
mover datos de proyectos al repositorio central; capacidades de v0.7.0 (Ollama, modelos locales,
recursos locales); telemetría avanzada.

## Decisions

### D1 · Modelo unificado del ciclo (Bloque B)

| Etapa | Artefacto (autoridad) | Interfaz FORJA | Cuándo es obligatoria |
| --- | --- | --- | --- |
| Necesidad | Origen citado en `proposal.md` o en el encargo | — | Siempre (al menos el encargo) |
| Definición | `proposal.md` | `forja change new`, skill `forja` | Nivel 1 y 2 |
| Especificación | Deltas `specs/<capacidad>/spec.md` | `forja change instructions specs` | Si cambia comportamiento especificado |
| Diseño | `design.md` | `forja change instructions design` | Nivel 2, o riesgo/arquitectura |
| Planificación | `tasks.md` (qué) + cola SQLite (cómo y quién) | `forja change plan`, `forja mission init/add` | Plan: nivel 1 y 2; cola: nivel 2 |
| Ejecución | Git (implementación) | `forja mission run/drive` o trabajo directo | Siempre |
| Pruebas y revisión | Evidencias verificables (archivos con SHA-256 en SQLite o en el commit) | `Validation` del commit, tareas `shell` | Siempre |
| Integración | Git `main` (`--no-ff`) | flujo Git | Siempre |
| Publicación autorizada | «Misión activa» (autorización) + remoto | flujo Git | Solo con autorización |
| Sincronización y archivo | `openspec/specs/` + `changes/archive/` | `forja change sync`, `forja change archive` | Nivel 1 y 2 |
| Conocimiento | `docs/knowledge/`, DECISIONS, BACKLOG | — | Cuando se adquiere |

**Proporcionalidad** (FORJA la determina con estas reglas, que la skill aplica):

- **Nivel 0 · directo** — corrección acotada sin cambio de comportamiento especificado: rama,
  prueba y commit. Sin cambio OpenSpec ni cola.
- **Nivel 1 · cambio** — cambia comportamiento o requiere coordinar varios pasos: cambio con
  `proposal.md`, deltas si procede y `tasks.md`. Sin cola: **`tasks.md` es la autoridad** de su
  avance y el agente marca las casillas.
- **Nivel 2 · misión** — varios bloques o agentes, ejecución desatendida, riesgo alto o
  arquitectura: además `design.md` y una cola. **SQLite es la autoridad** del avance de las
  casillas enlazadas; nadie las marca a mano.

La especificación funcional (specs), la implementación (Git) y la aceptación por QA (evidencia de
QA o decisión del responsable) siguen separadas: ningún agente marca como aceptado lo que
corresponde a QA.

### D2 · Integración tecnológica (Bloque C): dependencia interna gestionada + nativo parcial

Se elige **A (dependencia interna gestionada) combinada con C (nativo parcial)**. Se descarta B.

- **A.** FORJA fija OpenSpec (`forja/change/vendor/package.json` + `package-lock.json` con
  integridad) y lo instala con `forja setup` en `<FORJA_HOME>/openspec/<versión>` mediante
  `npm ci --ignore-scripts`. Una instalación por equipo, compartida por todos los proyectos.
- **C.** FORJA implementa solo lo que no existe en OpenSpec o cuya integración externa sería más
  compleja: el puente cambio ↔ misión (`plan`, `sync`, archivo condicionado), la adopción y la
  migración automatizadas, y una skill única.
- **B descartada.** La licencia MIT lo permitiría (conservando aviso y licencia), pero mantener una
  distribución propia o un fork de un CLI TypeScript con 13 dependencias contradice D-002 y
  multiplica el mantenimiento sin beneficio demostrado.
- **Se reutiliza sin reescribir:** validación estricta, `status`, `instructions` (guía enriquecida
  de cada artefacto con las reglas de `config.yaml`), `new change`, `archive` con sincronización de
  specs, `list`, `show`, esquemas.
- **No se usan:** `store`, `workset`, `view`, `context`, `doctor`, `feedback`, `update` y la
  generación de skills por herramienta. `openspec init` solo se usa con `--tools none`.

**Resolución del binario** (sin shims `.cmd`): `node` absoluto + `bin/openspec.js` de, por orden,
`FORJA_OPENSPEC` (ruta a la raíz del paquete), la instalación gestionada de la versión fijada y la
instalación global de npm solo si su `package.json` declara exactamente la versión fijada. Si no
hay ninguna compatible, el comando falla e indica `forja setup`. Entorno: telemetría,
comprobación de actualizaciones, animaciones, autocompletado y color desactivados; stdin cerrado.

### D3 · Interfaz operativa única (Bloque D)

| Comando | Qué hace | Implementación |
| --- | --- | --- |
| `forja setup [--check]` | Instala o comprueba el OpenSpec fijado y Node | nativo + `npm ci` |
| `forja adopt [RUTA] [--apply] [--json]` | Adopción, actualización y migración (D5) | nativo |
| `forja change new NOMBRE [--description T]` | Crea el cambio | `openspec new change` |
| `forja change list [--specs]` · `show` | Consulta | `openspec list/show` |
| `forja change instructions ARTEFACTO --change N` | Guía del artefacto para la skill | `openspec instructions` |
| `forja change status [N] [--mission ID] [--json]` | Artefactos + avance de la cola + deriva de `tasks.md` | `openspec status` + SQLite |
| `forja change validate [N\|--all]` | Validación estricta | `openspec validate --strict` |
| `forja change plan N --base-sha SHA [--write]` | Genera el lote de la cola desde `tasks.md` y enlaza las casillas | nativo |
| `forja change sync N [--mission ID] [--write]` | Casillas enlazadas ← SQLite; informa conflictos | nativo |
| `forja change archive N [--mission ID]` | Archiva tras comprobar validación, cola y casillas | nativo + `openspec archive -y` |
| `forja mission …` | Sin cambios de interfaz salvo `start` (D6) | existente |
| `forja openspec -- ARGS` | Escape de diagnóstico con el binario fijado; no forma parte del flujo | passthrough |

Por defecto la misión de un cambio tiene **el mismo ID que el cambio** y su base es
`<FORJA_HOME>/missions/<id>/mission.sqlite3`; `--mission` y `--db` lo sustituyen. Así no se
guarda un tercer registro del vínculo.

### D4 · Autoridad única por tipo de información (Bloque E)

| Información | Autoridad | Representaciones derivadas |
| --- | --- | --- |
| Necesidad y comportamiento esperado | `openspec/specs/` + deltas del cambio | — |
| Diseño técnico | `design.md` del cambio | — |
| Qué hay que hacer (plan funcional) | `tasks.md` | lote de la cola generado por `plan` |
| Plan de ejecución, dependencias, ejecutor | SQLite (cola) | — |
| Estado de una tarea enlazada | SQLite | casilla de `tasks.md` vía `sync` |
| Estado de una tarea no enlazada (nivel 1) | casilla de `tasks.md` | — |
| Coordinador vigente | eventos de SQLite (con cola) o «Misión activa» (sin cola) | línea en «Misión activa» |
| Alcance, autorizaciones, reservas | «Misión activa» | — |
| Implementación | Git | — |
| Resultados de pruebas | evidencias con SHA-256 y `Validation` | informes (instantáneas) |
| Conocimiento | `docs/knowledge/`, DECISIONS, BACKLOG | — |

**Enlace casilla ↔ tarea:** la casilla termina en `(forja: ID[, ID…])`. Está hecha cuando todas
sus tareas están `completed` en SQLite.

**Reglas de `sync`:** sin `--write` solo informa. Marca `[x]` las casillas cuyas tareas están
completadas. Nunca desmarca: una casilla `[x]` cuyas tareas no están completadas es un
**conflicto** que se informa (código 2) y se resuelve en la cola (`complete`, `cancel`) o
corrigiendo el enlace. Un ID inexistente es un error. Las casillas sin enlace no se tocan. La
escritura es atómica y conserva el resto de bytes (finales de línea incluidos).

Una tarea `cancelled` no cuenta como hecha: el coordinador enlaza la casilla con la tarea que la
sustituye (A1, regla E1–E3). La base SQLite es privada y local, así que la proyección en
`tasks.md` es lo único versionado del progreso (A1 R10): se sincroniza y confirma en Git al
cerrar cada bloque y antes de archivar.

**Reglas de `archive`:** validación estricta del cambio en verde; si hay casillas enlazadas, base
localizada, todas sus tareas completadas y `tasks.md` sincronizado (si solo falta sincronizar,
lo hace antes); ninguna casilla abierta; después `openspec archive N -y` (nunca
`--no-validate`). Así una misión terminada se archiva sin reconstruir a mano su documentación.
Archivar mueve la carpeta del cambio y, con ella, las evidencias que SQLite referencia (A1 R1):
por eso solo se archiva con la cola terminada; las referencias quedan como historial.

**Reglas de `plan`:** cada casilla sin enlace produce una tarea (`T<sección>-<n>`, bloque
`S<sección>`, `agent`/`executor` `manual` por defecto, `base_sha` dado) en un lote JSON por la
salida estándar o `--output`. Con `--write` añade los enlaces a `tasks.md`. El coordinador ajusta
ejecutores y salidas en el lote antes de `forja mission add`. Repetirlo no duplica tareas.

### D5 · Adopción y migración (Bloques F y G)

`forja adopt` automatiza la parte determinista de «Implementa FORJA en este proyecto»; el
protocolo (`docs/ADOPTION.md`) conserva solo lo que exige criterio (reglas funcionales,
desviaciones, datos `PENDIENTE`). Sin `--apply` es un diagnóstico sin escrituras.

| Modo detectado | Condición | Acciones |
| --- | --- | --- |
| `nuevo` | sin `openspec/` ni `docs/FORJA.md` | `openspec init --tools none` + `config.yaml` de la plantilla, skill `forja`, bloques `agents`/`claude`, `docs/FORJA.md`, handoff y coordinación de plantilla |
| `openspec` | `openspec/` sin `docs/FORJA.md` | lo anterior **sin** `init`; specs, cambios y archivo intactos; retira skills OpenSpec generadas |
| `actualizacion` | `docs/FORJA.md` presente | actualiza bloques y skill, retira skills OpenSpec generadas, registra la versión nueva en el historial |
| `al-dia` | nada que cambiar | ninguna escritura (código 0) |

- **Precondiciones:** repositorio Git, árbol limpio para `--apply`, proyecto no protegido
  (`nensgo`, `brunomath`, `callejero`) salvo `--allow-protected` cuando Dirección lo pide.
- **Skills subordinadas.** Una única skill `forja` (`.claude/skills/forja/SKILL.md` y
  `.agents/skills/forja/SKILL.md`) enseña el ciclo y delega la guía de cada artefacto en
  `forja change instructions`. Las skills `openspec*` y `.agents/skills/.openspec-target` se
  retiran **solo si** son idénticas a las que genera la versión fijada (se generan en un
  directorio temporal y se comparan byte a byte); las personalizadas se conservan y se informan.
- **Bloques.** `agents` y `claude` pasan a ser contenido de plantilla sin datos del proyecto (los
  datos van a `docs/FORJA.md`), por lo que `adopt` los sustituye completos de forma
  determinista. `mision-activa` nunca se sobrescribe.
- **Registro.** `docs/FORJA.md` recibe un bloque `forja:start version` con versión, SHA y fecha;
  el historial añade una fila solo si cambia la versión.
- **Idempotente:** una segunda ejecución no produce cambios. **Verificable:** `--json` enumera
  acciones, conflictos y pendientes; código 0 al día, 1 con cambios pendientes, 2 con conflictos
  que exigen decisión, 3 precondición incumplida. **Recuperable:** solo escribe con árbol limpio
  y en la rama de adopción, así que el rollback es Git (`git restore`/`git switch` y borrar la
  rama, o `git revert` tras integrar); nada se escribe fuera del proyecto.
- **No se convierten datos:** los cambios activos siguen válidos tal cual; sin cola, su
  `tasks.md` sigue siendo la autoridad (nivel 1). `plan` los enlaza cuando se abra una misión.
- **RP2 y CallejeroCAT:** se prepara el procedimiento y se valida sobre copias aisladas; no se
  modifican los proyectos reales.

### D6 · Medición del trabajo (§14)

Corrección sencilla de la atribución: `forja mission start ID TASK` registra el inicio de una
tarea manual lista; `complete` usa ese instante como inicio del intento. `status` y `report`
clasifican el trabajo por clase: **motor** (`shell`), **ejecutores automáticos** (`claude`,
`codex`), **coordinador directo** (manual con `agent` `claude` o `codex`), **intervención
humana** (`agent: manual`) y **espera por cuota**. Sin `start`, la duración del trabajo directo
queda «no medida» (no se infiere).

### D7 · Decisiones y documentos (Bloque H)

- Nueva decisión: FORJA es el único sistema de ingeniería autorizado y puede usar componentes
  externos internamente; sustituye la frase «OpenSpec no se modifica ni se sustituye»
  (`docs/OPENSPEC-PRACTICES.md`, A1 C8).
- Nueva decisión: excepción acotada a D-002 — Node y el paquete npm fijado de OpenSpec como única
  dependencia externa, gestionada por `forja setup`; el código de FORJA sigue en Python estándar.
- `openspec/config.yaml` (de FORJA y de la plantilla) se corrige: su `context` declara vigentes
  D-009 y D-013 (A1 C9) y OpenSpec lo inyecta en cada `instructions`. Se reduce a lo que la guía
  de artefactos necesita y remite a AGENTS.md.
- La spec `forja-adoption` deja de exigir relevo sin canal de ejecución entre agentes (D-023).

## Risks / Trade-offs

- **Dependencia de Node y npm** para OpenSpec → `forja setup --check` lo diagnostica; el resto de
  FORJA sigue en Python estándar.
- **Rutas a cambios archivados** escritas en documentos y pruebas (A1 R2) → archivar con
  `forja change archive` solo al cerrar la misión y buscar referencias antes de mover.
- **Cambios de formato de OpenSpec** → versión fijada; una actualización es una decisión con
  pruebas (`forja setup` instala solo la versión del lockfile).
- **Retirar skills** podría eliminar personalizaciones → solo se retiran copias idénticas a las
  generadas por la versión fijada; Git conserva el historial.
- **Conflictos de casillas** → `sync` nunca desmarca ni sobrescribe sin informar.
- **Paralelismo limitado** por raíces de escritura: el ejecutor Claude solo lee bajo su `cwd`, así
  que las tareas que leen todo el repositorio reservan la raíz.

## Migration Plan

1. `forja setup` en el equipo (una vez).
2. En cada proyecto, «Implementa FORJA en este proyecto» → `forja adopt` (diagnóstico) →
   `forja adopt --apply` en la rama de adopción → revisión → commit → integración autorizada.
3. Rollback: descartar la rama o `git revert` del commit de adopción.
4. FORJA se migra a sí mismo con el mismo comando (escenario «FORJA + OpenSpec»).
