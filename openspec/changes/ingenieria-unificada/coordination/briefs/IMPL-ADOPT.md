# Brief IMPL-ADOPT · Adopción y migración automatizadas, plantillas y skill única

Misión FORJA `ingenieria-unificada` (v0.6.0). Coordinador: Claude Code. Ejecutas una tarea
automática de FORJA (`executor: claude`) en el worktree de la rama `feat/ingenieria-unificada`.
No abras ciclos de FORJA, no lances agentes y no hagas operaciones Git de escritura en este
repositorio (las pruebas sí pueden crear repositorios Git temporales).

## Lee primero

`openspec/changes/ingenieria-unificada/design.md` (D1, D5 y D7 son tu especificación),
`openspec/changes/ingenieria-unificada/specs/forja-adoption/spec.md`,
`openspec/changes/ingenieria-unificada/coordination/RESULT-IMPL-CHANGE.md` (la API del adaptador
de OpenSpec que debes reutilizar, en `forja/change/`), `docs/ADOPTION.md` (protocolo actual; tú
automatizas su parte determinista), `templates/` y `openspec/changes/ingenieria-unificada/
audit/MATRIZ.md` (C1–C9, R7).

## Archivos

- **Puedes crear o modificar:** `forja/adopt.py` (o un paquete `forja/adopt/`), `forja/cli.py`
  (solo para registrar `adopt`), `templates/` (todo), pruebas nuevas `tests/test_adopt*.py` y tu
  informe `openspec/changes/ingenieria-unificada/coordination/RESULT-IMPL-ADOPT.md`.
- **No toques:** `forja/change/` (salvo que falte algo imprescindible: entonces dilo en el
  informe sin cambiarlo), `forja/mission/`, `docs/`, `openspec/specs/`, `openspec/config.yaml`,
  `AGENTS.md`, `CLAUDE.md`, `.claude/`, `.agents/` ni otros archivos de la carpeta del cambio.

## Qué construir

1. **Skill única** `templates/skills/forja/SKILL.md` (frontmatter `name: forja` y una
   `description` que la active ante cualquier trabajo de especificación, cambio, misión,
   adopción o archivo; válida para Claude Code y Codex). Contenido breve (≤ 150 líneas): el ciclo
   de D1, los tres niveles de proporcionalidad y cómo elegir, los comandos `forja change …`,
   `forja mission …` y `forja adopt`, la regla de autoridad (no marcar a mano casillas con
   `(forja: …)`; las sin enlace sí, en nivel 1), que la guía de cada artefacto se obtiene con
   `forja change instructions <artefacto> --change <nombre>` (y que, si esa guía pide marcar
   casillas enlazadas, manda la regla de FORJA), separación de QA, y que nunca se invoca
   `openspec` directamente ni se ejecuta `openspec init`/`update` en un proyecto.
2. **Plantillas deterministas:** los bloques `agents` (en `templates/project/AGENTS.md`) y
   `claude` (en `templates/project/CLAUDE.md`) sin `{{…}}`: los datos del proyecto (responsable,
   handoff, coordinación, reserva de cuota, particularidades) se leen en `docs/FORJA.md`. Ambos
   bloques describen el flujo unificado (skill `forja`, `forja change`, sin skills de OpenSpec).
   `templates/project/docs/FORJA.md` gana un bloque `<!-- forja:start version -->` …
   `<!-- forja:end version -->` con versión, SHA y fecha que gestiona `adopt`.
   `templates/project/openspec/config.yaml`: `context` sin decisiones desfasadas (A1 C9), corto,
   remitiendo a AGENTS.md. Actualiza `templates/README.md`. Quita la referencia obsoleta «ADOPTION.md §6» de esa plantilla (el protocolo ya no tiene ese paso; DOC lo reescribió). El texto fuera de los bloques de la
   plantilla de AGENTS.md puede conservar `{{…}}` (lo rellena el agente en la adopción inicial).
3. **`forja adopt [RUTA] [--apply] [--json] [--allow-protected]`** según D5: modos `nuevo`,
   `openspec`, `actualizacion`, `al-dia`; precondiciones (Git, árbol limpio para `--apply`,
   proyectos protegidos `nensgo`, `brunomath`, `callejero` por nombre de carpeta o remoto);
   acciones deterministas: `openspec init --tools none --language es --scope project` solo sin
   `openspec/` (y `config.yaml` de la plantilla), skill `forja` en `.claude/skills/forja/` y
   `.agents/skills/forja/`, retirada de skills `openspec*` y `.agents/skills/.openspec-target`
   **solo si** son idénticas byte a byte a las que genera la versión fijada en un directorio
   temporal (`init --tools claude,codex`), bloques `agents`/`claude` insertados al final o
   sustituidos completos (aceptando texto extra tras el identificador en la marca de inicio),
   **preservación de bloques anteriores:** si un bloque `agents` o `claude` existente difiere del
   de la plantilla vigente (por ejemplo, los de v0.3.0 con datos del proyecto rellenados), antes
   de sustituirlo copia su contenido literal a `docs/FORJA.md`, en una sección
   «## Bloques anteriores preservados por forja adopt» (fecha, archivo, versión registrada y el
   texto en un bloque de código), y añade a pendientes «trasladar los datos del proyecto del
   bloque anterior a FORJA.md»; nada se pierde y una segunda ejecución no vuelve a copiarlo;
   `docs/FORJA.md` creado desde la plantilla con los campos que se conocen y `PENDIENTE: …` en el
   resto, o actualizado en su bloque `version` con fila de historial solo si cambia la versión,
   `docs/HANDOFF.md` y `docs/coordination/` de plantilla solo si no existe ningún bloque
   `mision-activa` ni carpeta de coordinación. Marcas duplicadas, sin cierre o con otro
   identificador: conflicto sin escrituras. Una skill de FORJA instalada que difiera de la
   plantilla y de cualquier versión anterior conocida es conflicto. Salida humana y `--json`
   (acciones, conflictos, pendientes para el agente). Códigos 0/1/2/3 de D5. Nunca escribe fuera
   del proyecto; nunca toca `openspec/specs`, `openspec/changes` ni `mision-activa`.

## Pruebas (obligatorias)

`tests/test_adopt*.py` con repositorios Git temporales y datos sintéticos, simulando el
adaptador de OpenSpec (inyección de una función o un objeto falso; sin red ni npm). Cubre: los
tres escenarios (nuevo, con OpenSpec, con FORJA + OpenSpec de una versión anterior), idempotencia
(segunda `--apply` sin cambios y código 0), diagnóstico sin escrituras, árbol sucio (3),
proyecto protegido (3) y `--allow-protected`, skill de OpenSpec personalizada conservada (2 o
informada según D5), marcas mal formadas (2), conservación de specs, cambios activos y
`mision-activa` byte a byte, y rollback con Git (`git checkout`/`git clean` deja el árbol como
antes). Ejecuta la suite completa con `python -X utf8 -m unittest discover -s tests -t .` y copia
el resultado literal en tu informe.

## Entrega

`RESULT-IMPL-ADOPT.md`: archivos, decisiones tomadas dentro del diseño, salida de ejemplo de
`forja adopt --json` sobre un repositorio sintético, resultado literal de la suite, limitaciones
y lo no comprobado.
