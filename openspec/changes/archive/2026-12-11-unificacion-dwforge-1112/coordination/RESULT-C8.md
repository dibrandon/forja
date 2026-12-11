# Resultado C8

Estado: COMPLETADO

Base SHA: `019d70a3bcc4cee89c0f983aee9ba7ac7ce27e5c` (`feat/unificacion-dwforge`)

## Archivos creados/modificados (lista exacta)

- Modificado `AGENTS.md`.
- Modificado `README.md`.
- Modificado `docs/DECISIONS.md`.
- Creado `docs/MISSIONS.md`.
- Modificado `docs/COLLABORATION.md`.
- Modificado `handoffs/README.md`.
- Modificado `openspec/config.yaml`.
- Modificado `openspec/changes/unificacion-dwforge-1112/tasks.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-C8.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-C8.txt`.

## Qué se hizo

- [HECHO] C8.1. Registrada D-021 según la orden de Dirección. Se conservó la fila histórica
  de D-001 y se añadió una nota de vigencia. Se actualizó el alcance de FORJA para incluir
  orquestación local mediante cola y ciclos finitos. D-009 y D-013 mantienen su vigencia.
  `coordination/ORDEN-DIRECCION.md:35,103,224` en `019d70a`.
  `docs/DECISIONS.md:27,29`, `AGENTS.md:36,43` sobre la misma base.
- [HECHO] C8.2. La guía contiene configuración, criterios de cuota, coordinación manual,
  sintaxis y códigos de salida, un ejemplo operativo y el procedimiento de pausa, respaldo
  y vuelta a la versión estable. Quedaron marcadas 8.1 y 8.2.
  `docs/MISSIONS.md:7,52,80,119,200`, `tasks.md:105,106` sobre `019d70a`.

## Pruebas ejecutadas y resultado

- [HECHO] Bloques `powershell` de `docs/MISSIONS.md` ejecutados desde el lanzador
  `bin\forja.cmd`. Se usó un árbol temporal con `GIT_WORK_TREE` y metadatos Git existentes
  en solo lectura para obtener el SHA base. Se comprobaron alta, precedencias, pausa,
  reanudación, ejecución shell real, traspaso de evidencia con SHA-256, cierre manual y
  exportación del informe. Los tres ciclos devolvieron 3, 3 y 0. Se pausó la base
  terminada y se ejecutó el ejemplo de respaldo, incluidas las comprobaciones de
  integridad y claves foráneas. La copia reabrió con el mismo ID, SHA, pausa,
  estados, secuencia 10 y referencia de evidencia vigente. Los datos fueron sintéticos.
- [HECHO] `bin\forja.cmd mission --help` y `bin\forja.cmd mission <comando> --help`.
  Se contrastaron los 11 subcomandos y sus opciones con la guía y con
  `forja/mission/cli.py:253` en `019d70a`. La implementación de cuota y las rutas se
  contrastaron con `forja/mission/quota.py:45,151`, `forja/mission/db.py:198,329` y
  `forja/mission/report.py:209` en el mismo SHA.
- [HECHO] `git diff` y comprobación con `python -X utf8 -` y `git show HEAD:docs/DECISIONS.md`.
  D-001, D-009, D-013 y D-017 conservan sus filas. Siguen fuera de alcance las ocho
  exclusiones ajenas a orquestación y cola. El diff mantiene las reservas en
  «Misión activa» en todos los documentos operativos. `git diff --check` (0).
- [HECHO] `git rev-parse --verify 'pre-unificacion-20261211^{commit}'` y
  `git --git-dir D:/dev/forja/.git rev-parse --verify HEAD` (0). Ambos resolvieron a
  `02993fc9c4c4b0a3f3596c5bafd7248a55f260f2`.
- [HECHO] `python -X utf8 -m unittest discover -s tests -t .` (1). De 184 pruebas,
  176 aprobadas, seis omitidas y tres errores repartidos entre los dos métodos de
  cierre de subprocesos señalados en el brief. Dos corresponden al timeout y limpieza
  de `tests.test_claude_usage.ClaudeUsageTest.test_silent_process_times_out` y el otro a
  `tests.test_codex.AppServerClientTest.test_version_timeout_kills_grandchild_through_shim`.
  La misma colección con `python -X utf8 -` y `unittest.defaultTestLoader.discover`,
  excluyendo solo esos dos métodos, ejecutó 182 con 176 aprobadas y seis omitidas (0).
- [HECHO] `openspec.cmd validate --all --strict` (0). Cuatro elementos válidos.
  `openspec.cmd instructions apply --change unificacion-dwforge-1112 --json`
  confirmó 15 de 23 tareas completadas.
- [HECHO] `bin\forja.cmd quota status` (1) falló al reemplazar la caché de Claude
  con WinError 5. `bin\forja.cmd quota status --offline` (0) usó las fuentes locales.

## Decisiones técnicas tomadas y por qué

- [HECHO] La guía usa «Misión activa» para alcance, autorizaciones, decisiones, aceptación de
  bloques y reservas. La base rige tareas, intentos y eventos. El informe fechado enlaza
  esas fuentes a través de su ID, SHA y secuencia. Se conserva la coordinación por archivos
  cuando la misión prescinde de la cola. `design.md:54,280` en `019d70a`.
- [PROPUESTA] En el ejemplo se eligió una tarea shell de Python y una tarea humana
  `manual` para comprobar el circuito vigente de Windows con biblioteca estándar, sin
  depender de una sesión de agente ni consumir cuota. La guía explica los perfiles de
  Claude y Codex y distingue los mínimos de esta misión de la configuración general.

## Dudas / riesgos / desviaciones respecto al brief

- [HECHO] El encargo de esta sesión asigna a Codex este bloque. Se interpretó
  «responsable propuesto» en `tasks.md:101` como propuesta previa. La reserva de
  `handoffs/README.md` permite actualizar el índice según 8.1. El archivo «Misión activa»
  queda a cargo del coordinador, conforme a `BRIEF-C-COMUN.md`.
- [HECHO] El ensayo usó un árbol de trabajo temporal asociado en solo lectura al Git
  existente. Se evitó inicializar o materializar un segundo repositorio para respetar
  la prohibición de escrituras Git del bloque.
- [NO VERIFICADO] La suite íntegra fuera del sandbox queda para el integrador. La
  comprobación de Git Bash de C7.2 permanece pendiente. El ensayo del checkout
  estable y de continuidad tras rollback corresponde a V.3. C8 comprobó el tag,
  el respaldo y la reapertura, con las evidencias del ejemplo aún en su raíz.

## Requiere decisión de Dirección

Ninguna para C8.

## Mensaje de commit propuesto (Context/Changes/Validation/Notes)

Un commit lógico. Mensaje íntegro en [COMMIT-C8.txt](COMMIT-C8.txt).

## Siguiente paso

El coordinador ejecuta la suite íntegra en el entorno de integración y materializa el
commit tras su revisión. V.3 ensaya la vuelta al FORJA estable con la copia y el
inventario autorizado de evidencias.
