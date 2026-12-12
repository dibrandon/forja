# Destino de las capacidades de DW Forge

[HECHO] D-021 y la [orden de Dirección §§6 y 16](../ORDEN-DIRECCION.md) fijan FORJA como sistema único y aplazan las ampliaciones. Las 47 capacidades se identifican por línea de la [matriz original](../../archive/2026-12-11-unificacion-dwforge-1112/coordination/A-MATRIZ-MIGRACION.md), contrastada con [CAP](../../archive/2026-12-12-estabilizacion-v050/research/CAP/CAPACIDADES.md).

[INFERENCIA] Cada fila asigna un destino operativo. «Migrada» indica que el mecanismo tiene implementación en FORJA, «integrada» que forma parte de su flujo y «sustituida» que la necesidad se cubre por otro mecanismo. La preservación de la evidencia de retirada se rige por el [procedimiento](PROCEDIMIENTO-RETIRADA.md).

- [HECHO] Referencias FORJA a la base C2. MIS = [Misiones](../../../../docs/MISSIONS.md), COL = [Colaboración](../../../../docs/COLLABORATION.md), D-021 = [Decisiones](../../../../docs/DECISIONS.md), mission-execution y mission-handoff = [ejecución](../../../specs/mission-execution/spec.md) y [handoff](../../../specs/mission-handoff/spec.md).

| M | Capacidad | Destino | Motivo y referencia FORJA |
| --- | --- | --- | --- |
| 9 | Cola persistente de tareas | Migrada | [INFERENCIA] SQLite por misión y órdenes de alta y consulta. MIS, mission-execution. |
| 10 | Dependencias entre tareas | Migrada | [INFERENCIA] El alta rechaza ciclos y las precedencias gobiernan la admisión. MIS, mission-execution. |
| 11 | Ejecución secuencial | Migrada | [INFERENCIA] El ciclo finito drena tareas elegibles con un slot por defecto. MIS. |
| 12 | Paralelismo controlado | Integrada | [INFERENCIA] El motor limita los slots y exige raíces de escritura disjuntas. MIS, mission-execution. |
| 13 | Estados persistentes de trabajo e intento | Migrada | [INFERENCIA] SQLite conserva los estados y distingue tarea e intento. MIS, mission-execution. |
| 14 | Estado de misión y reservas | Integrada | [INFERENCIA] «Misión activa» conserva autoridad y reservas, y SQLite registra ejecución. D-021, COL. |
| 15 | Reintentos limitados | Migrada | [INFERENCIA] El plan fija el límite y la idempotencia por tarea. MIS, mission-execution. |
| 16 | Recuperación tras interrupción | Migrada | [INFERENCIA] El motor distingue final confirmado y efectos inciertos. MIS, mission-execution. |
| 17 | Gestión de bloqueos técnicos | Migrada | [INFERENCIA] Estado con causa y reevaluación por el operador. MIS. |
| 18 | Pausa y reanudación | Migrada | [INFERENCIA] El motor conserva la pausa y exige un nuevo ciclo para admitir trabajo. MIS. |
| 19 | Priorización y desempate | Migrada | [INFERENCIA] Prioridad explícita y orden de alta estable en empate. MIS. |
| 20 | Prevención de ejecuciones duplicadas | Migrada | [INFERENCIA] Lock de misión e identidad de intento protegen el reclamo y el cierre. mission-execution. |
| 21 | Aislamiento de admisión y selección | Integrada | [INFERENCIA] Una base por misión y concesiones por tarea acotan el alcance. D-021, MIS. |
| 22 | Inspección y resolución humana | Sustituida | [INFERENCIA] Consulta de solo lectura y resolución con causa registrada. MIS. |
| 28 | Control de cuota de cuenta | Sustituida | [INFERENCIA] Quota Monitor consulta fuentes de cuenta y aplica frescura y reservas. docs/QUOTA-MONITOR.md. |
| 29 | Integración de cuota en la admisión | Integrada | [INFERENCIA] El motor usa el veredicto fresco antes del inicio Codex. MIS. |
| 30 | Presupuesto local y métricas por intento | Trasladada al backlog de FORJA | [INFERENCIA] La contabilidad de recursos locales y telemetría ampliada esperan un perfil que las necesite. Orden §16, MIS. |
| 31 | Coordinación Claude–Codex | Integrada | [INFERENCIA] El handoff fija alcance, coordinador y relevos. COL, D-021. |
| 32 | Otros agentes y enrutado automático | Trasladada al backlog de FORJA | [INFERENCIA] La selección explícita cubre los perfiles operativos actuales. Orden §16, MIS. |
| 33 | Autorización de publicación | Integrada | [INFERENCIA] Dirección autoriza y el coordinador conserva evidencia y destino. COL, docs/GIT-WORKFLOW.md. |
| 34 | Delegación Codex autorizada por intento | Sustituida | [INFERENCIA] La concesión explícita se limita a tarea e intento dentro del ciclo. MIS. |
| 35 | Gestión de sesiones y relevos | Integrada | [INFERENCIA] «Misión activa» documenta continuidad y el informe queda ligado a la misión. COL, MIS. |
| 36 | Handoff tipificado y conciliación Git | Integrada | [INFERENCIA] Autoridad documental, SHA base e insumos con procedencia por tarea. COL, mission-handoff. |
| 37 | Memoria transversal y caducidad | Integrada | [INFERENCIA] La promoción de conocimiento conserva procedencia y vigencia. COL, docs/knowledge/README.md. |
| 38 | Búsqueda y reconstrucción de contexto | Trasladada al backlog de FORJA | [INFERENCIA] Referencias directas cubren el relevo actual y la búsqueda avanzada pasa a §16. Orden §§10, 16, mission-handoff. |
| 39 | Evidencia de ejecución | Integrada | [INFERENCIA] Eventos y entregables quedan referenciados al intento. MIS, mission-handoff. |
| 40 | Artefactos de entrada y salida | Integrada | [INFERENCIA] El ciclo comprueba procedencia e integridad de insumos declarados. MIS, mission-handoff. |
| 41 | Verificación independiente | Integrada | [INFERENCIA] Tarea verificadora y revisión cruzada cubren el control del productor. COL, MIS. |
| 42 | Informes Markdown del planificador | Sustituida | [INFERENCIA] El informe de misión reúne estados, referencias y eventos. MIS. |
| 48 | Puente legado de Ollama y get_codex_version | Descartada | [INFERENCIA] La demostración termina como vía operativa y FORJA ya diagnostica sus clientes. forja/cli.py, Orden §16. |
| 49 | Worker local Ollama/Qwen | Trasladada al backlog de FORJA | [INFERENCIA] Los ensayos del laboratorio quedan como evidencia para una futura cualificación. Orden §16. |
| 50 | Exclusión y admisión de recursos locales | Trasladada al backlog de FORJA | [INFERENCIA] El control GPU/RAM se evalúa junto con el primer worker local. Orden §16. |
| 51 | OpenCode como interfaz de administración | Sustituida | [INFERENCIA] El operador consulta y controla el ciclo desde la CLI de FORJA. MIS. |
| 52 | MCP de herramientas restringidas | Trasladada al backlog de FORJA | [INFERENCIA] Un catálogo nuevo depende de un adaptador local y sus permisos efectivos. Orden §16, MIS. |
| 53 | Jornada sellada Workday | Sustituida | [INFERENCIA] Una secuencia de tareas con dependencias cabe en un plan de ciclo finito. D-021, MIS. |
| 54 | Programación externa recurrente | Descartada | [INFERENCIA] Se retira el mecanismo legado y cada ciclo FORJA mantiene su propia autoridad. D-021, MIS. |
| 55 | Director Qwen y probes de lectura | Trasladada al backlog de FORJA | [INFERENCIA] El coordinador cubre la planificación de hoy y Dirección aplaza el Director avanzado. Orden §§10, 16, COL. |
| 56 | Panel móvil y PWA | Trasladada al backlog de FORJA | [INFERENCIA] La CLI cubre la operación disponible y el panel figura en §16. Orden §16, MIS. |
| 57 | Local Coder de funciones puras | Conservada como conocimiento | [INFERENCIA] El laboratorio de microtareas y su verificador sirven como evidencia de calibración. COL, MIS. |
| 58 | Local Git para microtareas | Sustituida | [INFERENCIA] La revisión sobre SHA y la integración autorizada cubren el flujo Git. docs/GIT-WORKFLOW.md, COL. |
| 59 | Project worker, catálogo y edición acotada | Trasladada al backlog de FORJA | [INFERENCIA] El adaptador pertenece al worker local y el laboratorio se conserva bajo custodia. Orden §16, COL. |
| 60 | Contención LPAC, Node y comprobaciones | Trasladada al backlog de FORJA | [INFERENCIA] La cualificación corresponde al entorno exacto del futuro worker local. Orden §16, MIS. |
| 61 | Integración del project worker e historial Git | Conservada como conocimiento | [INFERENCIA] Los pares SQLite/Git v1.3 conservan continuidad y regresiones del laboratorio. Procedimiento §§1–3, MIS. |
| 62 | Vista previa y verificación de diffs | Sustituida | [INFERENCIA] La revisión Git contra SHA base y las pruebas previas a integrar cubren el control. COL, docs/GIT-WORKFLOW.md. |
| 63 | Delegación a trabajador local con worktree y commit | Trasladada al backlog de FORJA | [INFERENCIA] El adaptador se aplaza con el worker local y su expediente fallido se archiva. Orden §16, COL. |
| 64 | Configuración de launcher y accesos | Sustituida | [INFERENCIA] La entrada operativa pasa a bin/forja.cmd y sus ciclos autorizados. bin/forja.cmd, MIS. |
| 65 | Runtime antiguo y recuperación | Conservada como conocimiento | [INFERENCIA] Un archivo verificable preserva estados, evidencias y procedencia históricos. Procedimiento §§1–3, 7, MIS. |

[INFERENCIA] Los grupos de CAP quedan cubiertos por sus filas originales: Director (55), worker local (49–50, 52, 60), panel (56), continuidad (35–38, 61, 65) y `task-toolkit` (59–61). Los expedientes históricos se custodian juntos cuando la evidencia depende de varias piezas.
