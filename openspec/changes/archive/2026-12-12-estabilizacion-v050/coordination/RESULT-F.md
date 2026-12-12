# Resultado F

**Estado: COMPLETADO** para la preparación de la candidata, con aceptación técnica
pendiente.

**Base SHA del encargo:** `31efd084ac1e4535f814c4f5b96b59c027c545b7`.
**HEAD de trabajo:** `afd6cc903964e6abad855627f1b88a88e9059986`, rama
`feat/estabilizacion-v050`.

## Archivos creados o modificados

- `forja/__init__.py`
- `CHANGELOG.md`
- `docs/ADOPTION.md`
- `docs/MISSIONS.md`
- `docs/RELEASE-v0.5.0-rc.1.md`
- `openspec/changes/estabilizacion-v050/coordination/RESULT-F.md`
- `openspec/changes/estabilizacion-v050/coordination/COMMIT-F.txt`

## Qué se hizo

- [HECHO] `0.5.0rc1` se declara una sola vez. La CLI y el identificador de cliente
  de Quota Monitor toman el mismo valor. Git confirma `0.3.0` en el tag `v0.3.0`,
  en `02993fc` y en `15fcfd6`. El changelog explica la diferencia con el nombre
  histórico de la candidata local. `forja/__init__.py:3`, `forja/cli.py:125`,
  `forja/quota/codex_appserver.py:143` y `CHANGELOG.md:3–27`.
- Se incorporaron instalación, actualización, apertura y continuación de ciclos,
  reconciliación por causa y rollback. [Adopción](../../../../docs/ADOPTION.md) ·
  [Misiones](../../../../docs/MISSIONS.md)
- La ficha de la candidata recoge la matriz A1/A2/B/C/D/CAP, el alcance de V.2 y
  el estado de E, las pruebas, las limitaciones y la deuda. El inventario de
  retirada reutiliza el detalle de CAP y actualiza la conclusión con los
  resultados posteriores de A1 y A2. [Ficha de la candidata](../../../../docs/RELEASE-v0.5.0-rc.1.md)
- [HECHO] Se verificó el SHA-256 de las tres referencias de integración del
  encargo, D, CAP y B-FIX. Coinciden con los hashes recibidos.

## Pruebas ejecutadas

| Comando | Resultado |
| --- | --- |
| `python -X utf8 -m unittest discover -s tests -t .` | [HECHO] 218 casos, 6 omitidos, 3 errores y salida 1. Dos casos reproducen los timeouts de subprocesos documentados en B-FIX. `test_silent_process_times_out` emitió `TimeoutExpired` y un segundo error al limpiar el directorio (`WinError 32`). `test_version_timeout_kills_grandchild_through_shim` emitió `TimeoutExpired`. Las omisiones corresponden a enlaces simbólicos, enlaces duros e inicialización de Git Bash. |
| `python -X utf8 -m unittest -v tests.test_mission_db tests.test_mission_evidence tests.test_mission_process tests.test_mission_report tests.test_mission_runner tests.test_a1_trace tests.test_a2_run` | [HECHO] 93 casos, 5 omitidos por permisos de enlaces, `OK`, salida 0. |
| `bin\forja.cmd --version`, `python -B -X utf8 bin/forja.py --version` y comprobación del import | [HECHO] Ambas CLI muestran `forja 0.5.0rc1`. `forja.__version__` coincide. |
| `bin\forja.cmd mission --help` y `bin\forja.cmd quota status --offline` | [HECHO] Ambas salieron 0. Cuotas desconocidas con estado temporal aislado. La prueba offline prescindió de procesos de los proveedores. |
| Git Bash `./bin/forja --version` | [HECHO] Git Bash falló al inicializarse en el sandbox con `0xC0000142`, antes de ejecutar el lanzador. |
| `openspec.cmd validate --all --strict` | [HECHO] OpenSpec 2.2.0, 6/6 válidos, salida 0. |
| `git rev-parse 'pre-estabilizacion-20261211^{commit}' 'pre-unificacion-20261211^{commit}'` | [HECHO] Tags comprobados en `15fcfd6` y `02993fc`, respectivamente. |
| `git diff --check` y comprobación con Python de enlaces y espacios | [HECHO] Diff sin errores de espacios, enlaces relativos nuevos resueltos y archivos nuevos con salto final. |

[HECHO] La suite del integrador de A2-RUN3, anterior a F, registró 218 casos,
3 omitidos y salida 0. [Evidencia](../evidence/INTEGRACION-A2-RUN3.txt) ·
[Antecedente del sandbox en B-FIX](RESULT-B-FIX.md#pruebas-ejecutadas)

## Decisiones técnicas

- La instalación y la actualización del ejecutable pertenecen a ADOPTION. La
  operación y el rollback quedan en MISSIONS. La ficha concentra la evidencia
  de esta candidata y enlaza el inventario detallado de CAP.
- La vuelta desde esta candidata usa el tag de estabilización, posterior a la
  integración del motor de misiones. El tag anterior a la unificación queda como
  segundo punto histórico para coordinación manual.

## Riesgos y desviaciones

- [NO VERIFICADO] Aislamiento de SO y E/S nativa de Codex en A1. Tampoco se ejercitó
  un rollback de la candidata sobre una misión operativa.
- La suite completa de F queda pendiente de ejecución fuera del sandbox sobre
  el SHA integrado. El árbol ya mostraba una entrada Git anidada con archivos sin
  seguimiento en `evidence/A2/a2-odsv3y8a/git` antes de F. Los cambios de F quedan
  disponibles para el integrador, sin stage ni commit.

## Dirección e integración

Dirección decide la publicación y la retirada de DW Forge. Q conserva la
aceptación técnica. El integrador revisa el diff de F, repite la suite fuera del
sandbox y materializa el [mensaje de commit propuesto](COMMIT-F.txt). No se
realizaron push, tag ni release.
