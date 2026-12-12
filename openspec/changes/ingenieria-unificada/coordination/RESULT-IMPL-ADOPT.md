# RESULT-IMPL-ADOPT · Adopción y migración automatizadas, plantillas y skill única

Tarea `IMPL-ADOPT` (bloque F) de `ingenieria-unificada`, ejecutada por Claude Code en
`feat/ingenieria-unificada`, sin operaciones Git de escritura en el repositorio. La confirmación
corresponde al coordinador. Especificación: D1, D5 y D7 de `design.md` y la spec delta
`forja-adoption`.

## Archivos

| Archivo | Cambio |
| --- | --- |
| `forja/adopt.py` | Nuevo. `forja adopt`: precondiciones, detección de modo, plan sobre una vista superpuesta del proyecto, ejecución, informe humano y `--json` |
| `forja/cli.py` | Registro de `adopt` (dos líneas) |
| `templates/skills/forja/SKILL.md` | Nueva. Skill única `forja` (120 líneas) para Claude Code y Codex |
| `templates/project/AGENTS.md` | Bloque `agents` determinista, sin `{{…}}`, con el flujo unificado. Fuera del bloque se conservan los `{{…}}` y el flujo ya no cita `openspec-propose` |
| `templates/project/CLAUDE.md` | Bloque `claude` determinista: skill `forja`, sin skills de OpenSpec |
| `templates/project/docs/FORJA.md` | Bloque `version` (versión, commit y fecha) y campos que antes estaban en los bloques: responsable, handoff, coordinación, reserva de cuota y particularidades |
| `templates/project/openspec/config.yaml` | `context` breve que remite a AGENTS.md y docs/FORJA.md, sin D-009/D-013 (A1 C9) y sin «ADOPTION.md §6». Reglas de FORJA para las casillas enlazadas |
| `templates/project/docs/HANDOFF.md` | Sin «v0.3.1» ni «tarea OpenSpec» |
| `templates/README.md` | Tabla de plantillas, destino y quién gestiona cada una |
| `tests/test_adopt.py` | 17 pruebas con repositorios Git temporales y OpenSpec simulado |
| `tests/test_adopt_openspec_real.py` | 2 pruebas opcionales contra el OpenSpec fijado real (`FORJA_ADOPT_REAL_OPENSPEC=1`) |

No he tocado `forja/change/`: su API (`resolve_openspec()`, `OpenSpec.run(args, cwd=…)`,
`read_pin()`, `OpenSpecError`) bastó. Tampoco he tocado `docs/`, `forja/mission/` ni otros
archivos del cambio. `openspec/changes/ingenieria-unificada/tasks.md` aparece modificado en el
árbol, pero esa modificación no es mía.

## Interfaz

`forja adopt [RUTA] [--apply] [--json] [--allow-protected]`. `RUTA` es la raíz del repositorio y
por defecto `.`.

| Código | Significado |
| --- | --- |
| 0 | Al día, o `--apply` correcto sin conflictos pendientes |
| 1 | Hay cambios pendientes (diagnóstico) |
| 2 | Hay conflictos que exigen decisión |
| 3 | Precondición incumplida, o fallo al aplicar (con indicación de recuperación con Git) |

API para pruebas y E2E: `forja.adopt.run_adopt(path, apply=…, allow_protected=…,
openspec_factory=…, forja_info=ForjaInfo(...), templates=…, known_skill_hashes=…)` devuelve el
informe como `dict`. `openspec_factory` es cualquier invocable que devuelva un objeto con
`run(args, *, cwd)` → `CompletedProcess`. Por defecto usa `resolve_openspec`.

## Decisiones tomadas dentro del diseño

1. **Raíz exacta.** `RUTA` tiene que ser la raíz del repositorio. Una subcarpeta da 3, para no
   adoptar por sorpresa la raíz de un monorepositorio.
2. **Protección también en el diagnóstico (3).** Se comprueba el nombre de la carpeta raíz, el
   de la carpeta del repositorio principal (vía `git-common-dir`, para cubrir los worktrees) y
   las URL de los remotos, sin distinguir mayúsculas. El mensaje cita el remoto por su nombre y
   nunca su URL, para no exponer credenciales incrustadas.
3. **OpenSpec solo cuando hace falta.** Se necesita si falta `openspec/` (init) o si hay skills
   `openspec*` que comparar. En ese caso también el diagnóstico lo resuelve y, si no está, da 3
   con el mensaje de `forja setup`. Así el diagnóstico anticipa lo que hará `--apply`.
4. **Referencia de skills.** Se genera con los mismos argumentos que usó A0
   (`init --tools claude,codex --language es --scope project --no-animation <tmp>`) en un
   directorio temporal del sistema. Es la única escritura fuera del proyecto y se borra al
   terminar. El init del proyecto usa
   `init --tools none --language es --scope project --no-animation <raíz>` y después sustituye
   `config.yaml` por la plantilla.
5. **Retirada por carpeta de skill.** Una carpeta se retira solo si contiene exactamente los
   mismos archivos que la generada, con los mismos bytes. Una carpeta `openspec*` que la versión
   fijada no genera (propia, o de un perfil ampliado) se conserva como conflicto. Si la
   diferencia es solo de finales de línea, el detalle lo dice. Solo se retiran archivos
   versionados, porque Git debe poder restaurarlos. Si una copia idéntica no está versionada, se
   conserva y se emite un aviso.
6. **Conflictos bloqueantes y no bloqueantes.** Son bloqueantes las marcas mal formadas y los
   archivos que no son UTF-8: con ellos `--apply` no escribe nada. No son bloqueantes las skills
   `openspec*` personalizadas, la skill `forja` desconocida y los archivos ignorados por Git que
   habría que modificar. En esos casos se conserva el elemento en conflicto, se aplica el resto
   y el código es 2. Esto sigue el escenario de la spec «se conserva y la adopción la informa
   como pendiente de decisión».
7. **Verificación tras aplicar.** Después de escribir, `adopt` vuelve a planificar. Si quedara
   alguna acción, devuelve 3. Los conflictos que queden dan 2 y, si no queda ninguno, 0.
8. **Marcas.** Se aceptan solo en líneas propias y se ignoran dentro de bloques de código
   cercados. Se acepta texto libre tras el identificador en la marca de inicio. Son conflicto las
   marcas duplicadas, las que no tienen cierre o no cierran `-->`, las cerradas con otro
   identificador y los identificadores desconocidos. Los bloques bien formados con otro
   identificador conocido (por ejemplo `mision-activa` dentro de AGENTS.md) no se tocan, byte a
   byte.
9. **Sustitución y preservación.** La comparación con la plantilla ignora los finales de línea,
   y la escritura conserva los del archivo (CRLF incluido). Solo se preserva cuando cambia el
   contenido entre las marcas: si cambia únicamente el texto de la marca de inicio, se sustituye
   sin copiar nada. Lo que se copia es el contenido literal entre las marcas. Va bajo
   `### <fecha> · <archivo> · versión registrada <v>`, en un bloque de código con una cerca más
   larga que cualquier secuencia de comillas invertidas del contenido. Por eso las marcas de
   FORJA nunca reaparecen fuera de un bloque de código. Si el mismo texto ya está en la sección,
   no se vuelve a copiar.
10. **Versión registrada.** Se lee del bloque `version`. Si no lo hay, de la fila
    «Versión de FORJA» de la tabla de v0.3.0. Si tampoco, queda como «desconocida».
11. **Bloque `version`.** Se escribe cuando falta, cuando cambia la versión o cuando hay otras
    acciones y el SHA difiere. Que solo cambie el SHA de FORJA no genera cambios: la plantilla
    aplicada es la misma y así no aparece ruido en cada commit de FORJA. La fila de historial se
    añade solo si cambia la versión. En un `docs/FORJA.md` antiguo, el bloque se inserta tras el
    título `#`.
12. **`docs/FORJA.md` nuevo.** Con lo que se sabe: carpeta del proyecto, versión, SHA, fecha,
    versión fijada de OpenSpec y si se inicializó o ya existía, handoff y coordinación (creados,
    o detectados cuando hay uno solo), acción y rama. El resto queda como
    `PENDIENTE: <qué falta>`, incluido el agente: `adopt` no sabe quién lo ejecuta.
13. **Handoff y coordinación.** Se crean juntos y solo si no hay ningún bloque `mision-activa`
    (se buscan en los `.md` versionados o no ignorados) ni ninguna carpeta `coordination`. Nunca
    sobrescriben: un `docs/HANDOFF.md` sin bloque se informa como pendiente.
14. **Pendientes calculados sobre el estado final.** Incluyen los `{{…}}` fuera de los bloques
    en AGENTS.md y CLAUDE.md, los de `config.yaml` y del handoff, los `PENDIENTE:` de FORJA.md,
    la sección de bloques preservados («trasladar los datos del proyecto del bloque anterior a
    FORJA.md») y, en modo `openspec`, la integración del `config.yaml` propio. Los pendientes
    persisten mientras siga su causa y no cambian el código de salida. **Avisos:** rama `main` o
    `master`, FORJA con cambios sin confirmar y archivos nuevos en rutas ignoradas.
15. **Seguridad de escritura.** Cada ruta tiene que ser relativa, sin `..`, fuera de
    `openspec/specs` y `openspec/changes`, con el padre resuelto dentro del proyecto y sin
    enlaces simbólicos. Las escrituras son atómicas. Tras el init, `git status` debe mostrar
    solo archivos bajo `openspec/`; si no, se detiene con 3 sin borrar nada y la recuperación es
    Git. Se eliminan las carpetas de skill vacías, pero no `.claude/skills` ni `.agents/skills`.
16. **Versiones anteriores de la skill.** `KNOWN_SKILL_SHA256` (SHA-256 con finales LF) está
    vacío en v0.6.0. Cada cambio publicado de `templates/skills/forja/SKILL.md` debe añadir allí
    el hash de la versión anterior. Si no se hace, los proyectos que la tengan verán un conflicto
    `skill-forja`.

## Salida de ejemplo

Repositorio sintético `demo-rp` con FORJA v0.3.0 y OpenSpec: bloques antiguos con datos, una
skill `openspec-propose` personalizada, el resto de skills idénticas a las generadas y una
«Misión activa». Diagnóstico con OpenSpec simulado, versión y SHA de FORJA fijados para la
prueba. He sustituido la ruta temporal por `<TEMP>`.

```json
{
  "schema": "forja.adopt/1",
  "proyecto": "<TEMP>\\demo-rp",
  "modo": "actualizacion",
  "modo_detectado": "actualizacion",
  "aplicado": false,
  "codigo": 2,
  "resultado": "conflictos que exigen decisión",
  "forja": {
    "version": "v0.6.0",
    "sha": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "fecha": "12/12/2026"
  },
  "openspec": "2.2.0",
  "acciones": [
    {"tipo": "crear", "ruta": ".claude/skills/forja/SKILL.md", "detalle": "skill forja"},
    {"tipo": "crear", "ruta": ".agents/skills/forja/SKILL.md", "detalle": "skill forja"},
    {"tipo": "retirar", "ruta": ".claude/skills/openspec/", "detalle": "idéntica a la generada por OpenSpec 2.2.0"},
    {"tipo": "retirar", "ruta": ".agents/skills/openspec/", "detalle": "idéntica a la generada por OpenSpec 2.2.0"},
    {"tipo": "retirar", "ruta": ".agents/skills/openspec-propose/", "detalle": "idéntica a la generada por OpenSpec 2.2.0"},
    {"tipo": "retirar", "ruta": ".agents/skills/.openspec-target", "detalle": "idéntico al generado por OpenSpec 2.2.0"},
    {"tipo": "sustituir-bloque", "ruta": "AGENTS.md", "detalle": "bloque agents sustituido por el de la plantilla (contenido anterior preservado en docs/FORJA.md)"},
    {"tipo": "sustituir-bloque", "ruta": "CLAUDE.md", "detalle": "bloque claude sustituido por el de la plantilla (contenido anterior preservado en docs/FORJA.md)"},
    {"tipo": "actualizar", "ruta": "docs/FORJA.md", "detalle": "bloque version añadido (v0.6.0, aaaaaaaaaaaa); fila de historial; 2 bloque(s) anterior(es) preservado(s)"}
  ],
  "conflictos": [
    {
      "tipo": "skill-openspec",
      "ruta": ".claude/skills/openspec-propose",
      "detalle": "Skill de OpenSpec personalizada (difieren de la generada: .claude/skills/openspec-propose/SKILL.md): se conserva; decide qué hacer con lo que tenga de propio",
      "bloqueante": false
    }
  ],
  "pendientes": [
    "docs/FORJA.md: completar 1 dato(s) «PENDIENTE: …» (lo que no se pueda saber queda como PENDIENTE)",
    "Trasladar los datos del proyecto del bloque anterior a FORJA.md: docs/FORJA.md conserva la sección «Bloques anteriores preservados por forja adopt»; bórrala cuando estén trasladados"
  ],
  "avisos": [],
  "error": null
}
```

Las acciones están compactadas a una línea por objeto. La salida real usa `indent=2`. La salida
humana del mismo caso termina en
`Resultado: conflictos que exigen decisión (código 2).`, y la versión final de `format_human`
añade: «Ningún conflicto es bloqueante: --apply aplica las acciones y conserva lo que está en
conflicto.»

## Comprobaciones

- **`tests/test_adopt.py`: 17 pruebas, todas en verde.** Cubren:
  - Los tres escenarios: nuevo, con OpenSpec, y FORJA v0.3.0 con OpenSpec.
  - Idempotencia: una segunda `--apply` tras el commit da 0 y `al-dia`, sin cambios en la
    instantánea ni en `git status`.
  - Diagnóstico sin escrituras, comprobado con una instantánea SHA-256 de todo el árbol de
    trabajo.
  - Árbol sucio (modificado o con archivos sin seguimiento): 3, sin escrituras.
  - Proyectos protegidos por carpeta y por remoto (3), y `--allow-protected`.
  - Skills `openspec*` personalizada y propia: se conservan, código 2, y se retiran las demás.
  - Cuatro tipos de marca mal formada: 2, sin escrituras ni init, también con `--apply`.
  - Skill `forja` desconocida (2) y de versión conocida (se sustituye).
  - Conservación byte a byte de `openspec/` (specs, cambio activo, archivo y `config.yaml`
    propio) y de `mision-activa`, en el handoff y dentro de AGENTS.md.
  - Preservación de los bloques anteriores sin duplicarse en la segunda ejecución.
  - Historial: una sola fila por cambio de versión, ninguna si solo cambia el SHA.
  - Marca de inicio con texto libre y finales CRLF.
  - Rollback con `git checkout -- .` y `git clean -fd`: el árbol vuelve a la instantánea
    previa.
  - Repositorio inexistente o subcarpeta (3), OpenSpec no disponible (3) e init que escribe
    fuera de `openspec/` (3, con indicación de recuperación).
  - CLI `--json` y salida humana.
- **`tests/test_adopt_openspec_real.py`, con OpenSpec 2.2.0 real.** En esta sesión no podía
  fijar variables de entorno en el comando, así que la ejecuté una vez quitando temporalmente la
  condición de la clase, y después la restauré. Resultado: `Ran 2 tests … OK`.
  - El init real con `--tools none` deja `config.yaml` de la plantilla, los dos `.gitkeep` y
    solo la skill `forja`. La segunda `--apply` da 0.
  - Las 14 skills y `.openspec-target` de este repositorio, copiadas a un repositorio temporal,
    se reconocen como generadas y se retiran sin conflictos.
- **Diagnóstico de solo lectura sobre este worktree con el OpenSpec real.** Lo ejecuté con una
  prueba temporal, ya borrada. Detectó el modo `openspec` y 20 acciones: crear la skill `forja`
  en las dos rutas, retirar las 7 + 7 skills y `.openspec-target`, insertar los bloques `agents`
  y `claude` y crear `docs/FORJA.md`, con 11 datos PENDIENTE. Código 1. La instantánea del árbol
  antes y después fue idéntica.

## Suite completa

Resultado literal de `python -X utf8 -m unittest discover -s tests -t .`. Incluye las 17 pruebas
nuevas; las 2 opcionales con OpenSpec real constan como omitidas.

```text
----------------------------------------------------------------------
Ran 280 tests in 107.042s

OK (skipped=5)
```

La suite pasó con el código final. Después de ella solo creé y borré dos pruebas temporales de
demostración: la salida de ejemplo y el diagnóstico de este worktree.

## Limitaciones y no comprobado

- **RP2 y CallejeroCAT no se han tocado**, según D5. Tampoco he aplicado `adopt` sobre FORJA:
  solo lo diagnostiqué. Si FORJA se migra a sí mismo, el coordinador debe decidir si añade el
  bloque `agents` a su propio AGENTS.md, que hoy es normativo, o registra esa diferencia.
- **Versión.** `forja/__init__.py` sigue en `0.5.1`, y `adopt` registra `v{__version__}`. REL
  debe subir la versión antes de adoptar proyectos reales.
- **Documentación (fuera de mi alcance).** `docs/ADOPTION.md`, paso 4, dice «recupéralos del diff
  de Git». Ahora `adopt` copia esos bloques a `docs/FORJA.md`, así que DOC o REL pueden ajustar
  ese texto.
- **Skills de otro origen.** Las skills de un perfil ampliado de OpenSpec, o de otra versión, se
  conservan como conflicto y no se retiran, por diseño. No he comprobado si RP2 o CallejeroCAT
  están en ese caso (A1 R7 y R8).
- **Pruebas reales no automáticas.** Las pruebas con OpenSpec real no forman parte de la suite
  normal: necesitan `FORJA_ADOPT_REAL_OPENSPEC=1` y una instalación ya resuelta. Las ejecuté una
  sola vez, en Windows. No he probado Linux ni macOS.
- **Concurrencia.** `adopt` no bloquea el proyecto. La garantía de recuperación descansa en el
  árbol limpio y en Git.
- **Permisos denegados en esta sesión.** No pude usar `python -c`, prefijos de variables de
  entorno en los comandos, lecturas fuera del worktree (paquete de OpenSpec instalado) ni
  consultar `core.autocrlf`. Lo sustituí por pruebas `unittest` y por la comparación de bytes
  normalizada en el código.
