# Misión · Estabilización y v0.5.0-rc.1 (11/12/2026)

<!-- Archivo de misión que se actualiza en su sitio (handoffs/README.md). -->

<!-- forja:start mision-activa -->
## Misión activa

- **Misión:** estabilización, validación y preparación de v0.5.0-rc.1.
  - Origen: orden de Dirección del 11/12/2026, copia literal en
    `openspec/changes/estabilizacion-v050/coordination/ORDEN-DIRECCION.md`.
- **Objetivo:** cerrar la validación de la unificación (A); estabilizar el motor de misiones
  (B); evaluar el consumo de contexto (C); investigar la automatización de Claude, solo en
  lectura (D); ejecutar la primera misión operativa con FORJA (E: **esta misma misión**,
  ejecutada por el motor de FORJA); preparar v0.5.0-rc.1 (F); revisar las capacidades heredadas
  de DW Forge (§10).
- **Fuera de alcance:**
  - borrar o modificar DW Forge;
  - modificar RP2 o iniciar su Sprint 4;
  - cambiar la configuración global;
  - generar costes;
  - push, release o tag remoto;
  - activar `claude -p`;
  - FTS5, GraphRAG, LangGraph o Neo4j.
- **Autorización de publicación:** NO.
- **Cuota:**
  - Claude: reserva mínima del 3 % semanal (por política propia, no se abren tareas de Claude
    por debajo del 5 %).
  - Codex: reserva QA del 10 %, mínimo del 30 % semanal y del 15 % en la ventana de 5 h.
    Lo aplica el propio motor (`quota_policy`).
- **OpenSpec:** `estabilizacion-v050`.
- **Coordinador vigente:** Claude Code (Opus 5.5) desde el 11/12/2026 20:52.
- **Base:** `main` en `15fcfd6`. Rollback: tag `pre-estabilizacion-20261211`.
- **Topología:**
  - worktree `D:\dev\worktrees\forja-estabilizacion`, rama `feat/estabilizacion-v050`;
  - el motor **estable** (`D:\dev\forja`, `main`) opera la misión sobre el worktree, así que
    la versión en desarrollo no se ejecuta a sí misma;
  - base y registros privados en `D:\dev\forja-misiones\estabilizacion-v050\`
    (`mission.sqlite3`, `logs/driver.log`).
- **Operación:**
  - `bash D:/dev/forja-misiones/estabilizacion-v050/driver.sh` ejecuta ciclos
    `run --allow-codex all`;
  - si hay un bloqueo por cuota, espera y lo resuelve;
  - se detiene ante tareas manuales de Claude (P0, REV-B, Q) o ante bloqueos no recuperables;
  - una tarea shell `I-*` integra cada bloque: pruebas y OpenSpec fuera del sandbox, y commit.

### Bloques y reservas

Las reservas y el estado operativo de cada tarea están en la base de la misión
(`forja mission --db D:\dev\forja-misiones\estabilizacion-v050\mission.sqlite3 status estabilizacion-v050`).
Raíces de escritura:

- tareas de código: el worktree completo, en serie;
- investigación: `openspec/changes/estabilizacion-v050/research/<TAREA>/`, en paralelo hasta 2.

### Estado

- **Hecho:** preflight (11/12 20:51).
  - Git: `main` en `15fcfd6`, con 20 commits locales sin push.
  - RP2 en `615e188`, limpio. DW Forge en `088d77b`, limpio.
  - 193 pruebas OK. Las 3 omitidas requieren crear enlaces simbólicos, que Windows no permite
    sin modo desarrollador ni admin: es una limitación del entorno, no un defecto.
  - OpenSpec: 6/6 válidos.
  - Sin admin, así que no se pueden usar Procmon ni WPR.
- **Punto exacto de continuación:**
  - si el driver está parado, mirar `logs/driver.log` y el `status`;
  - las tareas manuales de Claude se cierran con `complete`;
  - después, relanzar `driver.sh`.
- **Cuota observada (20:51):** Claude 7 d 10 %, 5 h 82 %; Codex 7 d 59 %, 5 h 17 % (reinicio
  a las 21:54).
<!-- forja:end mision-activa -->

## Historial

- 11/12/2026 20:52 · Claude Code asume la coordinación; preflight; worktree y tag creados.
