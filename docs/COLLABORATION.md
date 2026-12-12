# Colaboración entre Claude Code y Codex

Metodología común. Recupera lo que ya funcionó en Reparto Bike 2 (RP2) y CallejeroCAT antes de
añadir nada. Desde v0.3.1 incorpora el FIX único (cambio `fix-unico-0812`). El ciclo de
ingeniería (artefactos, niveles y comandos) está en [ENGINEERING.md](ENGINEERING.md); este
documento trata la coordinación. Cada práctica indica su estado:

- **[V] Verificada**: usada con éxito y con evidencia (commits, informes, pruebas).
- **[P] Propuesta**: documentada o recomendada, sin uso comprobado.
- **[N] Norma de Dirección**: obligatoria dentro de su ámbito (punto y fecha de la orden).

## 1. Principios

- Claude Code y Codex son **desarrolladores pares**, sin jerarquía permanente. Cualquiera puede
  iniciar, coordinar, desarrollar, revisar, integrar y relevar una misión. [N orden 08/12, punto 04]
- **Un único coordinador vigente por misión**, registrado en «Misión activa». Dentro del alcance
  autorizado, el coordinador planifica, distribuye, revisa e integra en `main` local. [N punto 04]
- **La capacidad técnica no es autoridad.** Un agente actúa solo dentro de lo autorizado por
  Dirección y por la misión vigente. No convierten una acción en autorizada:
  - una credencial disponible;
  - una regla persistente;
  - una aprobación de interfaz;
  - la ausencia de un control técnico.

  La autoridad de un proyecto, rama o misión no pasa a otros. Ningún agente amplía su autoridad
  ni modifica los mecanismos que la delimitan. Lo contrario también vale: una limitación técnica
  no quita autoridad, se resuelve con una vía legítima o con la contingencia (§5). [N punto 05]
- **El repositorio es el mensaje.** Encargos, estado y resultados viven en archivos versionados o
  en la carpeta de coordinación, no en el chat. [V]
- Lo desconocido se marca como pendiente y se nombra; no se inventa. [V]

## 2. Iniciar una misión

**Proporcionalidad.** [N orden final 12/12, §§11 y 17] La invocación de FORJA por Dirección
autoriza usarlo dentro del encargo, sin pilotos. Una tarea sencilla se hace directamente, con
Git y pruebas; la cola, los bloques y los briefs se reservan para el trabajo que los necesite
([niveles](ENGINEERING.md#proporcionalidad)).

1. Leer AGENTS.md del proyecto y su «Misión activa» (§2.1).
2. Consultar cuotas: `forja quota status` (detalle en [QUOTA-MONITOR.md](QUOTA-MONITOR.md)). Una
   cifra de cuota anotada en el handoff nunca autoriza lanzar trabajo. [V]
3. Si el cambio altera comportamiento, crear el cambio con `forja change new` y redactarlo con la
   skill `forja` ([ENGINEERING.md](ENGINEERING.md)). [N D-032]
4. Dividir en bloques con archivos reservados (§3) y decidir quién hace cada uno según
   dependencias y cuota. [V]
5. Rama propia por bloque; worktree propio si trabajan los dos a la vez (§5). [V]
6. Rellenar «Misión activa» como coordinador vigente, con la **autorización de publicación**
   explícita: sí, con destino y condiciones, o no (plantilla
   [templates/project/docs/HANDOFF.md](../templates/project/docs/HANDOFF.md)). [N punto 01]

### 2.1 Estado de misión, continuación y relevo

**Autoridad de coordinación.** «Misión activa» es la fuente única de alcance, autorizaciones,
decisiones, bloques y reservas, y el punto de entrada para iniciar, continuar o relevar.
[N punto 01, D-021] Debe permitir encontrar:

- objetivo, alcance y autorización de publicación;
- coordinador, base o SHA, rama o worktree;
- bloques y reservas, bloqueos y decisiones pendientes;
- estado de validación, QA y publicación;
- siguiente acción útil.

**Estado operativo.** La orquestación local usa una cola SQLite por misión. SQLite rige las
tareas, intentos y eventos. Al retomar, consulta `forja mission status` con el ID y la base
registrados. Enlaza desde «Misión activa» la base o un informe fechado con secuencia de evento.
Mantén allí la aceptación de bloques y la liberación explícita de reservas. Un cierre en SQLite
conserva las reservas y autorizaciones de la misión.
[D-021](DECISIONS.md) · [Guía de misiones](MISSIONS.md)

Al cerrar un bloque, el coordinador actualiza «Misión activa» en su sitio y remite a las
fuentes detalladas.

**Histórico aparte.** El histórico se conserva íntegro y fechado, separado del estado o
claramente delimitado. Una sesión no lo lee entero: lo consulta cuando falta una razón o hay una
discrepancia.

**Evidencias con su base.** Cada evidencia o recuento de pruebas indica SHA, fecha y alcance. Se
distingue integrado en local, publicado en el remoto, desplegado y aceptado por QA.

**Tres situaciones.** [N punto 12]

| Situación | Qué ocurre |
| --- | --- |
| Pausa | El mismo agente retoma tras comprobar estado y cuota |
| Sesión nueva | Reconstruye misión, alcance y decisiones a partir de los artefactos, sin la conversación anterior |
| Relevo | El otro agente asume la coordinación |

Las órdenes cortas son «Inicia la misión», «Continúa la misión» y «Asume la coordinación».
Cualquiera de los dos agentes las ejecuta así:

1. Lee AGENTS.md y «Misión activa». Consulta su cuota (`forja quota check <agente>`).
2. Contrasta el estado con Git: `git worktree list`, ramas, `git log` de las ramas de bloque y
   cambios sin confirmar. Si no coinciden, prevalece Git: conserva lo que haya y corrige o anota
   la discrepancia.
3. Comprueba la autorización de publicación, las reservas, los permisos efectivos y los bloqueos.
   Si hay cola, concilia los estados e intentos de SQLite con lo registrado en «Misión activa».
4. Toma los bloques asignados a él o los elegibles (§3.1). Respeta las reservas de otros (§3).
5. Si asume la coordinación, cambia «Coordinador vigente» y lo anota en el historial. Nunca puede
   haber dos coordinadores a la vez.
6. Durante el trabajo, mantiene «Misión activa» al día de forma incremental, para que un relevo no
   dependa de un informe final del agente saliente. Al parar, reescribe hecho, pendiente,
   evidencias, bloqueos y punto exacto de continuación.

**Copia canónica.** El handoff canónico es el del worktree principal del proyecto (el primero de
`git worktree list`). Lo mantiene el coordinador vigente; los agentes de bloque informan en su
informe o brief. El coordinador lo confirma en la rama de su worktree principal, nunca
directamente en `main`; si esa rama es `main`, crea antes una rama de misión
(`docs/mision-<nombre>`). En FORJA, cada misión tiene un archivo propio en `handoffs/` que se
actualiza en su sitio ([handoffs/README.md](../handoffs/README.md)).

**Relevo entre agentes.** [N orden final 12/12, §8; D-023, D-024] Cualquiera de los dos
agentes coordina al otro sin intermediación de Dirección. En la cola, Claude (`executor:
claude`) y Codex (`executor: codex`) se lanzan automáticamente. Cada intento exige una
concesión del ciclo (`--allow-claude` o `--allow-codex`) y cuota vigente. La transferencia de
la coordinación se registra con `forja mission coordinator … --from … --revision …`
(compare-and-swap) y se anota en «Misión activa». Reglas sencillas, sin router:

1. Coordina quien ya coordina mientras tenga cuota y la misión no pida otra cosa.
2. Si el coordinador se queda sin cuota o se interrumpe, el otro agente asume tras comprobar
   que no hay un runner activo (`run` devolvería 4) y registra el relevo.
3. Las tareas se asignan al agente con capacidad y cuota. Si un agente queda bloqueado por
   cuota, el coordinador puede replanificar la tarea al otro: cancela la tarea y da de alta
   una equivalente, conservando el historial.
4. Un intento no abre ciclos: la coordinación vive en sesiones de coordinador, no dentro de
   los ejecutores.

Claude manual (`executor: manual`) sigue disponible para una sesión abierta por una persona.
[Guía de misiones](MISSIONS.md)

## 3. División del trabajo, reservas y delegación

- **Bloque.** Un bloque tiene objetivo, rama y worktree, base SHA, contexto, tareas, archivos
  reservados y prohibidos, pruebas, comandos de verificación, restricciones e informe acotado.
  Plantilla: [templates/project/coordination/BRIEF.md](../templates/project/coordination/BRIEF.md).
  [V: briefs A–BE de RP2]
- **Registro único de reservas.** Es la tabla de «Misión activa»: agente, bloque, rama o worktree,
  rutas realmente afectadas, base SHA y liberación. Antes de escribir fuera de lo reservado, se
  amplía la reserva. Si hay solapamiento, se coordina, se divide o se transfiere de forma
  explícita. [N punto 02]
- **Sin escritura simultánea.** Dos agentes nunca editan a la vez el mismo archivo, la misma
  incidencia ni la misma página. [V]
- **Liberación explícita.** Una reserva se libera o se transfiere solo con una anotación en la
  tabla: estado de entrega, SHA y trabajo restante. La pausa, la desconexión o la falta de cuota
  del responsable **no la liberan**.

  Para asumir trabajo ajeno hay que comprobar que no hay ejecución concurrente, conservar los
  cambios sin confirmar y **registrar** una liberación o transferencia legítima. Si el
  responsable no está disponible, la registra el coordinador. Si no se puede confirmar la
  ausencia de concurrencia, no se toca ese alcance: se sigue con otro bloque o se eleva el
  impedimento. [N punto 02]
- **Revisar no es reservar.** Una revisión de solo lectura no es una reserva de escritura. Si la
  revisión obliga a corregir, se define quién corrige y cuándo. [N punto 02]
- **Briefs.** El brief se escribe como diferencia respecto a una base identificada: SHA, alcance,
  cambios desde la base, criterios afectados, decisiones vigentes, reservas, verificación y
  entregable. Si el destinatario arranca en frío, se le da contexto suficiente. [V S2-K; N punto 09]
- **Cuota.** Antes de delegar: `forja quota check <agente>`; código 0 para lanzar. [V]

### 3.1 Autonomía para tomar bloques

Cualquiera de los dos agentes puede asumir un bloque elegible, es decir, desbloqueado y sin
responsable, dentro del alcance autorizado y sin aprobación individual del coordinador. Antes:

1. comprueba dependencias, cuotas, reservas y estado Git;
2. se registra en la tabla de reservas antes de escribir.

Puede proponer otro orden o división de los bloques. El coordinador mantiene la coherencia de
contratos, dependencias e integración, sin monopolizar las decisiones rutinarias. Si no hay
bloques de implementación elegibles, se hace revisión, investigación o preparación útil; no se
inventa trabajo.

La autonomía no permite:

- ampliar la misión;
- adoptar otros proyectos;
- publicar o cambiar permisos fuera de la orden;
- sustituir decisiones de Dirección, Producto o QA. [N punto 07]

### 3.2 Delegación y capacidades por superficie (comprobadas el 08/12/2026)

| Dirección | Mecanismo | Estado |
| --- | --- | --- |
| Claude → Codex | Plugin `codex` (`codex-companion task`, `--model` y `--effort` explícitos; `--write` para escribir) | [V] RP2, CallejeroCAT, FORJA |
| Claude → Codex | `codex exec` desde la shell de Claude (`-m`, `-c model_reasoning_effort=…`) | [V] CallejeroCAT 06/12 |
| Codex → Claude | Cola de FORJA, `executor: claude` (`claude -p` con suscripción verificada) | [V] relevo real 12/12/2026 (Codex en sandbox coordinó un ciclo que lanzó a Claude) |
| Claude → Codex o Claude | Cola de FORJA, `executor: codex` o `executor: claude` | [V] misión de cierre 12/12/2026 |
| Ambos | Brief en la carpeta de coordinación, informe del bloque, «Misión activa» | [V] |

**Git por superficie.** Diagnóstico rectificado el 08/12/2026: K-001, K-014 y K-017 a K-019.
Detalle en [GIT-WORKFLOW.md](GIT-WORKFLOW.md) §8.

- En el sandbox `workspace-write`, Codex no puede escribir `.git` ni el directorio administrativo
  de un worktree, que está protegido de forma deliberada. Cada worktree tiene su propio índice y
  `HEAD`; los objetos y las referencias son comunes. Dentro del sandbox no hay commits, ramas ni
  merges, haya worktree o no.
- Fuera del sandbox se puede escribir de dos formas:
  - escalada aprobada por una persona: solo con `approval_policy = on-request`, en VS Code o
    Desktop;
  - una regla de ejecución `allow` que coincida con el comando.

  El plugin y `codex exec` usan `never`.
- La capacidad efectiva de cada superficie la fija el piloto del bloque D de `fix-unico-0812`.
  Hasta que quede validada, rige la contingencia de GIT-WORKFLOW §8: Codex entrega los cambios y
  el integrador materializa el commit con atribución fiel. La contingencia **no** equivale a
  simetría resuelta.

**Otras observaciones.**

- La delegación sin modelo explícito hereda modelo y esfuerzo globales de `~/.codex/config.toml`
  [V auditoría 06/12]. Recomendación (K-002), no norma: fijarlos en cada encargo y evitar
  `ultra`, que lanza subagentes. [P]
- Auto-review de Codex: el Centro de ayuda de OpenAI indica que, con sesión de ChatGPT, no cuenta
  para los límites del plan. La guía de desarrolladores dice que «can add to Codex usage», sin
  precisar el contexto. La atribución de cuota del 06/12 estaba contaminada por la concurrencia.
  Conclusión: no se adopta ni se descarta por cuota, y no es autoridad de misión (K-020).
  [V rectificación 08/12]
- Codex no escribía en Jira ni Confluence en RP2 por política del proyecto, no por capacidad. [V]

## 4. Comunicación

Solo mecanismos existentes: brief, informe del bloque (máximo de líneas fijado en el brief),
handoff del proyecto, mensajes de commit y, cuando existe, la carpeta de coordinación fuera de Git
(sin datos personales). No se construye un sistema de mensajería. [V]

**Intercambio proporcional.** [N punto 09]

| Caso | Qué se comparte |
| --- | --- |
| Resultado rutinario | Conclusión y referencia |
| Decisión reversible | Lo anterior, más el motivo y la condición que haría revisarla |
| Discrepancia de seguridad, privacidad, concurrencia, integridad, Producto o contrato técnico | Contraejemplo, prueba reproducible, alternativas, SHA y quién decide |

Un informe extenso va en un archivo enlazado, no pegado. Nunca se pegan transcripciones.

## 5. Ramas, worktrees, integración y publicación

- Cada agente trabaja en su worktree y en una rama de bloque nueva desde `main`. [V]
- **Integración.** El coordinador vigente, o el integrador designado en «Misión activa», revisa el
  diff completo, ejecuta las pruebas e integra con `git merge --no-ff` según
  [GIT-WORKFLOW.md](GIT-WORKFLOW.md). No se incorporan automáticamente cambios de otra rama. Las
  alternativas descartadas con valor histórico se conservan en su rama. [V]

**Publicación** (push, release o despliegue), por orden de precedencia: [N punto 04]

1. Ningún agente publica cambios que Dirección no haya autorizado.
2. La autorización puede venir en el encargo o concederse después. Si es inequívoca, no requiere
   una segunda confirmación.
3. Codex tiene autorización permanente para **ejecutar** publicaciones autorizadas y preferencia
   para hacer el push y el despliegue.
4. Si Codex no está disponible, no tiene cuota o tiene un impedimento técnico, Claude publica con
   la autorización existente.
5. Si la misión no autoriza publicar, ambos dejan el trabajo integrado y verificado en local. Si
   el destino, la rama, el entorno o el alcance son ambiguos, no se infiere la autorización: se
   resuelve solo esa ambigüedad.
6. La ausencia de Dirección no autoriza nada, pero tampoco invalida una autorización previa.
7. Quien publica comprueba el remoto y, cuando corresponda, el despliegue. Registra la evidencia e
   informa. Un intento de push no es una publicación.

La autorización registra:

- proyecto y repositorio, URL efectiva y referencia de destino;
- SHA revisado, entorno y operación;
- condiciones verificables.

No se transfiere a otros proyectos. Los controles técnicos obligatorios del proveedor no se
eluden. Si alguno impide publicar con una autorización válida, se documenta como limitación y se
usa una vía legítima.

## 6. Debate, revisiones cruzadas y validación experimental

**Debate técnico.** [N punto 06]

- Cualquiera de los dos inicia un debate dentro de la misión, sin pedir permiso a Dirección.
- Para una decisión importante, ambos reciben el mismo problema, requisitos, restricciones, base
  SHA y evidencias, y cada uno formula **primero una propuesta independiente**. Así se evita
  anclarse en la del otro.
- Después se comparan justificaciones, discrepancias y contraejemplos; cada uno puede revisar su
  propuesta.
- Se decide por requisitos, pruebas, riesgo y mantenibilidad, no por identidad ni jerarquía.
- El coordinador decide dentro de su autoridad y puede cerrar el debate cuando deja de aportar
  evidencia. Se elevan a Dirección o al responsable legítimo:
  - las discrepancias importantes sin resolver;
  - las decisiones de Producto;
  - las ampliaciones de alcance.
- El desacuerdo relevante, sus razones y el resultado se conservan en la fuente adecuada (design,
  DECISIONS, informe), sin transcripciones.
- No se debate lo trivial ni hay rondas fijas.

**Revisión cruzada.**

- Tras decidir, un agente implementa y el otro revisa. [V RP2]
- Una ronda acotada; cada hallazgo lleva gravedad y una prueba que lo reproduce; sin bucles. [V RP2]
- En seguridad y permisos, quien implementa una configuración nunca es su único validador. Si
  falta el otro agente, la revisión queda pendiente y no se implanta. [N §5.2 de la orden]
- Un autorrevisor no es independiente: hay que declararlo. [V]
- Recomendación pendiente de decisión: no activar el *review gate* del plugin de Codex, que puede
  encadenar revisiones (K-007). [P]

**Validación experimental.** [N punto 08]

- Si hay alternativas razonables y el valor lo justifica, se hacen experimentos acotados en ramas
  o worktrees independientes, con la misma base, los mismos datos (sintéticos o autorizados) y
  criterios definidos antes de empezar.
- Se elige por resultados reproducibles, calidad, seguridad, mantenibilidad y coste, no por quién
  implementó.
- Una alternativa fallida conserva su rama y su evidencia y no se integra.
- Las tareas sencillas no se duplican.

## 7. Cuota y continuidad

- Consultar antes de lanzar y vigilar durante los bloques largos (`forja quota status`). [V]
- Reserva de QA de Codex: su cuota restante nunca baja del 10 % en ninguna ventana; configurable
  en FORJA. [V decisión del responsable 03/12, implementada en FORJA]
- RP2 añadió: no lanzar bloques nuevos si alguna ventana de Codex supera el 80 % usado. Es
  política del proyecto, no global. [V en RP2]
- Cada misión puede fijar su política de recursos (`quota_policy`: reserva propia, prioridad
  que puede usar la reserva, mínimos por ventana). Un bloqueo por cuota detiene solo esa tarea
  y `drive` espera la renovación. Los umbrales de misiones anteriores no son norma (D-025). [N]
- Si un agente se queda sin cuota, el otro sigue con los bloques elegibles y respeta las reservas
  del primero (§3). Sin créditos de pago. [N punto 02]
- Un dato de cuota desconocido o antiguo no autoriza a lanzar trabajo. [V en FORJA]

## 8. Bloqueos

Si falta un dato, una prueba real o una decisión, el criterio queda pendiente, se nombra en el
informe y en el handoff, y se sigue con lo desbloqueado. Nunca se presenta un resultado sintético
como validación real. Si una operación autorizada choca con un control obligatorio, se documenta
el impedimento y se usa una vía legítima; no se buscan rodeos. [V; N punto 05]

## 9. Contexto y conocimiento

**Niveles de consulta.** No son sistemas ni carpetas nuevas: se apoyan en lo que ya existe.
[N punto 09]

| Nivel | Contenido | Dónde | Cuándo |
| --- | --- | --- | --- |
| L0 · normativa esencial | Autoridad, seguridad, prohibiciones, Git, órdenes cortas | AGENTS.md (CLAUDE.md lo importa) | Siempre, al arrancar. Concisa y completa |
| L1 · estado operativo | Misión, coordinador, reservas, SHA, bloqueos, próximo paso | «Misión activa» | Al iniciar, continuar o relevar; se contrasta con Git |
| L2 · conocimiento vigente | Requisitos, especificaciones, arquitectura, decisiones | `openspec/`, `design.md`, DECISIONS, docs del proyecto | Según el bloque |
| L3 · histórico | Historial, informes, auditorías, evidencias, debates, decisiones sustituidas | Historial del handoff, `docs/knowledge`, informes | Bajo demanda |

- **L0 tiene que caber.** Las instrucciones L0 deben caber en el límite efectivo de carga de cada
  cliente. Para Codex, la documentación fija 32 KiB por defecto para AGENTS.md combinado. En local
  (E06, CLI 0.166.0) se cargó el inicio y se omitió el final de un archivo de 51 KB, sin aviso
  (K-021). Ninguna obligación esencial puede depender de un archivo que se trunque.
- **Partir no basta.** Dividir un archivo que se sigue importando entero al inicio no reduce la
  carga: lo que no es L0 se enlaza para consultarlo bajo demanda.

**Fuentes canónicas por ámbito.** [N punto 09]

| Ámbito | Fuente |
| --- | --- |
| Normativa, permisos y autoridad | Documentación operativa de FORJA más la autorización de misión de Dirección |
| Configuración técnica efectiva | Versiones, políticas y registros observados, no solo plantillas |
| Requisitos de Producto | Fuentes de Producto del proyecto (en RP2, Jira y Confluence) |
| Diseño técnico | `design.md` del cambio y decisiones técnicas vigentes |
| Estado operativo | «Misión activa», contrastada con Git; tareas e intentos, SQLite ([ENGINEERING](ENGINEERING.md#autoridad-por-tipo-de-información)) |
| Código, ramas y commits | Git (SHA, local o remoto) |
| Validación de Desarrollo | Pruebas y evidencias asociadas a su base |
| Aceptación | Registros de QA y Producto, no resultados de tests |
| Publicación | Evidencia del remoto y del despliegue |
| Experiencias transferibles | [knowledge/README.md](knowledge/README.md) |
| Memorias de agente y conversaciones | Auxiliares, sin autoridad normativa |

Una fuente designada que nadie mantiene deja de designarse. Si dos fuentes discrepan, se registran
la discrepancia, su impacto y la autoridad competente, y cada agente resuelve solo lo que le
corresponde.

**Persistir cuando se adquiere.** Antes de que dependan solo de la conversación o de la memoria de
un agente, se guardan en un artefacto duradero y autorizado:

- requisitos, decisiones y razones;
- alternativas descartadas;
- resultados de experimentos e incertidumbres;
- bloqueos y evidencias necesarios para continuar.

No se guardan transcripciones, pensamientos ni salidas rutinarias. Para criterios externos que se
necesiten literalmente (por ejemplo, de Jira), se guarda una referencia verificable y, si las
reglas de acceso lo permiten, una copia local autorizada. La copia no es autoridad de Producto.
[N punto 09; V lección de la compactación del 07/12 en RP2]

**Persistir, integrar y publicar son operaciones distintas.**

| Operación | Qué es |
| --- | --- |
| Persistir | Guardar en un destino local duradero autorizado |
| Integrar | Incorporar al repositorio o a la documentación compartida |
| Publicar | Transferir a un remoto o sistema externo |

Autorizar una no autoriza las siguientes. En una investigación de solo lectura no se escribe en el
proyecto protegido: el entregable se persiste en una ubicación local autorizada.

**Sesiones.** Cada agente decide si continúa, compacta o empieza una sesión nueva.

- Fin de bloque, relevo e inicio de sprint son límites naturales, no obligaciones.
- Antes de un relevo o de una compactación previsible, se persisten el estado y el conocimiento
  críticos.
- No se imponen umbrales de tokens, llamadas u horas.
- No se rebaja el razonamiento ni se recortan debates o revisiones para ahorrar cuota. Una sesión
  larga no es por sí misma trabajo improductivo. [N punto 09]

**Otras reglas.**

- Los commits extensos (Context/Changes/Validation/Notes) y los diseños históricos se conservan:
  son la fuente más fiable de las justificaciones. [V investigación 09]
- La medición de cuota y continuidad usa Quota Monitor y observaciones en los límites de bloque,
  sin infraestructura nueva y sin convertir tokens en cuota con reglas inventadas. [N punto 09]

## 10. Evidencias y experiencias

- Apartado Validation de cada commit, con resultados reales. [V]
- El proyecto decide dónde acumula la evidencia (RP2: `docs/dev/EVIDENCIAS.md`). [V]
- Distinguir implementado, verificado, pendiente de verificación y pendiente de decisión. [V]
- Las experiencias transferibles van a [knowledge/README.md](knowledge/README.md) con su nivel:
  experiencia, buena práctica o norma. Solo Dirección convierte algo en norma. [N punto 10]
