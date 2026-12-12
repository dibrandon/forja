# MEAS · Medición del trabajo directo del coordinador (D6)

Trabajo directo del coordinador (Claude Code), 12/12/2026 15:08–15:11 según las marcas `date`
observadas antes y después. El motor v0.5.1 que ejecuta esta misión aún no tiene `start`, así
que el cierre de esta tarea en la cola queda sin duración medida (se dice, no se infiere).

## Cambios

- `forja mission start ID TASK`: registra el evento `manual_started` de una tarea manual lista;
  repetirlo devuelve el mismo inicio; rechaza tareas automáticas o no listas.
- `complete` usa ese inicio en el intento (`insert_attempt(..., started_at=…)`, solo para
  cierres manuales).
- `status` y `report` (vía `eta.lines`) añaden «Trabajo por clase»: motor, ejecutores
  automáticos, coordinador directo, intervención humana y espera de cuota; el JSON añade
  `work_by_class` y `unmeasured_direct_work`. El trabajo efectivo incluye ahora los intervalos
  manuales medidos.
- El ETA distingue «Trabajo directo del coordinador pendiente» (manual con agente `claude` o
  `codex`) de «Intervención humana pendiente» (agente `manual`).

## Validación

- `python -X utf8 -m unittest tests.test_mission_measure tests.test_mission_claude`: 24 OK.
- `python -X utf8 -m unittest discover -s tests -t . -p "test_mission_*.py"`: 163 OK, 3 omitidas
  (privilegio de enlaces simbólicos).

## Limitaciones

- El trabajo directo solo se mide si el coordinador ejecuta `start`; el tiempo previo a `start`
  (lectura, planificación) no se mide.
- La espera de cuota se mide desde cada bloqueo por cuota hasta el siguiente cambio de estado de
  la tarea; no incluye esperas de `drive` sin bloqueo registrado.
