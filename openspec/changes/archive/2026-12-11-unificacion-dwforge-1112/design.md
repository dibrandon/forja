# Design

## Context

[HECHO] La CLI vigente registra `quota` y `statusline`. El comando `quota check` usa el informe
normalizado de un proveedor y el veredicto común. «Misión activa» rige el relevo y las reservas.
DW Forge aporta precedentes para claim exclusivo, historial de intentos y vínculo de insumos.
Bases de la auditoría: FORJA `02993fc` y DW Forge `088d77b`. [CLI](../../../forja/cli.py#L79) ·
[Colaboración](../../../docs/COLLABORATION.md#L44) · [Matriz de migración](coordination/A-MATRIZ-MIGRACION.md#L9)

## Goals / Non-Goals

- [PROPUESTA] Coordinar ejecución finita en una base local por misión, con aislamiento desde la
  selección y recuperación. Los manifiestos, los ejecutores y las pruebas funcionan con Python
  ≥ 3.11 y biblioteca estándar. Git se consulta en modo lectura para verificar procedencia.
- [PROPUESTA] Mantener el lanzamiento de modelos dentro de la autoridad explícita y de la cuota
  observada. El subsistema evita duplicar admisiones entre runners cooperantes. La ejecución
  repetible tras un efecto incierto requiere reconciliar ese efecto o declarar idempotencia.
- [PROPUESTA] Cubrir Windows como primer entorno de lanzamiento, incluidos PowerShell y Git Bash.
  La cola y la gestión manual son portables. Cada plataforma que ejecute procesos deberá poder
  confirmar el cierre del árbol antes de reintentar. El perímetro funcional está en la
  [propuesta](proposal.md).

## Decisions

### Componentes y autoridad

```mermaid
flowchart LR
    Operator["Coordinador u operador autorizado"] --> CLI["forja mission"]
    Active["Misión activa: alcance, autorizaciones, decisiones y reservas"] --> Operator
    CLI --> Store["SQLite: DAG, estados, intentos y eventos"]
    CLI --> Runner["Runner finito con lock por base"]
    Runner <--> Store
    Runner --> Quota["forja.quota: observación y check"]
    Runner --> Handoff["Referencias verificadas por SHA-256"]
    Handoff <--> Store
    Handoff --> Files["Evidencias en archivos del alcance"]
    Handoff --> Runner
    Runner --> Guard["Supervisor de procesos"]
    Guard --> Shell["Ejecutor shell"]
    Guard --> Codex["Ejecutor Codex"]
    Operator --> Manual["Tarea manual de Claude o persona"]
    Manual --> CLI
    Store --> Report["Vista Markdown derivada"]
    Report -. referencia .-> Active
```

FORJA conserva L0–L3 y las autoridades de D-019/D-020. La base manda en los estados operativos de
tareas e intentos. El coordinador mantiene «Misión activa» como fuente del alcance, las
autorizaciones, las decisiones, los bloques y las reservas. Cada tarea guarda el bloque y el SHA
aplicables. El estado operativo se consulta en SQLite o se enlaza a un informe fechado con
secuencia de eventos. Un resultado de ejecución, aun validado, no cambia el estado de aceptación
del bloque, las reservas ni la autorización de publicar. FORJA no interpreta texto de un
documento como permiso. La CLI requiere invocación por el operador en el alcance autorizado.

El paquete `forja/mission/` reescribirá en stdlib las ideas pertinentes de DW Forge. Las
docstrings de los módulos adaptados citarán repositorio, commit completo, archivo, líneas y
concepto. Precedentes principales: `job_store.py:34–82,354–389,404–557`,
`scheduler.py:22–102`, `collaboration_store.py:209–295` y
`codex_authorization.py:121–147` en `088d77b89808a763be3d874a330ff079ef1e2c00`. El
ejecutable, las configuraciones y las bases de DW Forge quedan fuera del camino de ejecución.
Se mantendrá un solo router de comandos en `forja/cli.py` con registro del subparser desde el
paquete nuevo.

### Base local y transición

Ruta predeterminada `<forja_home()>/missions/<id>/mission.sqlite3`, con `--db` para fijar
otra ruta local fuera de Git. Se reutiliza el directorio de datos de FORJA para evitar ficheros
de trabajo en el árbol versionado y colisiones entre worktrees. El ID es un identificador de
misión único en ese directorio. La base guarda la raíz canónica del proyecto y la del área
autorizada, la referencia al archivo de misión y su identidad. Rechaza un ID o alcance
incompatible, rutas UNC o unidades de red y rutas a través de enlaces o junctions que escapen
del ámbito. Se rechazan alias que eludan el lock, incluidos hard links a la base. El directorio
privado adyacente contiene el lock estable y sus capturas. No se elimina ni se reemplaza el
lock mientras un runner pueda estar activo. [Directorio existente](../../../forja/quota/config.py#L19)

Esquema inicial. `*_json` son objetos o listas validados y serializados por FORJA. Las horas
son UTC, `max_attempts` incluye el primer intento, `NULL` conserva la falta de observación.
`block_reason` contiene un código; los eventos contienen el detalle técnico.

```sql
CREATE TABLE mission (
    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
    id TEXT NOT NULL UNIQUE,
    project_root TEXT NOT NULL,
    scope_root TEXT NOT NULL,
    handoff_path TEXT NOT NULL,
    base_sha TEXT NOT NULL,
    max_parallel INTEGER NOT NULL CHECK (max_parallel BETWEEN 1 AND 8),
    quota_policy_json TEXT NOT NULL,
    paused INTEGER NOT NULL DEFAULT 0 CHECK (paused IN (0, 1))
);

CREATE TABLE task (
    seq INTEGER PRIMARY KEY,
    id TEXT NOT NULL UNIQUE,
    block_id TEXT NOT NULL,
    base_sha TEXT NOT NULL,
    agent TEXT NOT NULL CHECK (agent IN ('codex', 'claude', 'shell', 'manual')),
    executor TEXT NOT NULL CHECK (executor IN ('codex', 'shell', 'manual')),
    state TEXT NOT NULL CHECK (state IN
        ('pending', 'ready', 'running', 'completed', 'failed', 'blocked', 'cancelled')),
    priority INTEGER NOT NULL DEFAULT 0,
    idempotent INTEGER NOT NULL CHECK (idempotent IN (0, 1)),
    max_attempts INTEGER NOT NULL CHECK (max_attempts >= 1),
    config_json TEXT NOT NULL,
    block_reason TEXT,
    CHECK ((state = 'blocked') = (block_reason IS NOT NULL)),
    CHECK ((executor = 'codex' AND agent = 'codex')
        OR (executor = 'shell' AND agent = 'shell')
        OR (executor = 'manual' AND agent IN ('claude', 'manual')))
);

CREATE TABLE dependency (
    task_id TEXT NOT NULL REFERENCES task(id),
    prerequisite_id TEXT NOT NULL REFERENCES task(id),
    PRIMARY KEY (task_id, prerequisite_id),
    CHECK (task_id <> prerequisite_id)
);

CREATE TABLE attempt (
    id TEXT PRIMARY KEY NOT NULL,
    task_id TEXT NOT NULL REFERENCES task(id),
    number INTEGER NOT NULL CHECK (number >= 1),
    run_id TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('running', 'completed', 'failed', 'interrupted')),
    started_at TEXT NOT NULL,
    finished_at TEXT,
    exit_code INTEGER,
    reason TEXT,
    process_receipt TEXT,
    usage_json TEXT,
    quota_json TEXT,
    UNIQUE (task_id, number)
);
CREATE UNIQUE INDEX one_running_attempt ON attempt(task_id) WHERE state = 'running';
CREATE INDEX task_schedule ON task(state, priority DESC, seq);

CREATE TABLE evidence (
    id INTEGER PRIMARY KEY,
    attempt_id TEXT NOT NULL REFERENCES attempt(id),
    kind TEXT NOT NULL,
    path TEXT NOT NULL,
    sha256 TEXT NOT NULL CHECK (length(sha256) = 64),
    base_sha TEXT NOT NULL,
    authority TEXT NOT NULL,
    UNIQUE (attempt_id, kind, path)
);

CREATE TABLE attempt_input (
    attempt_id TEXT NOT NULL REFERENCES attempt(id),
    evidence_id INTEGER NOT NULL REFERENCES evidence(id),
    PRIMARY KEY (attempt_id, evidence_id)
);

CREATE TABLE event (
    seq INTEGER PRIMARY KEY,
    at TEXT NOT NULL,
    kind TEXT NOT NULL,
    task_id TEXT REFERENCES task(id),
    attempt_id TEXT REFERENCES attempt(id),
    data_json TEXT NOT NULL
);
CREATE TRIGGER event_no_update BEFORE UPDATE ON event
    BEGIN SELECT RAISE(ABORT, 'eventos append-only'); END;
CREATE TRIGGER event_no_delete BEFORE DELETE ON event
    BEGIN SELECT RAISE(ABORT, 'eventos append-only'); END;
```

`application_id` identifica el formato y `user_version` controla las migraciones. `init` crea
una base vacía o valida la coincidencia del inicializador al repetirlo. La apertura de escritura
examina el formato bajo `BEGIN IMMEDIATE`, aplica migraciones pendientes en orden y confirma
DDL, versión e identidad juntos. Repetir la apertura es idempotente. Una versión futura o un
SQLite ajeno se rechaza. Antes de migrar una versión antigua, respaldarla con la API `backup`
desde una conexión de lectura mientras el escritor conserva la exclusión y antes de cambiar
el esquema. Usar `foreign_keys=ON`, `recursive_triggers=ON`, espera acotada y journal local
de rollback.
`status`, `handoff` y `report` abren la base existente con `mode=ro` y requieren una versión
entendible. El DDL y los datos operativos se prueban con SQLite temporal, sin fixtures privados.

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> ready: dependencias completadas
    ready --> running: claim automático
    ready --> completed: cierre manual con evidencia
    ready --> blocked: cuota, referencia o precondición
    running --> completed: éxito y evidencias válidas
    running --> pending: reintento seguro con margen
    running --> failed: error terminal o intentos agotados
    running --> blocked: efecto o cierre incierto
    blocked --> pending: resolución humana registrada
    pending --> cancelled: cancelación autorizada
    ready --> cancelled: cancelación autorizada
    blocked --> cancelled: cancelación autorizada
```

Una sola función de transición valida precondiciones y actualiza intento, tarea, vínculos y
eventos en la misma transacción según la operación. `add` añade un lote JSON, con referencias a
tareas del lote o existentes. Se construye el grafo combinado y `graphlib.TopologicalSorter`
rechaza ciclos, dependencias inexistentes e IDs duplicados antes de confirmar. Las tareas
quedan inmutables tras el alta. Un requisito fallido o cancelado impide la admisión de sus
dependientes y figura con su causa en la vista. Una espera ordinaria de dependencias o de cierre
manual no es un bloqueo de misión.

### Ejecución, recuperación y cuota

1. `run` adquiere un bloqueo no bloqueante de SO sobre el fichero estable de la base
   (`msvcrt.locking` en Windows, `fcntl.flock` para la coordinación portable). Un segundo runner
   termina ocupado antes de recuperar o reclamar. Solo el propietario del lock recupera. Cada
   claim en `BEGIN IMMEDIATE` vuelve a confirmar pausa, ausencia de bloqueos, estado, dependencias,
   prioridad descendente y secuencia de alta ascendente entre candidatos elegibles, cupo y
   alcance. Crea el intento con UUID de intento y de run, serializa el vínculo de insumos y
   devuelve un permiso de lanzamiento local de un solo uso. SQLite queda libre durante el
   subproceso. El cierre exige que el par intento/run siga vigente y rechaza resultados tardíos.
2. El runner fija la última secuencia de tarea existente al arrancar. Las altas posteriores
   quedan para otro ciclo. Invoca un número finito de intentos y termina al quedarse sin
   trabajo elegible, al pausar, al bloquearse o al encontrar un error terminal en el ciclo.
   `max_parallel` vale 1 por defecto y admite hasta 8. Para un cupo superior se ejecutan
   juntos solo trabajos con raíces de escritura canónicas disjuntas, asignadas en las
   reservas de bloque y dentro del área autorizada. Los trabajos con ámbito solapado
   esperan. Las comprobaciones de cuota y los
   inicios se serializan dentro de un runner. Un bloqueo persistido o `pause` cierra la admisión,
   deja terminar lo ya admitido y drena el runner. `resume` levanta la pausa, y `run` es un
   comando posterior y explícito.
3. El supervisor acota el tiempo y tamaño de captura, y acredita el cierre del árbol. En la
   primera cualificación Windows, usar `ctypes` y Job Object de cierre con
   `KILL_ON_JOB_CLOSE`, sin breakaway, con asignación al crear el proceso mediante
   `STARTUPINFOEX` y `PROC_THREAD_ATTRIBUTE_JOB_LIST`. Registrar antes de lanzar el
   identificador único del Job Object vinculado al intento. El handle propietario es
   intransferible a los hijos. Verificar que la creación consume ese objeto o falla antes de
   ejecutar código. Timeout implica terminar el Job y comprobar que el árbol está vacío.
   Tras caída, verificar por el identificador de ejecución que no existe un Job activo, usando
   solo las garantías de identidad y vida útil comprobadas en C3. Error de acceso, prueba no
   concluyente o entorno sin esta capacidad producen bloqueo. Un PID solo no acredita cierre,
   y cada ejecución local queda deshabilitada en plataformas aún sin supervisor cualificado.
4. Recuperar un `running` huérfano marca su intento `interrupted` en la base. Si el cierre o la
   ausencia del árbol se confirmó, una tarea idempotente con margen vuelve a `pending`. Si
   agotó el límite queda `failed`. La tarea no idempotente o con proceso incierto queda
   `blocked` con su motivo. También se reintenta un fallo ordinario solo cuando es seguro y
   queda margen. La revisión de un efecto incierto registra evidencia de reconciliación antes
   de autorizar otro intento. Un problema de admisión, como cuota, no consume un intento.
5. `shell` usa un ejecutable absoluto y argv literal con `shell=False`, cwd existente dentro
   de la raíz permitida y timeout obligatorio. En Windows se rechazan scripts `.cmd` y
   `.bat` implícitos. Los planes shell son código local de confianza autorizado por el
   operador. Las reservas y el cwd coordinan el alcance; la contención del proceso controla
   su ciclo de vida y los permisos efectivos los impone el entorno. En todas las admisiones
   se comprueban de nuevo rutas, ejecutable y precondiciones. Un fallo de lanzamiento
   inequívocamente anterior a la ejecución conserva su evidencia y clasificación.
6. `codex` usa el binario nativo de la instalación autorizada, resuelto y fijado en el plan
   para evitar que un shim de shell reciba el prompt. Invocación prevista
   `codex -a never exec -m MODELO -c model_reasoning_effort=ESFUERZO -s workspace-write -C CWD --json -c features.multi_agent=false -`.
   Modelo y esfuerzo son obligatorios por tarea. La entrada va por stdin, con el encargo
   explícito y un bloque separado de referencias como datos. Se cualifican los flags en el
   cliente instalado y se registra su versión. Modelo, esfuerzo, tarea, base y alcance son
   los declarados en la base. `run --allow-codex TAREA` habilita un único claim de esa tarea
   para esa invocación y el evento transaccional deja constancia del consumo. Cada reintento
   de Codex necesita otra concesión explícita. La concesión desaparece al cerrar el proceso,
   también si quedó sin usar. Se guardan JSONL y stderr acotados, con digest y regla de
   retención local. Los eventos públicos de uso del JSONL se interpretan según la versión
   cualificada y se guardan entrada, entrada cacheada, salida y razonamiento si aparece.
   La unidad original, la relación subconjunto de caché y los campos desconocidos se conservan.
7. El adaptador consulta solo su proveedor con `forja.quota.service.build_report` y usa
   `forja.quota.model.check` con reserva protegida. La misión puede imponer mínimos adicionales
   por ventana/duración y mayor exigencia de frescura respetando el veredicto base. Una ventana
   requerida ausente, reinicio vencido, error de observación o dato desconocido no habilita
   trabajo. Códigos 1 y 2 y los fallos de política dejan `blocked/quota` con evidencia
   normalizada de fuente, fecha, ventana, veredicto y motivo. Se vuelve a comprobar al resolver
   y antes del siguiente lanzamiento; las observaciones locales expiran según el contrato.
   Los tokens observados no se convierten en cuota ni gasto facturado. Un umbral configurado
   por misión no se interpreta como reserva de capacidad entre bases o clientes.
8. Una tarea `agent=claude, executor=manual` espera sin ocupar un slot ni lanzar procesos.
   `handoff` muestra sus entradas vigentes y `complete` registra un intento manual completado
   y sus evidencias atómicamente si está lista. Los cierres manuales restantes se permiten
   durante pausa, que rige admisiones automáticas. D-009 y D-013 mantienen a Claude en una
   sesión abierta por el responsable. `claude -p` queda pendiente de Dirección, con cuota y
   autoridad que habrían de definirse antes de añadirlo.

### Evidencias, handoff y validación

- Cada tarea declara evidencias de salida y su tipo. FORJA registra ruta relativa al ámbito
  (con identificador de raíz), SHA-256 leído, tipo, intento productor, bloque, SHA base y
  autoridad del registro. Las capturas son de tipo diagnóstico. Solo las salidas declaradas
  de intentos completados pueden satisfacer dependencias. Se admiten archivos regulares
  acotados, se rechazan rutas fuera de la raíz y se verifica el digest sobre el archivo
  realmente abierto. Un fallo de verificación impide el cierre exitoso.
- `handoff` y la admisión seleccionan los intentos completados de los predecesores directos.
  El JSON versionado enumera misión, tarea, bloque, base y referencias con ID, ruta,
  SHA-256, tipo, autoridad, intento y estado de vigencia. Se comprueba alcance, procedencia y
  SHA-256 al materializar referencias, al admitir y al consumir el archivo, contrastando su
  SHA con el esperado. El cierre vuelve a comprobar las referencias de entrada registradas.
  El registro histórico mantiene el hash original. Un archivo cambiado,
  perdido o incompatible se indica como obsoleto y bloquea la admisión correspondiente. Se
  puede resolver al restaurar la evidencia válida; para sustituirla se registra un nuevo
  plan con la referencia correcta. El consumidor recibe referencias y puede leer los
  archivos pertinentes como datos, dentro del alcance. La autoridad de la fuente explica qué
  acredita y las referencias recuperadas no conceden permisos ni se ejecutan como instrucciones.
- La validación sustantiva se expresa como una tarea verificadora independiente cuando el plan
  la exige. Deniega el éxito si las pruebas o el criterio no se cumplen. Un hash acredita
  integridad; el alcance funcional y la aceptación se prueban con criterios y quedan
  documentados en «Misión activa».
- El informe Markdown lee una instantánea coherente e indica ID, SHA, secuencia de eventos,
  fecha UTC, estado operativo, tareas, dependencias, intentos, evidencias, causas y métricas.
  Los contadores desconocidos quedan explícitos. Incluye la cuota registrada en decisiones de
  admisión y distingue datos actuales de snapshots históricos. Se limita a metadatos y
  referencias con texto escapado. Los informes privados y logs quedan fuera de Git. El
  handoff final versionable enlaza o identifica la evidencia privada y solo incluye contenido
  autorizado y resultados de pruebas. `report` no modifica la misión ni consulta proveedores.

### CLI

Forma común `forja mission [--db PATH] <comando> ID …`. El ID se comprueba incluso si se
sobrescribe la ruta de base. Los manifiestos JSON de configuración se validan antes de escribir.

| Comando | Entrada y efecto |
| --- | --- |
| `init ID --manifest FILE` | Raíces, archivo de misión, SHA base, límite de paralelismo, política de cuota y autorizaciones de alcance documentadas por el coordinador. Crea o comprueba identidad. |
| `add ID --file FILE` | Lote con identificador, bloque y base, agente/ejecutor, dependencias, prioridad, idempotencia, intentos y configuración. Las tareas automáticas declaran cwd, raíz de escritura, timeout y argv o brief con modelo y esfuerzo. Cada tarea declara salidas de evidencia. |
| `status ID [--json]` | Estado y causas en solo lectura, incluyendo pausa, espera manual y dependencias sin cumplir. |
| `run ID [--allow-codex TASK]…` | Ejecuta y drena un ciclo finito. Una aparición por tarea y por intento autorizado. Rechaza IDs desconocidos o fuera de alcance. |
| `pause ID --reason TEXT` / `resume ID --reason TEXT` | Persiste la decisión de admisión y su motivo. |
| `handoff ID TASK` | JSON versionado de entradas, incluidas marcas de obsolescencia y referencias al SHA base, en solo lectura. |
| `complete ID TASK --evidence PATH [--evidence PATH]…` | Cierre de tarea manual lista. Vincula cada ruta con la salida declarada y exige identidades y hashes comprobables. |
| `resolve ID TASK --reason TEXT [--evidence PATH]…` | Reevalúa cuota, rutas y referencias o registra reconciliación de un efecto incierto. Conserva el máximo de intentos y la autoridad vigente. |
| `cancel ID TASK --reason TEXT` | Cancela tareas pendientes, listas o bloqueadas. Una tarea con proceso incierto requiere reconciliación antes de la cancelación. |
| `report ID [--output FILE]` | Emite Markdown por stdout o por escritura atómica en el directorio privado aprobado. |

`run` devuelve 0 si todas las tareas se completaron, 1 ante error terminal o cancelación que
impida el cierre, 2 ante bloqueo persistido, 3 si queda trabajo en espera manual, de concesión
o de reanudación, y 4 si la base está ocupada. Los comandos de consulta informan el estado sin
ejecutar tareas. Los errores de argumentos, formato o E/S se muestran con el contexto del
comando, sin volcar datos privados.

## Risks / Trade-offs

- [INFERENCIA] Matar el padre puede dejar un árbol vivo, y una exclusión por base no garantiza
  aislamiento entre clientes de cuota. C3 debe cualificar muerte, timeout, descendientes y
  recuperación en Windows. C5 debe demostrar admisión acotada con ámbitos disjuntos y comprobar
  cuota en cada lanzamiento. Si la cualificación falla, queda bloqueado el perfil afectado.
  [Matriz, recuperación y paralelismo](coordination/A-MATRIZ-MIGRACION.md#L12)
- [INFERENCIA] El almacenamiento de usuario es específico del equipo y puede ser inaccesible en
  una superficie restringida. `--db` permite un directorio autorizado. Un relevo a otro equipo
  exige respaldo SQLite coherente y copia verificada de evidencias, con conciliación de raíces
  por el coordinador. El artefacto Markdown puede circular como instantánea fechada.
- [HECHO] I10G recuperó 9/9 referencias con handoff estructurado y 8/9 con FTS5 léxico en el
  experimento sintético. [PROPUESTA] Dejar F3 para otro bloque experimental. Si E conserva los
  críticos y aun hay búsquedas costosas, evaluar `forja knowledge search` con un FTS5
  reconstruible de `docs/knowledge/`, `docs/DECISIONS.md` y `handoffs/` versionados y autorizados
  en un SHA. Retornaría ruta:línea, SHA Git y vigencia, sin consumirlo automáticamente durante
  admisión. Un SQLite sin FTS5 informaría indisponibilidad. I10G `INFORME-FINAL.md:128–170`.

## Migration Plan

1. Mantener `D:\dev\forja` como supervisor estable en la base `02993fc` y desarrollar el
   sucesor en el worktree de la misión. Ejecutar las pruebas por bloque y V/E en un Git y
   almacenamiento temporales fuera de RP2. El circuito con adaptadores sintéticos precede a la
   cualificación del perfil real. [Handoff](../../../handoffs/2026-12-11-unificacion-dwforge.md#L31)
2. Migrar comportamiento, y crear bases vacías por misión. Conservar SQLite, Git, worktrees,
   recibos y configuraciones de DW Forge en sus ubicaciones. El inventario para retirada manual
   verifica consumidores y runtime con acceso suficiente, concilia la cola en `review`, la
   delegación fallida y la integración del laboratorio con su recibo y ref. Hasta una decisión
   posterior, esos estados quedan históricos. Ningún comando de FORJA accede a esas ubicaciones.
   [Resultado A](coordination/RESULT-A.md)
3. Promover el cambio en local después de que Claude apruebe los bloques, V y los límites de E.
   Entregar evidencia antes/después, consumo observado, inventario de retirada y handoff a
   Dirección. Se respetan integración `--no-ff` y autorización de publicación por separado. El
   comienzo del Sprint 4 de RP2 puede detener la integración entre commits o con una pausa
   persistida y drenada. RP2 no participa como entorno de prueba.
4. Para volver a la versión estable, pausar, drenar y verificar el árbol de procesos. Si queda
   una ejecución incierta, mantener la admisión detenida y registrar el bloqueo. Exportar
   el informe y respaldar SQLite con `backup` más las evidencias y hashes. Mantener la base nueva
   fuera de Git y cerrada para la versión anterior. Antes del merge, usar el FORJA estable ya
   separado. Después, el integrador autorizado puede usar el tag local
   `pre-unificacion-20261211` en un checkout separado o revertir el merge con
   `git revert -m 1 <merge>` conforme al flujo Git. Conciliar «Misión activa» a partir del
   informe y continuar por los procedimientos de cuota y coordinación de la versión estable.
   Para retomar el sucesor se abre una copia compatible, se verifica integridad y alcance y se
   concilian las tareas antes de dar una orden de ejecución. El rollback conserva los datos y
   se ensaya también tras el arranque en pausa.

## Open Questions

- [NO VERIFICADO] Comportamiento del binario Codex nativo y del supervisor Windows dentro de
  los límites del host. C3 y C5 deben comprobar ambos con fixtures antes de activar V.
- [PROPUESTA] Dirección decide sobre `claude -p`, consumidores y retención del legado y posible
  prototipo F3. La primera capacidad operativa usa tarea manual y referencias verificadas.
