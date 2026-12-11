# Bloques C1–C8 · Reglas comunes de implementación

Lee `coordination/REGLAS-CODEX.md`. Tu bloque está en `tasks.md` (sección C<n>); el diseño en
`design.md` y los deltas en `specs/`. Implementa **solo** tu bloque, sobre lo ya integrado
(`git log` del worktree): no rehagas bloques anteriores salvo un defecto bloqueante, que
documentas.

## Ajustes aprobados por el coordinador sobre `design.md`

1. **Contención Windows:** Job Object con `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`. Se permite la
   variante más sencilla `CREATE_SUSPENDED` → `AssignProcessToJobObject` → reanudar el hilo
   principal (`ResumeThread` u `NtResumeProcess`) en lugar de `STARTUPINFOEX` +
   `PROC_THREAD_ATTRIBUTE_JOB_LIST`. Elige la más simple que demuestre en pruebas que mata a los
   descendientes. En plataformas no Windows, `start_new_session` + `killpg`.
2. **`run --allow-codex all`:** concede un intento a cada tarea Codex declarada en el plan de la
   misión, solo para esa invocación. Se mantiene también `--allow-codex TAREA`.
3. **Simplicidad ante todo.** Si una exigencia del diseño obliga a añadir mucho código sin una
   prueba que la justifique, implementa la versión mínima verificable y anótalo en tu
   `RESULT-C<n>.md` como desviación.

## Reglas

- Solo biblioteca estándar. Ni una línea que importe, lea o ejecute `D:\dev\central-agentes-lab`.
- Añade pruebas en `tests/` (`unittest`, bases temporales). La suite completa debe pasar. En tu
  sandbox fallan dos casos preexistentes de cierre de subprocesos
  (`test_silent_process_times_out`, `test_version_timeout_kills_grandchild_through_shim`):
  no los toques y anótalo. Si tus pruebas nuevas de procesos tampoco pueden pasar en el sandbox
  por la misma causa, márcalas y explícalo: el integrador las ejecuta fuera del sandbox.
- Marca `[x]` las tareas de tu bloque en `tasks.md` cuando estén hechas y probadas.
- No edites `handoffs/` (la «Misión activa» la lleva Claude) ni los briefs.
- `openspec validate --all --strict` en verde.

## Entrega

1. `coordination/RESULT-C<n>.md` (formato de REGLAS-CODEX).
2. `coordination/COMMIT-C<n>.txt`: mensaje de commit en inglés con este formato exacto, sin
   trailers (los añade el integrador):

```text
<type>(<scope>): <subject in imperative, ≤ 72 chars>

Context:
<why>

Changes:
<what>

Validation:
<commands actually run and their result>

Notes:
<limits, deviations, pending>
```
