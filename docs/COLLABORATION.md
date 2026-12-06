# Colaboración entre Claude Code y Codex

Metodología común. Recupera lo que ya funcionó en Reparto Bike 2 (RP2) y CallejeroCAT antes de
añadir nada. Cada práctica indica su estado:

- **[V] Verificada**: usada con éxito y con evidencia (commits, informes, pruebas).
- **[P] Propuesta**: documentada o recomendada, sin uso comprobado.

## 1. Principios

- Claude Code y Codex tienen **la misma responsabilidad**. No hay jerarquía permanente: quien
  inicia una misión la coordina e integra; el otro es par, no subordinado. [V en RP2 con Claude
  como coordinador; la inversión de papeles está sin probar]
- **El repositorio es el mensaje.** Encargos, estado y resultados viven en archivos versionados o
  en una carpeta de coordinación, no en el chat. [V]
- Lo desconocido se marca como pendiente y se nombra; no se inventa. [V]

## 2. Iniciar una misión (desde cualquiera de los dos agentes)

1. Leer AGENTS.md del proyecto y su handoff vigente.
2. Consultar cuotas: `forja quota status` (detalle en [QUOTA-MONITOR.md](QUOTA-MONITOR.md)). [V]
3. Si el cambio altera comportamiento, proponerlo en OpenSpec (`openspec-propose`). [V]
4. Dividir en bloques con archivos reservados (sección 3) y decidir quién hace cada uno según
   dependencias y cuota. [V]
5. Rama propia por bloque; worktree propio si trabajan los dos a la vez (sección 5). [V]
6. Rellenar «Misión activa» en el handoff del proyecto como coordinador vigente (plantilla
   [templates/project/docs/HANDOFF.md](../templates/project/docs/HANDOFF.md)). [P]

### 2.1 Continuar una misión y transferir la coordinación

La misión vive en el repositorio, no en la conversación: «Misión activa» del handoff, los cambios
OpenSpec, los briefs e informes y las ramas. Con «Continúa la misión», cualquiera de los dos
agentes: [P]

1. Lee AGENTS.md y «Misión activa»; consulta su cuota (`forja quota check <agente>`).
2. Contrasta el estado declarado con Git: `git worktree list`, `git branch`, `git log` de las
   ramas de bloque y cambios sin confirmar. Si no coinciden, prevalece Git y corrige el handoff.
3. Toma los bloques asignados a él o los desbloqueados sin responsable.
4. Reservas: un bloque en curso del otro agente solo se toma si el handoff lo marca liberado, o si
   ese agente no tiene cuota (`forja quota check` con código 1) y por tanto no hay trabajo
   concurrente. Antes de tomarlo, anota en «Misión activa» su worktree, el SHA de su rama y los
   cambios sin confirmar; sigue en esa rama o en una nueva desde ese SHA, sin descartar nada.
5. Si asume la coordinación, cambia «Coordinador vigente» y lo anota en el historial.
6. Al parar, reescribe «Misión activa» (hecho, pendiente, evidencias, bloqueos y punto exacto de
   continuación) y añade una entrada al historial.

**Copia canónica del handoff**: la del worktree principal del proyecto (la primera de
`git worktree list`). Solo la edita el coordinador vigente; los agentes de bloque informan en su
informe o brief y no tocan el handoff desde su worktree. El coordinador confirma el handoff y los
briefs en la rama de su worktree principal, nunca directamente en `main`, y como muy tarde al
cerrar cada relevo; si esa rama es `main`, crea antes una rama de misión (`docs/mision-<nombre>`).
Un agente cuyo sandbox no puede hacer commit lo deja indicado en «Misión activa». [P]

Codex coordina a Claude solo por archivos: brief en la carpeta de coordinación y «Misión activa»
actualizada; el responsable abre Claude con «Continúa la misión» (D-009). La simetría es de
método, no de capacidades de ejecución.

## 3. División del trabajo y delegación

- Un bloque = objetivo, rama y worktree, commit base, contexto, tareas, **archivos reservados**,
  archivos prohibidos, pruebas exigidas, comandos de verificación, restricciones e informe final
  acotado. Plantilla: [templates/project/coordination/BRIEF.md](../templates/project/coordination/BRIEF.md). [V: briefs A–BE de RP2]
- Dos agentes nunca editan a la vez el mismo archivo, la misma incidencia ni la misma página. [V]
- El brief se escribe como diferencia respecto al handoff para no repetir contexto. [P: auditoría
  de cuota 06/12]
- Antes de delegar: `forja quota check <agente>`; código 0 para lanzar. [V la consulta; P la regla
  de usar el código de salida]

### Capacidades reales de delegación (comprobadas el 06/12/2026)

| Dirección | Mecanismo | Estado |
| --- | --- | --- |
| Claude → Codex | Plugin `codex` de Claude Code (`codex:rescue`, tareas de `codex-companion`) | [V] RP2 y CallejeroCAT |
| Claude → Codex | `codex exec` desde la shell de Claude, que permite fijar `-m` y `-c model_reasoning_effort=…` | [V] CallejeroCAT 06/12 |
| Codex → Claude | Ningún mecanismo configurado: `claude` no está en PATH ni hay servidor MCP de Claude en `~/.codex/config.toml`. Descartado por el responsable (D-009): no se construye | No aplica |
| Ambos | Archivos: brief en la carpeta de coordinación, informe del bloque, handoff | [V] |

**Asimetrías y limitaciones verificadas**

- El sandbox de Codex lanzado desde Claude **no puede escribir el índice Git compartido** de un
  worktree: deja los cambios sin commit y el integrador revisa y hace el commit con la línea
  `Implemented by Codex, reviewed and committed by Claude.` [V RP2 05/12]
- La delegación desde Claude **hereda el modelo y el razonamiento globales** de
  `~/.codex/config.toml` (el plugin envía `model: null`). Con `gpt-6.2-astra` + `ultra` una tarea
  puede agotar la ventana de 5 h en minutos. Fijar modelo y esfuerzo por encargo cuando el
  mecanismo lo permita. [V auditoría 06/12]
- Desde Claude, Codex corre con `approval_policy=never`; desde VS Code, con revisión automática de
  aprobaciones (guardian), que consume cuota adicional. [V auditoría 06/12]
- Codex no escribía en Jira ni Confluence en RP2 por política del proyecto, no por capacidad. [V]
- Codex no lanza a Claude (decisión D-009). Codex coordina por archivos y el responsable lanza a
  Claude. FORJA se trabaja desde FORJA; el resto, desde Claude.

## 4. Comunicación

Solo mecanismos existentes: brief, informe del bloque (máximo de líneas fijado en el brief),
handoff del proyecto, mensajes de commit y, cuando existe, la carpeta de coordinación fuera de Git
(sin datos personales). No se construye un sistema de mensajería. [V]

## 5. Ramas, worktrees e integración

- Cada agente trabaja en su worktree y en una rama de bloque nueva desde `main`. [V]
- El integrador revisa el diff completo, ejecuta las pruebas y integra con `git merge --no-ff`
  según [GIT-WORKFLOW.md](GIT-WORKFLOW.md). [V]
- No se incorporan automáticamente cambios de otra rama. Las alternativas descartadas con valor
  histórico se conservan en su rama. [V la regla; P la conservación sistemática]

## 6. Revisiones cruzadas

- Una ronda acotada; cada hallazgo con gravedad y una prueba que lo reproduce; sin bucles de
  revisión. [V RP2]
- Revisión en solo lectura y, si es posible, con un modelo y esfuerzo moderados. [P auditoría]
- Un autorrevisor no es independiente: decláralo (RP2 lo hizo en su informe de revisión). [V]
- No activar el *review gate* del plugin de Codex: puede encadenar revisiones y agotar límites. [P]

## 7. Cuota y continuidad

- Consultar antes de lanzar y vigilar durante bloques largos (`forja quota status`). [V]
- Reserva de QA de Codex: su cuota restante nunca baja del 10 % en ninguna ventana; configurable
  en FORJA. [V decisión del responsable 03/12, implementada en FORJA]
- RP2 añadió: no lanzar bloques nuevos si alguna ventana de Codex supera el 80 % usado. Política
  del proyecto, no global. [V en RP2]
- Serializar encargos cuando la ventana de 5 h supere el 50 %. [P auditoría]
- Si un agente se queda sin cuota, el otro asume los bloques desbloqueados tras comprobar que no
  hay trabajo concurrente, con el handoff actualizado. Sin créditos de pago. [V regla RP2]
- Un dato de cuota desconocido o antiguo no autoriza a lanzar trabajo. [V en FORJA]

## 8. Bloqueos

Si falta un dato, una prueba real o una decisión: el criterio queda pendiente, se nombra en el
informe y en el handoff, y se sigue con lo desbloqueado. Nunca se presenta un resultado sintético
como validación real. [V]

## 9. Contexto

- AGENTS.md contiene lo normativo; el detalle va en documentos enlazados que se leen cuando hacen
  falta. [P auditoría: el contexto fijo crecía con cada brief]
- El handoff es cronológico, con lo hecho, lo publicado, lo pendiente y las decisiones. [V]
- Investigaciones y diagnósticos amplios, preferentemente en Claude; Codex para implementación y
  pruebas acotadas. [P auditoría]

## 10. Evidencias

- Apartado Validation de cada commit, con resultados reales. [V]
- El proyecto decide dónde acumula la evidencia (RP2: `docs/dev/EVIDENCIAS.md`). [V]
- Distinguir implementado, verificado, pendiente de verificación y pendiente de decisión. [V]
