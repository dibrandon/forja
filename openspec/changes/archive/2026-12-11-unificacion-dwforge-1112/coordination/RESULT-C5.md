# Resultado C5

Estado: COMPLETADO
Base SHA: `8132c5b48791652de969965ec6f6b945318a1eb4` (`feat/unificacion-dwforge`)

## Archivos creados o modificados

- `forja/mission/quota.py`
- `forja/mission/codex.py`
- `tests/test_mission_quota.py`
- `tests/test_mission_codex.py`
- `tests/fixtures/mission_codex.py`
- `openspec/changes/unificacion-dwforge-1112/tasks.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/RESULT-C5.md`
- `openspec/changes/unificacion-dwforge-1112/coordination/COMMIT-C5.txt`

## Qué se hizo

- [HECHO] `quota.admit` consulta solo el proveedor solicitado y aplica `model.check`
  con la reserva protegida. Devuelve veredictos 0, 1 o 2, el motivo y la observación
  apta para SQLite e informe. Comprueba frescura por ventana, reinicios vencidos y
  mínimos de misión. Conserva fuente, fechas, porcentaje restante y duración.
  `forja/mission/quota.py:109`, `forja/mission/quota.py:151`.
- [HECHO] `codex.qualify` comprueba el binario nativo declarado mediante versión,
  sintaxis exacta de `exec --help` y estado de `multi_agent` con el ajuste aplicado.
  `codex.prepare` exige cuota favorable de Codex y cualificación vigente. Prepara
  el argv del diseño y el encargo UTF-8 por stdin, con el handoff en un bloque JSON.
  `forja/mission/codex.py:28`, `forja/mission/codex.py:63`, `forja/mission/codex.py:85`.
- [HECHO] `codex.parse_usage` interpreta los eventos completos `turn.completed`
  del stdout acotado y conserva procedencia, versión y unidad. Un contador ausente
  o inválido queda en `null`. Conserva el cero observado y descarta la caché si supera
  la entrada. `forja/mission/codex.py:136`.
- [HECHO] OpenSpec confirma 5.1 y 5.2 completadas y un avance global de 10/23.
  Referencias del diseño sobre la base indicada en `design.md:251` y `design.md:265`.
  Marcado local en `tasks.md:69` y `tasks.md:70`.

## Pruebas ejecutadas y resultado

| Comando | Resultado observado |
| --- | --- |
| `python -X utf8 -m unittest tests.test_mission_quota tests.test_mission_codex` | 17/17 en verde. Incluye argv/stdin con el binario simulado y captura truncada de ambos flujos a través del supervisor Windows. |
| `codex.qualify(config, scope)` desde `python -X utf8 -` y sondas directas al `codex.exe` de la instalación npm | `codex-cli 0.166.0`, ayuda del argv exacto con `-m gpt-6.2-sol -c model_reasoning_effort=high` y `-c features.multi_agent=false features list` confirmó `false`. Las sondas terminaron sin inferencia. |
| `python -X utf8 -m unittest discover -s tests -t .` | Base 132 y entrega 149 pruebas. Ambas registraron tres errores en los mismos dos casos preexistentes y cinco omisiones. Los casos fueron `test_silent_process_times_out` (timeout y limpieza) y `test_version_timeout_kills_grandchild_through_shim` (timeout). |
| `python -X utf8 -` con `unittest.defaultTestLoader.discover("tests", top_level_dir=".")` y exclusión de esos dos métodos | 147 pruebas, 142 aprobadas y 5 omitidas. |
| `openspec.cmd validate --all --strict` | 4 aprobados, 0 errores. |
| `openspec.cmd instructions apply --change unificacion-dwforge-1112 --json` | 10/23 completadas, 5.1 y 5.2 marcadas. |
| `git diff --check` | En verde. |
| `bin\forja.cmd quota status` y `bin\forja.cmd quota status --offline` | La consulta inicial falló al actualizar la caché con WinError 5. La consulta en modo desconectado devolvió una observación local de Codex. |

## Decisiones técnicas y supuestos

- [HECHO] La política JSON se agrupa por proveedor. `stale_after_minutes` solo puede
  endurecer la caducidad de Quota Monitor. `min_remaining_by_window` usa IDs canónicos
  y `min_remaining_by_duration` usa claves JSON en minutos. Se admite `weekly` como
  abreviatura de `"10080"` por el fixture de C1 (`tests/test_mission_db.py:41`, base
  `8132c5b`). Se aplica el criterio más exigente si coinciden. El mínimo semanal
  del 30 % de esta misión se puede expresar como `{"codex":{"weekly":30}}`.
- [HECHO] El proyecto cualifica la versión 0.166.0 y vincula la cualificación a la
  ruta e identidad del archivo. Cada versión futura requiere comprobar su contrato.
  Se usaron `-a never`, `workspace-write`, cwd explícito y el ajuste explícito de
  multiagente. Las sondas locales validan la sintaxis y el ajuste de la versión
  instalada. [Referencia CLI de OpenAI](https://developers.openai.com/codex/cli/reference)
- [HECHO] El parser usa la forma pública del evento de fin, con los contadores
  independientes y la entrada cacheada como parte de la entrada total.
  [Modo no interactivo de Codex](https://developers.openai.com/codex/noninteractive)
- [INFERENCIA] El ejecutable y el brief del plan son entradas locales aprobadas por
  el operador. C6 verifica el handoff y la concesión, y reevalúa la cuota inmediatamente
  antes del claim. El supervisor de C3 limita cada flujo a 1 MiB por defecto
  (`forja/mission/process.py:16`, base `8132c5b`).

## Dudas, riesgos y desviaciones

- [HECHO] La suite completa mantiene los dos fallos de cierre de subprocesos
  anticipados en el brief. La validación fuera del sandbox queda para el integrador.
  `coordination/BRIEF-C-COMUN.md:24`, base `8132c5b`.
- [NO VERIFICADO] El servicio no se ejerció con una tarea real. La disponibilidad
  de una combinación modelo/esfuerzo y los contadores reales de una sesión quedan
  pendientes de V.2.
- [NO VERIFICADO] El claim, el permiso de un uso y la persistencia privada de las
  capturas por intento requieren la composición de C6.

## Requiere decisión de Dirección

Ninguna para C5.

## Mensaje de commit propuesto

`feat(mission): gate Codex runs on observed quota and CLI profile`. El mensaje completo
con Context, Changes, Validation y Notes se entrega en [COMMIT-C5.txt](COMMIT-C5.txt).

## Siguiente paso

Claude ejecuta la suite completa fuera del sandbox y materializa el commit de C5
si valida. C6 conecta `quota.admit`, `codex.qualify` y `codex.prepare` antes del claim,
y `process.execute` y `codex.parse_usage` con el cierre del intento.
