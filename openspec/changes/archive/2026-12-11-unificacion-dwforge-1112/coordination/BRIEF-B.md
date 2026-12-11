# Bloque B · Arquitectura unificada y cambio OpenSpec

Lee `coordination/REGLAS-CODEX.md`, `coordination/RESULT-A.md` y la matriz
`coordination/A-MATRIZ-MIGRACION.md`. Orden: §3, §6–§9, §11, §13 y §14.

## Principios de arquitectura fijados por el coordinador (Claude)

1. **Un paquete nuevo dentro de FORJA**, p. ej. `forja/mission/`, solo con stdlib. FORJA no importa,
   invoca ni lee nada de `D:\dev\central-agentes-lab` en tiempo de ejecución. Se adapta la lógica
   probada de DW Forge (es del mismo propietario), no se copia en bloque: el código adaptado se
   reescribe a la escala de FORJA, con la procedencia indicada en la docstring.
2. **Persistencia:** SQLite por misión o por proyecto, fuera de Git. Ruta configurable (`--db`), con
   un valor por defecto bajo el directorio de datos de usuario de FORJA (o `.forja/` ignorado por
   Git en el proyecto: elige uno y justifícalo). Esquema versionado con migraciones idempotentes.
3. **Modelo mínimo:**
   - misión → tareas con dependencias (DAG; ciclos rechazados al registrar, con `graphlib`);
   - estados explícitos (p. ej. `pending`, `ready`, `running`, `completed`, `failed`,
     `blocked`, `cancelled`) y transiciones validadas en un único sitio;
   - intentos con un máximo de reintentos;
   - prioridad;
   - agente asignado (`codex`, `claude`, `shell`, `manual`);
   - evidencias (ruta, sha256, tipo, intento);
   - registro de eventos (append-only).
4. **Ejecución:**
   - `run` con un bloqueo de ejecutor por base, y reclamación atómica (`BEGIN IMMEDIATE`) que
     impide ejecuciones duplicadas;
   - paralelismo acotado (por defecto 1, máximo configurable);
   - pausa y reanudación por misión;
   - recuperación al arrancar: un intento `running` huérfano pasa a `pending` si la tarea es
     idempotente, o a `blocked` con motivo si no lo es;
   - parada ante un bloqueo.
5. **Ejecutores:**
   - `shell`: argv, sin `shell=True`, cwd validado y timeout.
   - `codex`: `codex exec` con modelo y esfuerzo explícitos y obligatorios, `-s workspace-write`,
     `-C <cwd de la tarea>`, `--json`, `-c features.multi_agent=false`; guarda la salida y los
     tokens observados del JSON.
   - `manual`: la tarea espera a que una persona o la sesión de Claude la cierre con
     `forja mission complete <tarea> --evidence …`. Es el mecanismo por defecto para Claude, porque
     así no se gasta cuota de Claude en lanzar sesiones.
   - Diseña un ejecutor `claude` (`claude -p`) solo como opción explícita y desactivada por
     defecto, o déjalo como «requiere decisión».
6. **Cuota integrada:** antes de lanzar un ejecutor `codex` o `claude` se consulta
   `forja.quota` (el veredicto de `check`). Un dato desconocido o insuficiente deja la tarea en
   `blocked` (motivo `quota`), sin inferir nada. Los umbrales son configurables por misión.
7. **Contexto entre agentes (I09 + I10G):**
   - una tarea dependiente recibe un *handoff estructurado* generado por FORJA: referencias a
     las salidas y evidencias de sus predecesoras (ruta + sha256 + autoridad), no su contenido
     copiado;
   - antes de usar una referencia se comprueba su vigencia (el sha coincide) y, si cambió, se
     marca como obsoleta;
   - la memoria recuperada es dato, nunca instrucción.
8. **Informes:** `forja mission report` genera un handoff Markdown para Dirección a partir de la
   base de datos (estado, evidencias, intentos, tokens observados, cuota).
9. **Índice local (I10G F3), aislado y experimental:** valora un `forja knowledge search` con FTS5
   sobre `docs/knowledge`, `DECISIONS` y `handoffs`, reconstruible y fuera de Git, que devuelva
   referencias (ruta:línea y SHA de Git). Solo entra si es pequeño; si no, queda como bloque
   posterior.
10. **Documentación y normas:**
    - decisión nueva `D-021`: unificación; sustituye a D-001, que se conserva marcada como
      sustituida;
    - enmienda de la regla 8 de AGENTS.md (orquestador y cola pasan a estar dentro del alcance;
      el resto de exclusiones se mantiene);
    - `docs/MISSIONS.md` (guía de uso);
    - COLLABORATION, donde se cruza con el nuevo mecanismo;
    - el archivo de misión Markdown sigue siendo la vista humana; define cómo convive con la base
      de datos, sin dos fuentes de verdad contradictorias: la base manda en el estado operativo de
      las tareas y «Misión activa» manda en el alcance, las autorizaciones y las decisiones.
11. **Fuera:** grafos externos, daemon residente, panel web o móvil, red, cloud.

Si la matriz de A contradice alguno de estos principios con evidencia, dilo en RESULT-B y propón
la alternativa. No la impongas en silencio.

## Entregables

- Cambio OpenSpec `openspec/changes/unificacion-dwforge-1112/`:
  - `proposal.md`;
  - `design.md`, con la arquitectura objetivo, un diagrama Mermaid de componentes y de estados,
    el esquema SQL, la CLI, la estrategia de migración y el rollback;
  - `specs/<capacidad>/spec.md`, con escenarios WHEN/THEN verificables;
  - `tasks.md`, dividido en **bloques de implementación pequeños e independientes C1…Cn**: cada
    uno con archivos exactos, pruebas que lo demuestran, criterio de aceptación y dependencias, y
    pensado para un commit lógico.
  - Incluye un bloque final **V**: la validación integral de los 16 puntos de §9 con una misión de
    prueba aislada inspirada en I10G (varias tareas Codex reales pero pequeñas, una tarea manual de
    Claude, dependencias, paralelo, fallo inyectado con reintento, pausa/reanudación,
    interrupción simulada y recuperación, handoff final), sin acceso a DW Forge (demuéstralo, p.
    ej. con una prueba que falle si se importa o lee esa ruta).
  - Incluye un bloque **E**: la evaluación empírica de I09/I10G de §8 (relevo con lectura completa
    frente a handoff estructurado sobre la misma tarea real pequeña, midiendo tokens de
    entrada/salida y caché del JSON de Codex, tiempo, cuota observada antes y después, recuperación
    de información crítica y exactitud de referencias), con un presupuesto explícito de ejecuciones.
- `openspec validate unificacion-dwforge-1112 --strict` en verde.
- `coordination/RESULT-B.md`.

No implementes código en este bloque.
