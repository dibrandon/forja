# Bloque V1P · V.1 y kits de ejecución para V.2 y E

Lee `coordination/BRIEF-C-COMUN.md` (sus reglas aplican) y las secciones 9 y 10 de `tasks.md`.

**Por qué este reparto:** dentro de tu sandbox no se puede lanzar Codex real (sin red y sin
escritura en `~/.codex`). Por eso V.2 y E los ejecutará el coordinador (Claude) **con el
runner nuevo de FORJA** (`bin/forja mission … run --allow-codex all`) desde su shell. Tú
entregas V.1 y unos kits que hagan esa ejecución trivial y reproducible.

## 1. V.1 (tarea 10.1)

`tests/test_mission_workflow.py` + `tests/fixtures/mission_validation.py`: los 16 puntos de la
orden §9 con adaptadores y cuota sintéticos, incluida la guardia «sin acceso a DW Forge» (la
prueba falla si algún módulo de `forja/` importa, lee o ejecuta rutas de
`central-agentes-lab`). Marca 10.1 `[x]`.

## 2. Kit V.2: `coordination/validation/v2_setup.py` + `coordination/validation/V2-RUNBOOK.md`

- `python -X utf8 v2_setup.py --out <dir privado>` crea, fuera de cualquier repo existente:
  - un Git temporal con el caso de investigación aislado de 10 (corpus sintético inspirado en
    I10G, con una decisión sustituida y una instrucción incrustada como dato);
  - `mission.json`, `tasks.json` y la base `mission.sqlite3` (ejecuta `init` y `add`) con:
    - 2 tareas Codex independientes en paralelo (`max_parallel` 2), con modelo `gpt-6.2-sol`,
      esfuerzo `medium`, timeout 180 s y un brief corto propio;
    - shell con un fallo inyectado que se recupera con un reintento;
    - shell lenta para la prueba de interrupción;
    - **una tarea manual de Claude** que depende de las Codex y valida su síntesis contra
      criterios congelados;
    - una verificación final shell;
  - imprime los comandos exactos.
- Presupuesto: como máximo 3 lanzamientos Codex reales.
- El runbook dice paso a paso:
  - qué ejecutar;
  - cómo provocar y comprobar la interrupción real: lanzar `run` en segundo plano, matar el
    runner mientras corre la tarea lenta y volver a `run`;
  - qué debe hacer Claude en la tarea manual y con qué `complete`;
  - cómo emitir `report`;
  - qué salida demuestra cada uno de los 16 puntos.
- Prueba el kit en tu sandbox **solo** con las tareas shell y manual. Las Codex quedan sin
  lanzar: es su estado esperado.

## 3. Kit E: `coordination/E-PROTOCOLO.md` + `coordination/validation/e_setup.py`

- Tarea 9.1:
  - congela el protocolo, el corpus (blobs de FORJA en un SHA fijo) y los dos brazos (A:
    lectura completa; B: handoff estructurado de FORJA);
  - `e_setup.py --out <dir privado>` genera una misión FORJA con 4 tareas Codex **en serie**
    (orden A, B, B, A), modelo y esfuerzo explícitos, timeout 180 s, sin reintentos, un
    directorio nuevo por sesión y salidas declaradas;
  - la rúbrica y las respuestas esperadas las escribe `e_setup.py` solo en el directorio
    privado, con su hash anotado en el protocolo; no van en el repo hasta después de puntuar.
- Documenta la limitación de que el sandbox de lectura no impide leer fuera del cwd.

## Entrega

`RESULT-V1P.md` y `COMMIT-V1P.txt` (formato de BRIEF-C-COMUN).
