# FORJA v0.5.0 · versión estable

Primera versión estable y fin de la construcción fundacional (orden de Dirección del
12/12/2026, D-022–D-029). FORJA queda liberado para el trabajo real. Las mejoras futuras saldrán
de necesidades y defectos observados ([backlog](BACKLOG.md)). Python y la CLI declaran `0.5.0`.

## Matriz de capacidades

| Capacidad | Estado | Evidencia |
| --- | --- | --- |
| Quota Monitor (Claude `/usage`, Codex App Server) | Operativa | Uso continuo desde v0.2; admisión real en las misiones del 11 y 12/12 |
| Cola SQLite, dependencias, plazas, pausa, recuperación, evidencias e informes | Operativa | Matriz de 16 requisitos, 15 en ejecución real ([A1-CIERRE](../openspec/changes/archive/2026-12-12-cierre-fundacional/a1/MATRIZ-VALIDACION.md)) |
| Ejecutor Codex automático | Operativo | Misiones de estabilización (14 intentos) y de cierre |
| **Ejecutor Claude automático** (`claude -p`) | Operativo | E2E real: escritura, comando denegado, timeout con árbol cerrado sin huérfanos; suscripción verificada antes de cada lanzamiento |
| **Coordinación bidireccional y relevo** | Operativa | Relevo real: Codex en sandbox asumió la coordinación (CAS) y lanzó a Claude |
| **`drive`**: ciclos encadenados con espera de cuota | Operativo | Misiones a1 y e2e; pruebas unitarias de espera y parada |
| **Política de recursos por misión** | Operativa | Pruebas de reserva y prioridad; un bloqueo de cuota no detiene otras tareas |
| **ETA** en `status` y `report` | Operativa | Pruebas y misiones reales |
| Independencia de DW Forge | Verificada posteriormente | La traza posterior a la publicación registró cero accesos de FORJA a DW Forge con los tres ejecutores. La [auditoría de recuperación](../openspec/changes/archive/2026-12-12-cierre-fundacional/a1/AUDITORIA-RECUPERACION.md) documenta la intervención sobre las ACL. [A1-CIERRE](../openspec/changes/archive/2026-12-12-cierre-fundacional/a1/A1-CIERRE.md) |
| Adopción universal en proyectos | Operativa | Desde v0.3; sin pilotos (D-022) |

## Instalación y actualización

[ADOPTION, instalación y actualización](ADOPTION.md#instalación-y-actualización-del-ejecutable).
En resumen: `git clone https://github.com/dibrandon/forja.git`, `git checkout v0.5.0` y
`bin\forja.cmd --version` → `forja 0.5.0`. Para actualizar una instalación con misiones activas:
pausa y respalda cada base, cambia el lanzador y comprueba `status`. La primera escritura migra
la base a esquema v2 y deja una copia v1 junto a ella.

## Operación

[MISSIONS](MISSIONS.md): `init`, `add`, `run`, `drive`, `status` (con coordinador y ETA),
`coordinator`, `handoff`, `complete`, `resolve`, `cancel` y `report`. Las tareas de Claude usan
`executor: claude` y `run|drive --allow-claude`. Reglas de relevo: [COLLABORATION §2.1](COLLABORATION.md).

## Recuperación y rollback

- **Interrupción del runner:** el siguiente ciclo concilia los intentos huérfanos con el recibo
  del Job Object ([MISSIONS](MISSIONS.md#abrir-y-continuar-un-ciclo)).
- **Efecto incierto** (timeout no idempotente): `resolve` o `cancel` con evidencia de reconciliación.
- **Volver a la versión anterior:** [procedimiento](MISSIONS.md#pausa-y-vuelta-a-la-versión-estable).
  La candidata `v0.5.0-rc.1` es el commit `9684326`, antecesor de `v0.5.0` en `main`. Solo lee
  bases v1, así que se usa la copia que dejó la migración. En Git, `git revert -m 1` del merge
  de la misión de cierre.

## Pruebas en el SHA publicado

`python -X utf8 -m unittest discover -s tests -t .` fuera del sandbox: 235 pruebas, OK, 3
omitidas. Son las pruebas de enlaces simbólicos, que requieren un privilegio que la cuenta
estándar no tiene. `openspec validate --all --strict`: 10/10. El recuento exacto del SHA
publicado consta en el commit de la versión.

## Limitaciones conocidas

[BACKLOG, defectos y limitaciones](BACKLOG.md#defectos-y-limitaciones-conocidas-v050): guarda
de recursión por entorno (DEF-01), `write_root` no impuesto por el SO a los comandos de Claude
(DEF-02), sondas de cualificación fuera del Job (DEF-03), plazo de `drive` entre ciclos (DEF-04),
reserva sin contabilizar intentos en curso (DEF-05), ETA con plazas intercambiables (DEF-06),
sandbox de Codex (DEF-07, DEF-08). Al publicarse v0.5.0, DEF-09 seguía pendiente. Dirección
aceptó posteriormente la recuperación de A1 y el defecto se cerró en [v0.5.1](RELEASE-v0.5.1.md).

## Decisiones vigentes

[DECISIONS](DECISIONS.md), con la tabla de vigencia tras la orden final. D-009 queda sustituida
y D-013 y D-021 modificadas.
