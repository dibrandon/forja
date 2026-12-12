# RESULT-FIX-ADOPT · Correcciones de la revisión en `forja adopt`

**Misión** `ingenieria-unificada` · **Tarea** `FIX-ADOPT` · **Ejecutor** Claude Code

Archivos modificados: `forja/adopt.py`, `tests/test_adopt.py` y `tests/test_adopt_openspec_real.py`.
No he tocado `forja/change/`, `forja/mission/`, `docs/`, `templates/` ni otros archivos. No he hecho
operaciones Git de escritura.

## Correcciones por hallazgo

| Hallazgo | Corrección | Pruebas |
| --- | --- | --- |
| 6 · Destinos ignorados | `Planner.write` comprueba con `git check-ignore` cada ruta que va a crear o modificar. Si está ignorada, registra un conflicto bloqueante `ruta-ignorada` y no la planifica. Antes, ese caso era un conflicto no bloqueante o un aviso. Si hay que ejecutar `init`, `build` prevalida también `INIT_OUTPUTS` (`openspec/config.yaml`, `openspec/specs/.gitkeep`, `openspec/changes/archive/.gitkeep`, según A0). `check_preserved` comprueba que cada bloque que se va a sustituir y tiene copia preservada aparece en la sección de preservados del `docs/FORJA.md` final. Si no aparece, registra un conflicto bloqueante `preservacion` y la sustitución no se aplica. Con un conflicto bloqueante, `--apply` no escribe nada ni ejecuta `init`. | `test_destinos_ignorados_son_bloqueantes_y_no_se_escribe_nada` cubre cuatro subcasos: `docs/FORJA.md` ignorado que existe con un bloque `agents` que preservar (da `ruta-ignorada` y `preservacion`), `docs/FORJA.md` ignorado que hay que crear, `openspec/changes/` ignorado (estructura de `init`) y `.claude/` ignorado. En el diagnóstico y con `--apply` el código es 2, `aplicado` es falso, la instantánea del sistema de archivos queda igual (incluidos los archivos ignorados), `init` no se ejecuta y `git status` queda limpio. `test_sustitucion_sin_copia_preservada_no_se_aplica` fuerza que la copia no se escriba y comprueba que aparece `preservacion` bloqueante y que no se escribe nada. |
| 7 · `mision-activa` intacto | `_heading` ignora tanto las cercas de código como los intervalos de cualquier bloque `forja:start … forja:end`. Afecta a la búsqueda del título `# ` para insertar el bloque `version` y a la del `## Historial`. Tras planificar, `check_mision_activa` compara byte a byte los bloques `mision-activa` de cada archivo que existía y se va a escribir o eliminar, con su contenido antes y después del plan. Si alguno difiere, lanza `AdoptError` y el código es 3, sin escrituras. | `test_mision_activa_en_forja_md_queda_intacta` usa un `docs/FORJA.md` cuyo bloque `mision-activa` empieza con `# Misión activa` y contiene `## Historial` con una tabla. Tras `--apply`, el bloque sigue idéntico al principio del archivo. El bloque `version` queda tras `# FORJA en Demo` y el historial de FORJA se crea fuera del bloque. La repetición da `al-dia`. `test_plan_que_alteraria_mision_activa_se_detiene_con_3` sustituye `_heading` por la búsqueda anterior, que no excluía los bloques. Con ella, el diagnóstico y `--apply` dan 3 con «bloque mision-activa de docs/FORJA.md» y sin escrituras. |
| 15 · Repetición de `--apply` | `check_preconditions` ya no exige el árbol limpio. Ahora `run_adopt` llama a `check_clean` después de planificar y solo si el plan tiene acciones. Con el árbol sucio y sin acciones, `--apply` se comporta como el diagnóstico: 0 («al día») sin escribir, o 2 si quedan conflictos. | `test_nuevo_diagnostico_aplicacion_e_idempotencia`: la segunda `--apply` antes del commit da `(0, "al-dia", [], aplicado=False)`, sin error, con la instantánea igual y sin llamadas a OpenSpec. `test_repeticion_de_apply_con_arbol_sucio_exige_limpio_solo_si_hay_acciones`: con un cambio propio sin confirmar y sin acciones da 0 («al día») sin escribir. Si se borra la skill `forja`, hay una acción pendiente y da 3 con «árbol limpio», sin escrituras. `test_arbol_sucio_devuelve_3_sin_escribir` sigue pasando. |
| 9 · Revalidación al aplicar | `Project` guarda la primera lectura en disco de cada ruta. El plan registra en `originals` los bytes leídos al planificar (o su ausencia) para cada ruta de `writes` y `deletes`. `execute` hace primero una pasada completa: si algo cambió, se detiene sin haber escrito nada. Después, justo antes de cada escritura atómica y de cada eliminación, `_revalidate` vuelve a comparar los bytes, que el archivo sigue siendo regular y que la ruta es segura. Tras `init`, la base de las rutas bajo `openspec/` pasa a ser lo que `init` acaba de generar. Si hay una discrepancia, `ConcurrentChange` (código 3) detiene la aplicación sin seguir escribiendo. Informa qué se había aplicado ya, o que no se había escrito nada, e indica recuperar con `git restore` y `git clean`. | `test_cambio_entre_plan_y_aplicacion_detiene_sin_escribir` edita una skill que se iba a retirar después del plan y de la comprobación de árbol limpio. Resultado: 3, «Aún no se había escrito nada», «git restore», y solo cambia en el árbol la edición concurrente. `test_cambio_durante_la_aplicacion_detiene_las_escrituras_restantes` edita `docs/FORJA.md` tras la primera escritura. Resultado: 3, «Ya se habían aplicado: .claude/skills/forja/SKILL.md…», la edición concurrente se conserva, `docs/FORJA.md` no se escribe y no se elimina ninguna skill. |
| 2 · Sin escrituras globales | El adaptador corregido aísla OpenSpec en el área de FORJA. En `adopt.py` solo cambia el docstring, que ahora declara esa área. | `test_real_sin_escrituras_fuera_del_proyecto_salvo_area_aislada` es opcional y requiere `FORJA_ADOPT_REAL_OPENSPEC=1`. Resuelve el runtime real y después redirige `LOCALAPPDATA`, `APPDATA`, `HOME`, `USERPROFILE`, `TEMP` y `TMP` a temporales, y `tempfile.tempdir` a ese `TEMP`. Quita `FORJA_HOME` y `XDG_*`. Ejecuta una adopción `nuevo` (código 0) y una `openspec` con una skill `openspec*` propia (código 2, con el conflicto que demuestra que la referencia se generó). Compara archivos y carpetas del área de prueba, salvo los proyectos: el único cambio está dentro de `forja_home()/openspec/xdg` o es una carpeta antecesora creada para él. El `TEMP` simulado queda vacío y el registro aislado `projects.json` contiene el proyecto `nuevo`. **Control negativo** en la misma prueba: sin `_isolated_env`, el mismo detector ve un `projects.json` escrito fuera del área aislada. |

### Cambios de interfaz

- `check_preconditions(path, *, allow_protected)` ya no recibe `apply`. La limpieza del árbol está
  en `check_clean(root)`. Solo `forja/adopt.py` las usa.
- Un archivo nuevo en una ruta ignorada ya no produce el aviso «queda en una ruta ignorada por
  Git». Ahora es un conflicto bloqueante.
- Nuevos tipos de conflicto en el JSON: `preservacion` y `ruta-ignorada`, este último ahora con
  `bloqueante: true`.

## Resultados literales

Pruebas de adopción (`python -X utf8 -m unittest tests.test_adopt`):

```text
........................
----------------------------------------------------------------------
Ran 24 tests in 54.601s

OK
```

Pruebas opcionales
(`FORJA_ADOPT_REAL_OPENSPEC=1 python -X utf8 -m unittest -v tests.test_adopt_openspec_real`):

```text
test_real_nuevo_init_tools_none (tests.test_adopt_openspec_real.AdoptRealOpenSpecTest.test_real_nuevo_init_tools_none) ... ok
test_real_sin_escrituras_fuera_del_proyecto_salvo_area_aislada (tests.test_adopt_openspec_real.AdoptRealOpenSpecTest.test_real_sin_escrituras_fuera_del_proyecto_salvo_area_aislada) ... ok
test_real_skills_de_este_repositorio_se_retiran (tests.test_adopt_openspec_real.AdoptRealOpenSpecTest.test_real_skills_de_este_repositorio_se_retiran) ... skipped 'este repositorio ya no tiene skills de OpenSpec'

----------------------------------------------------------------------
Ran 3 tests in 16.037s

OK (skipped=1)
```

Suite completa (`python -X utf8 -m unittest discover -s tests -t .`), código 0:

```text
.........................................sss..............................s.............................................................................................................s........s............s.................................................................................................
----------------------------------------------------------------------
Ran 304 tests in 135.526s

OK (skipped=7)
```

Suite completa con `FORJA_ADOPT_REAL_OPENSPEC=1`, código 0:

```text
...........................................s..............................s.............................................................................................................s........s............s.................................................................................................
----------------------------------------------------------------------
Ran 304 tests in 156.859s

OK (skipped=5)
```

En esta ejecución no aparecieron los tres errores de cuota que registró `RESULT-FIX-CHANGE`
(`test_silent_process_times_out` y `test_version_timeout_kills_grandchild_through_shim`).

## No comprobado y límites

- **Ventana residual (hallazgo 9).** Entre la última comparación y el `os.replace` o `unlink`
  todavía cabe una escritura ajena. No hay un bloqueo de proyecto. La identidad se comprueba como
  «archivo regular y no enlace», sin comparar el inodo ni el identificador de archivo.
- **`test_real_skills_de_este_repositorio_se_retiran` quedó omitida**, porque este repositorio ya
  no tiene skills de OpenSpec que copiar. La retirada contra la referencia real solo está cubierta
  de forma indirecta: la prueba nueva genera la referencia real y la compara con una skill propia.
- **Alcance de la prueba de escrituras globales.** Observa los directorios de usuario derivados de
  las variables redirigidas y el `TEMP` de Python. No observa rutas absolutas que no dependan de
  ellas (por ejemplo, `%ProgramData%` o el registro de Windows). Solo se ejecutó en Windows, con
  el OpenSpec 2.2.0 instalado. En esta sesión no comprobé la versión de Node, y no la he probado
  en Linux ni en macOS.
- **Documentación y spec fuera de mi alcance.** Hay que actualizar `docs/ADOPTION.md`
  (líneas 172–174 y 260–266 citadas en el hallazgo 6) y el delta `specs/forja-adoption/spec.md`
  (líneas 54–64, rutas ignoradas y segunda `--apply`). También hay que actualizar las decisiones 6
  y 14 de `RESULT-IMPL-ADOPT.md`: las rutas ignoradas ahora bloquean y el árbol limpio solo se
  exige con acciones.
- **Kit E2E.** No volví a ejecutar `validation/e2e_v060.py`. El recorrido 1 de `VAL-E2E`
  (segunda aplicación inmediata) debería pasar ahora, pero queda sin comprobar.
- **Permisos denegados.** El entorno denegó dos órdenes compuestas: un listado inicial con
  `ls`/`wc` y `git diff --stat` seguido de `pyflakes`. No pude pasar un analizador estático. Lo
  suplí leyendo los archivos y con las ejecuciones anteriores.
- No comprobé, con el código anterior a esta tarea, que cada prueba nueva falla. Lo cubren en
  parte la prueba que reproduce la búsqueda de títulos antigua (hallazgo 7) y el control negativo
  de la prueba real (hallazgo 2).
