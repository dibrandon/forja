# Resultado C3

Estado: COMPLETADO

Base SHA: `b724f309e3d1005d1dddf7baaa4cdc51b9e41d14`

## Archivos creados/modificados (lista exacta)

- Creado `forja/mission/process.py`.
- Creado `forja/mission/process_windows.py`.
- Creado `forja/mission/shell.py`.
- Creado `tests/test_mission_process.py`.
- Creado `tests/fixtures/mission_process.py`.
- Modificado `openspec/changes/unificacion-dwforge-1112/tasks.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-C3.md`.
- Creado `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-C3.txt`.

## Qué se hizo

- [HECHO] C3.1 valida ejecutable absoluto, `cwd`, raíz de escritura y tiempo límite.
  Windows rechaza shims implícitos y recibe argv literal. La captura conserva hasta 1 MiB
  por flujo por defecto y una marca de truncado por flujo. Evidencia en
  `forja/mission/process.py:57`, `forja/mission/process_windows.py:207,257` y
  `tests/test_mission_process.py:28,131,139` sobre la base indicada.
- [HECHO] C3.2 asigna el proceso al Job Object al crearlo y comprueba su pertenencia
  antes de reanudarlo. El guardián detecta la terminación del runner mediante un handle
  de sincronización, termina el árbol y acredita que el job está vacío. El test de caída
  posterior a la creación recuperó un intento real de C2 en SQLite y observó los handles
  del hijo y el nieto señalados. Evidencia en `forja/mission/process_windows.py:207,247,280`,
  `tests/test_mission_process.py:148,162,200,229,248,269` y
  `forja/mission/store.py:405` en la base indicada.
- [HECHO] OpenSpec registra C3.1 y C3.2 completadas y el cambio en 6/23 tareas.
  `openspec/changes/unificacion-dwforge-1112/tasks.md:43–44` sobre la base indicada.

## Pruebas ejecutadas y resultado

- [HECHO] `python -X utf8 -m unittest -v tests.test_mission_process` pasó 13/13.
  Método `windows-job-atomic-v1`, Windows 10.0.26200 y Python 3.14.0. El control de
  anidación agotó el límite de procesos del Job padre y Windows rechazó la creación.
  La consulta denegada inyectó `ERROR_ACCESS_DENIED` en la llamada Win32 y dejó el
  recibo sin prueba de fin.
- [HECHO] `python -X utf8 -m unittest discover -s tests -t .` ejecutó 118 pruebas,
  con 3 errores en los dos casos de sandbox ya registrados en la base de C3
  (`test_silent_process_times_out` tuvo un error adicional de limpieza y
  `test_version_timeout_kills_grandchild_through_shim` agotó el plazo). Hubo 3
  omisiones por permisos de enlaces. La ejecución complementaria con
  `python -X utf8 -` y `unittest.defaultTestLoader.discover("tests", top_level_dir=".")`
  excluyó únicamente esos dos casos y terminó con 116 pruebas y 3 omisiones, sin errores.
- [HECHO] `openspec.cmd validate --all --strict` validó 4/4 elementos con OpenSpec 2.2.0.
  `git diff --check` pasó.

## Decisiones técnicas tomadas y por qué

- [HECHO] Se mantuvo la asignación atómica de `design.md:227–237` en `08e9d2c`.
  La creación suspendida dentro del job permite volver a comprobar el estado del runner
  antes de habilitar código del ejecutable. El handle del job queda en el guardián y la
  lista explícita de handles del hijo solo incluye sus tres canales estándar.
- [HECHO] El recibo privado, de formato versionado e identidad única, se persiste en C2
  antes de consumir el permiso. El guardián lo marca como armado antes de comprobar que
  el runner sigue vivo y como cerrado al probar el fin del árbol o acreditar que no hubo
  creación. Se usa un job sin nombre cuyo propietario es el guardián. El recibo acredita
  el cierre después de la caída sin depender de un PID o de la desaparición de un nombre
  del kernel.
- [PROPUESTA] C5 puede usar `prepare_command` con entrada por stdin. C6 debe llamar a
  `qualify` antes de reclamar, preparar un recibo por intento en el directorio privado,
  registrar su ruta absoluta con C2 antes de `consume()` y pasar `prove_end` a
  `MissionRun.recover`. `shell.prepare` usa las rutas canónicas persistidas por C1.

## Dudas / riesgos / desviaciones respecto al brief

- [NO VERIFICADO] La cualificación cubre la combinación de Windows y Python indicada.
  Las demás plataformas quedan bloqueadas hasta cualificar su supervisor. La prueba
  operativa por entorno comprueba creación y fin de un proceso sintético. Las pruebas
  de caída y descendientes se ejecutan en el módulo de C3.
- [INFERENCIA] Si también muere el guardián, el cierre de su handle solicita el fin
  del job. Un recibo armado queda incierto si falta la confirmación posterior. El
  callback se usa con el runner anterior excluido o tras cerrar el intento. El directorio
  de recibos debe ser privado y conservarse mientras se necesite conciliar intentos.
  Se mantiene el supuesto del diseño de que el plan shell es código local de confianza.
- [HECHO] La comprobación de cuota inicial usó `bin\forja.cmd quota status` en modo
  predeterminado. Consultó `/usage` y falló con `WinError 5` al guardar la caché en el
  sandbox. La repetición con `bin\forja.cmd quota status --offline` salió correctamente
  sin consultar proveedores. Los resultados de cuenta quedan fuera de la entrega.
  `forja/quota/service.py:114–134` en la base indicada.

## Requiere decisión de Dirección

Ninguna.

## Mensaje de commit propuesto

Un commit lógico en [COMMIT-C3.txt](COMMIT-C3.txt), con Context, Changes, Validation y Notes.

## Siguiente paso

Claude ejecuta la suite completa fuera del sandbox y materializa el commit. C5 y C6 usan
el supervisor y el recibo de C3 a través de los contratos descritos.
