# Resultado C7

Estado: PARCIAL

Base SHA: `69a8996d74d70585a62debfdf64fe6d3c939d420` (`feat/unificacion-dwforge`)

## Archivos creados/modificados (lista exacta)

- Modificado `forja/cli.py`.
- Creado `forja/mission/cli.py`.
- Creado `tests/test_mission_cli.py`.
- Modificado `openspec/changes/unificacion-dwforge-1112/tasks.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-C7.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-C7.txt`.

## Qué se hizo

- [HECHO] C7.1 completada. El router común expone `init`, `add`, `status`, `run`,
  `pause`, `resume`, `handoff`, `complete`, `resolve`, `cancel` y `report`.
  La CLI comprueba la identidad de la misión tanto con la ruta predeterminada como con
  `--db`. Las consultas leen el estado y las causas de espera, las referencias o el
  informe sin admitir intentos ni consultar cuota.
  `forja/cli.py:150`, `forja/mission/cli.py:56,235,253`, `tests/test_mission_cli.py:85,96,124`
  sobre `69a8996`.
- [HECHO] El cierre manual verifica las salidas declaradas y los hashes vigentes de las
  entradas antes de que el almacén registre el intento. La resolución vuelve a comprobar
  la causa persistida y conserva el límite de intentos. Para un efecto incierto se
  registran los metadatos de la evidencia de reconciliación en el evento. Si el fin del
  proceso es incierto, el almacén exige además la prueba de cierre del árbol.
  `forja/mission/cli.py:132,143,174,216`, `forja/mission/store.py:184,213`,
  `tests/test_mission_cli.py:149,189,207,224,244,258,275` sobre `69a8996`.
- [HECHO] C7.2 verificada en PowerShell con `bin\forja.cmd` y `python -X utf8 -m forja`.
  Queda pendiente el mismo recorrido por `bin/forja` en Git Bash.
  `tests/test_mission_cli.py:297,301,304`, `tasks.md:93,94` sobre `69a8996`.

## Pruebas ejecutadas y resultado

- [HECHO] `python -X utf8 -m unittest tests.test_mission_cli tests.test_cli` (0).
  26 pruebas, 25 aprobadas y una omitida por el error de arranque de Git Bash.
  Se ejercieron los códigos 0 a 4 de `run`, las dos rutas, la ayuda, el cierre y la
  reconciliación con evidencias, las consultas de solo lectura y las regresiones de
  cuota y statusline.
- [HECHO] Dos ensayos con `powershell.exe -NoProfile -NonInteractive -Command`, uno
  por lanzador, en bases y proyectos temporales separados. Cada ensayo verificó
  salida y código de 11 invocaciones desde `init` hasta `report`. Incluyó pausa y
  reanudación, una tarea shell real, traspaso de su evidencia y cierre manual.
- [HECHO] `bash.exe --version` falló con `0xC0000142` tanto para `usr\bin\bash.exe`
  como para `bin\bash.exe` de Git. La llamada desde `cmd.exe /d /c` a
  `bash.exe --noprofile --norc -c "./bin/forja --help"` tuvo el mismo resultado. El
  error aparece antes de cargar FORJA. La regresión omite Git Bash si falta el
  binario o si la comprobación de versión devuelve ese código de inicialización.
- [HECHO] `python -X utf8 -m unittest discover -s tests -t .` (1). 184 pruebas,
  con 176 aprobadas, seis omitidas y tres errores repartidos entre los dos métodos
  de la línea base señalados en el brief. El timeout y la limpieza de
  `tests.test_claude_usage.ClaudeUsageTest.test_silent_process_times_out` aportaron
  dos errores. El timeout de
  `tests.test_codex.AppServerClientTest.test_version_timeout_kills_grandchild_through_shim`
  aportó el tercero. Con la misma detección de pruebas mediante
  `python -X utf8 -` y `unittest.defaultTestLoader.discover("tests", top_level_dir=".")`,
  excluyendo solo esos dos métodos, pasaron 176 pruebas y se omitieron seis de 182 (0).
- [HECHO] `openspec.cmd validate --all --strict` (0), cuatro elementos válidos.
  `openspec.cmd instructions apply --change unificacion-dwforge-1112 --json`
  confirmó 13/23 tareas, con 7.1 marcada y 7.2 pendiente. Se usó el lanzador
  `.cmd` tras el error de AuthorizationManager del shim `.ps1`.
- [HECHO] `git diff --check` (0). También se comprobaron los espacios finales de los
  archivos nuevos y la estructura del mensaje de commit.
- [HECHO] `bin\forja.cmd quota status` terminó con WinError 5 al reemplazar la caché
  de Claude en el sandbox. `bin\forja.cmd quota status --offline` devolvió 0.
  La observación en línea quedó [NO VERIFICADO]. Las pruebas de concesión y cuota
  de misión usaron respuestas sintéticas.

## Decisiones técnicas tomadas y por qué

- [HECHO] `add --file` recibe un array JSON, el formato de C1. `status --json`
  devuelve `forja.mission-status/1` con ID, base, pausa, secuencia y tareas,
  siguiendo la instantánea del almacén. `run` conserva los códigos de C6.
  `--allow-codex all` se usa por sí solo y concede un intento por tarea Codex en
  esa invocación.
  `forja/mission/plan.py:174`, `forja/mission/runner.py:141` en `69a8996`;
  `forja/mission/cli.py:50,56,111` sobre `69a8996`.
- [HECHO] `complete` admite omitir `--evidence` solo cuando el plan declara cero
  salidas, un lote válido según C1. Si hay salidas, se exige la lista exacta. La
  CLI también expone `cancel --evidence` para conciliar directamente un intento
  incierto, incluido el caso de límite agotado.
  `forja/mission/plan.py:118`, `forja/mission/store.py:192,205` en `69a8996`;
  `forja/mission/cli.py:132,143,276` sobre `69a8996`.

## Dudas / riesgos / desviaciones respecto al brief

- [NO VERIFICADO] El recorrido de 7.2 en Git Bash requiere un entorno donde
  `bash.exe` se inicialice. El test reutiliza el mismo contrato que los otros
  dos lanzadores.
- [NO VERIFICADO] La suite íntegra fuera del sandbox queda pendiente para el
  integrador. La línea base `69a8996` reprodujo los tres errores de los dos métodos
  indicados antes de introducir C7. No se lanzó inferencia Codex durante las pruebas.

## Requiere decisión de Dirección

Ninguna.

## Mensaje de commit propuesto (Context/Changes/Validation/Notes)

Un commit lógico. Mensaje íntegro en [COMMIT-C7.txt](COMMIT-C7.txt).

## Siguiente paso

Claude ejecuta la suite íntegra y la regresión del lanzador Bash en el entorno de
integración. Con ambos resultados en verde puede marcar 7.2 y materializar el
commit del bloque.
