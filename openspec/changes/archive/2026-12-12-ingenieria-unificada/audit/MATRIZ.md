# A1 · Auditoría de OpenSpec y FORJA para v0.6.0

Misión `ingenieria-unificada`, bloque A, base `c2f5ef3`. Auditoría estática: no ejecuté comandos,
pruebas ni consultas a SQLite. Rutas relativas al repositorio.
**Claves:** `INV:x` = clave de `evidence/A0-INVENTARIO.json`; `SK/x` = `.claude/skills/x/SKILL.md`
(la copia de `.agents/skills/` es idéntica: `INV:skills`); `CFG` = `openspec/config.yaml`;
`ADOP`, `MIS`, `COL` = `docs/ADOPTION.md`, `docs/MISSIONS.md`, `docs/COLLABORATION.md`.

## 1. Matriz de capacidades

La columna Destino es propuesta de esta auditoría, pendiente de la decisión del bloque C.

| Capacidad | Responsable actual | Destino en FORJA | Duplicación | Acción |
| --- | --- | --- | --- | --- |
| CLI | `forja quota`, `statusline`, `mission` (`forja/cli.py`, `forja/mission/cli.py`); `openspec` aparte (`INV:commands.(raíz)`) | `forja change` como única interfaz (`proposal.md`, D) | Dos CLI de operación (`AGENTS.md`, «Comandos») | Encapsular |
| Versiones y dependencias | OpenSpec 2.2.0 global por npm, Node ≥22.20.0, 13 dependencias directas (`INV:openspec`); FORJA solo biblioteca estándar (D-002) | Versión exacta fijada y comprobada por FORJA | La versión se anota a mano (`AGENTS.md`, `templates/project/docs/FORJA.md`); no vi `package.json` ni lockfile en la raíz | Encapsular |
| Licencia | OpenSpec MIT, © 2025 FISSION AI INC (`INV:openspec.license_head`) | Aviso de terceros si se distribuye o copia | No hay | Conservar |
| Especificaciones vigentes | `openspec/specs/`, 9 capacidades (`INV:specs`) | Mismo formato y ruta, gobernados por FORJA | `docs/` repite normas de las specs (p. ej. `ADOP` §6 y `forja-adoption`) | Conservar |
| Propuestas | `proposal.md`, creado con `openspec-propose` (`SK/openspec-propose`) | Primer artefacto del cambio, proporcional al riesgo | Alcance y fuera de alcance repetidos en «Misión activa» (§2) | Reutilizar |
| Diseños | `design.md`, opcional según el esquema (`SK/openspec-propose`, paso 6b) | Igual; decisiones transversales en DECISIONS | Posible con `docs/DECISIONS.md` | Reutilizar |
| Tareas | `tasks.md` (casillas) y tabla `task` de SQLite (`forja/mission/db.py`) | SQLite rige; `tasks.md` es proyección | Sí (§2, E1) | Integrar |
| Validación | `openspec validate --all --strict` (`INV:repo_state.validate_all`); pruebas unittest aparte | Puerta de `forja change` antes de integrar y archivar | No con las pruebas: comprueban cosas distintas | Encapsular |
| Sincronización de specs | Fusión hecha por el agente (`SK/openspec-sync-specs`) o por `openspec archive` (`references/without-skills.md`) | Una sola vía, determinista: la del `archive` de la CLI | Dos implementaciones de la misma fusión | Encapsular |
| Archivo | `SK/openspec-archive-change` mueve con `mv`; la CLI tiene `archive` (`INV:commands.archive`) | `forja change archive`: misión drenada, evidencias cotejadas, `archive` de la CLI | Cierre de misión y archivo del cambio van por separado | Encapsular |
| Skills de Claude | 7 skills en `.claude/skills/`, idénticas a las generadas (`INV:skills_vs_generated`) | Una skill de FORJA | Copia exacta en `.agents/` | Sustituir |
| Skills de Codex | 7 skills en `.agents/skills/` más `.openspec-target`, idénticas | La misma skill de FORJA | Igual | Sustituir |
| Configuración por proyecto (`config.yaml`) | `CFG` y plantilla: contexto, reglas y guías de apply/archive | La conserva el proyecto; FORJA la lee y la aporta | El contexto resume `AGENTS.md` y está desfasado (§3, C9) | Conservar |
| Plantillas | `templates/project/` (FORJA) y `openspec templates` del paquete (`INV:commands.templates`) | Plantillas de proyecto de FORJA; las de artefactos, las del paquete | Sin duplicado de artefactos; `config.yaml` se genera y después se sustituye (`ADOP` §6) | Integrar |
| Integraciones existentes | Ninguna en código: sin coincidencias de `openspec` ni `tasks.md` en `forja/`; solo documental (`ADOP` §6) | Adaptador en `forja/` que llama a la CLI | Adopción de dos sistemas (`proposal.md`, Why) | Integrar |
| Motor de misiones | `forja mission` (`MIS`) | Motor único, vinculado al cambio | No hay otro motor; `openspec-apply-change` es un segundo bucle de ejecución | Conservar |
| SQLite | Tareas, intentos, dependencias, evidencias, eventos (`db.py`; `AGENTS.md` regla 10) | Autoridad única del estado operativo | Con `tasks.md` y el handoff (§2) | Conservar |
| Handoffs y «Misión activa» | `handoffs/`, un archivo por misión (`handoffs/README.md`) | Autoridad, alcance y reservas; sin estado de tareas | Con SQLite y `proposal.md` (§2) | Conservar |
| Estados y evidencias | SQLite (`pending`…`cancelled`, `state.py`; SHA-256); casillas; estados de artefacto por existencia de archivo (`INV:repo_state.status_all`); commits | SQLite para ejecución; artefactos calculados; evidencia referenciada | Sí (§2) | Integrar |
| Protocolos de adopción | `ADOP` (incluye OpenSpec, §6) y `openspec init`/`update` | Un protocolo; FORJA prepara `openspec/` con `init --tools none` | Dos adopciones | Integrar |
| Instrucciones (`openspec instructions`) | Contrato JSON con plantilla, reglas y contexto (`INV:repo_state.instructions_tasks`, `instructions_apply`) | Entrada interna de `forja change` y de los briefs | Su `instruction` de tareas exige marcar casillas | Reutilizar |
| Esquemas (`schema`) | Solo `spec-driven` del paquete (`INV:repo_state.schemas`); `schema` es experimental (`INV:commands.schema`) | Usar `spec-driven`; no exponer `schema` | No hay | Reutilizar |
| `store`, `workset` | OpenSpec (`INV:commands.store`, `workset`); no vi uso en el repositorio | No exponer; la skill de FORJA no los menciona | `store` añadiría una segunda raíz de specs | Eliminar por redundancia |
| `view` | Panel interactivo (`INV:commands.(raíz)`) | No exponer; estado con `forja` | Con `forja mission status` | Eliminar por redundancia |
| `context`, `doctor` | `openspec-propose` usa `context`; `doctor` sin uso visto | `context` interno; `doctor` fuera de la interfaz | `doctor` comparte nombre con `forja quota doctor`, con otro objeto | Encapsular |
| `feedback` | Envía comentarios sobre OpenSpec (`INV:commands.(raíz)`) | No exponer: es salida al exterior | No hay | Eliminar por redundancia |
| Telemetría | OpenSpec; alcance no comprobado. A0 fijó `OPENSPEC_TELEMETRY=0` y `DO_NOT_TRACK=1` (`validation/a0_inventario.py`) | Desactivada siempre por el adaptador | No hay | Encapsular |

«Eliminar por redundancia» significa quitarlo de la interfaz y de las skills, sin parchear el paquete.

## 2. Estados duplicados

| Id | Registros | Ejemplo del repositorio |
| --- | --- | --- |
| E1 | Casillas de `tasks.md` ↔ tareas SQLite | A0 tiene resultado vigente en la cola (handoff de tarea A1, referencias 2 y 3), pero `tasks.md:7` sigue en `- [ ]` |
| E2 | Lista resumida ↔ plan real | `archive/2026-12-12-estabilizacion-v050/tasks.md`: 10 líneas, todas `[x]`; `INFORME-FINAL.md` (corte en evento 180): 51 tareas, 35 completadas, 12 canceladas, 1 fallida |
| E3 | Progreso `openspec list`/`apply` ↔ `forja mission status` | `INV:repo_state.list_changes`: 0 de 12; las 12 casillas agrupan más tareas de cola (`tasks.md:26-27`: dos IDs por casilla) |
| E4 | Artefacto «done» ↔ trabajo hecho | `INV:repo_state.status_all`: artefacto `tasks` = `done` con 0 de 12 casillas y sin `specs` ni `design` |
| E5 | Reservas en «Misión activa» ↔ `write_root` de SQLite ↔ `proposal.md` | La tabla del handoff reserva `audit/` para A1; `CFG` (`rules.proposal`) pide además reservas en la propuesta. La actual remite al handoff |
| E6 | Coordinador en handoff ↔ eventos SQLite | `handoffs/2026-12-12-ingenieria-unificada.md:16`, «registrado también en SQLite» (doble registro previsto, D-024) |
| E7 | Cierre de misión ↔ archivo del cambio ↔ informe | `handoffs/2026-12-11-estabilizacion-v050.md`: «Ninguna» y resumen; el cambio se archiva aparte con su `INFORME-FINAL.md` |
| E8 | Evidencia en SQLite ↔ «Validation» ↔ handoff | `CFG` (`rules.tasks`) exige la evidencia en commits y handoff; A0 ya la tiene con SHA-256 en la cola |

Regla propuesta para E1–E3: correspondencia explícita `(forja: ID[, ID])`; casilla marcada solo si
todas sus tareas vigentes están completadas; las canceladas se resuelven por su sustituta
declarada; una diferencia manual se informa y no se sobrescribe. `tasks.md:3-4` anuncia
`forja change sync`, que **todavía no existe** (`forja/mission/cli.py` y `forja/cli.py`).

## 3. Instrucciones contradictorias

| Id | FORJA | OpenSpec (o texto desfasado) |
| --- | --- | --- |
| C1 | `AGENTS.md` regla 10: «SQLite rige los estados de las tareas e intentos de la cola»; `tasks.md:4`: «no se marcan a mano» | `SK/openspec-apply-change`: «Update task checkbox immediately after completing each task»; `INV:…instructions_tasks`: «The apply phase parses checkbox format» |
| C2 | `ADOP` §6: «**nunca** ejecutes `openspec init` ni `openspec update` en el proyecto» | `SK/openspec`: «Tell the user they can install it with `openspec config profile`, then `openspec update`» |
| C3 | `AGENTS.md` regla 5: configuraciones globales «solo con copia previa» | El mismo `openspec config profile` cambia la configuración global (`INV:commands.config`: solo ámbito `global`) sin pedir copia |
| C4 | D-022: ejecución desatendida y misiones completas autorizadas | `SK/openspec-propose`: «Wait for a new user request»; `apply`: «pause and wait for guidance»; `update`: «Confirm every edit with the user before writing» |
| C5 | `AGENTS.md`: «una tarea sencilla no necesita la ceremonia de una misión compleja» | `SK/openspec-propose`: «Create every artifact in the required set» (solo `design` es condicional) |
| C6 | `CFG` (archive): «comprobar que las tareas marcadas tienen evidencia real» | `SK/openspec-archive-change`: «Don't block archive on warnings»; permite «Archive without syncing» |
| C7 | `proposal.md` (D): el usuario no invoca OpenSpec ni lo instala | `SK/openspec`: «Use when the user asks for OpenSpec work»; `AGENTS.md` y `templates/project/AGENTS.md` mandan usar `openspec-propose` |
| C8 | `proposal.md` (C, D): absorber OpenSpec | `docs/OPENSPEC-PRACTICES.md`: «no se modifica ni se sustituye» |
| C9 | D-023 sustituye D-009; D-024 modifica D-013 | `CFG`: «D-009 y D-013 siguen vigentes». `openspec instructions` lo inyecta hoy como contexto obligatorio (`INV:…instructions_tasks`) |

Otras incoherencias:

- `openspec/specs/forja-adoption/spec.md` exige relevo «sin canal de ejecución de Codex hacia
  Claude», contrario a D-023. Entra en los deltas de `forja-adoption`.
- `SK/openspec` enruta a skills no instaladas (`new`, `continue`, `ff`, `verify`, `bulk-archive`,
  `onboard`); `INV:generated_init_claude_codex` confirma 6 flujos sin añadir.

## 4. Licencia y distribución

El inventario acredita «MIT» y las tres primeras líneas de `LICENSE`; **el texto completo no se ha
comprobado** (fuera del alcance de lectura de este intento). Según las condiciones estándar de MIT,
permite usar, copiar, modificar, distribuir y sublicenciar, también en repositorios privados,
conservando el aviso de copyright y de permiso en las copias o partes sustanciales, sin garantía.
Las licencias de las dependencias directas y transitivas: **no comprobadas**.

| Alternativa | Implicación de licencia | Implicación técnica |
| --- | --- | --- |
| Dependencia interna gestionada (FORJA fija versión y la instala) | Sin redistribución: npm trae paquete y aviso | Requiere Node ≥22.20.0 y red en la instalación; excepción a D-002, que pide decisión nueva |
| Encapsulado y distribución propia (copiar el paquete en FORJA o su release) | Incluir `LICENSE` de OpenSpec y revisar las licencias de cada dependencia copiada | Repositorio más pesado; FORJA asume las actualizaciones. `openspec install` ofrece un binario sin Node (`INV:commands.install`), no probado |
| Nativo parcial (reimplementar en Python) | Reescritura propia a partir del formato: sin obligación previsible; si se copian plantillas o textos de `instruction`, conservar el aviso | Hay que reproducir el análisis de deltas, la validación estricta y la fusión, y mantener la compatibilidad |

## 5. Riesgos y datos desconocidos

| Id | Riesgo o dato | Estado |
| --- | --- | --- |
| R1 | Las evidencias en SQLite apuntan dentro de la carpeta del cambio (A0: `openspec/changes/ingenieria-unificada/evidence/`); archivar la mueve. `MIS` trata la referencia perdida como bloqueo `evidence`. Archivar solo con la cola drenada | Efecto sobre `handoff` tras archivar: no comprobado |
| R2 | Archivar rompe rutas escritas: D-028 aún cita `openspec/changes/cierre-fundacional/`; `tests/test_a1_trace.py` y `test_a2_run.py` dependen de una ruta de archivo | Comprobado por lectura |
| R3 | `validate --all --strict` devuelve 1: el cambio no tiene deltas (`INV:repo_state.validate_all`). Lo resuelve DIS | Comprobado |
| R4 | El ejecutor `shell` rechaza shims `.cmd` (`MIS`): el adaptador debe llamar `node <paquete>/bin/openspec.js`, como hace A0 | Comprobado por lectura; la localización portable del paquete está por diseñar (A0 solo busca en `%APPDATA%\npm`) |
| R5 | El JSON y los textos de la CLI son el contrato del adaptador; una versión nueva puede cambiarlos. Fijar versión y probar el contrato | Estabilidad entre versiones: no comprobada |
| R6 | Telemetría, comprobación de actualizaciones y red en cada comando | No comprobado |
| R7 | Migración de proyectos con skills `openspec-*` propias o modificadas: retirarlas choca con «Nada se sobrescribe ni se borra» (`ADOP`). Retirar solo las de hash idéntico al generado, con respaldo | Estado en RP2 o CallejeroCAT: no comprobado |
| R8 | Proyectos con otra versión de OpenSpec, esquema propio o `store:` | No comprobado |
| R9 | `openspec archive --yes` y `--no-validate` permiten saltar confirmaciones y validación (`INV:commands.archive`): `forja change` debe comprobar antes y no ofrecer `--no-validate` | Ejecución real de `archive --json`: no comprobada |
| R10 | La base SQLite es privada y local (`MIS`): en otro equipo, `tasks.md` es lo único versionado del progreso; la proyección debe confirmarse en Git | Comprobado por lectura |

## 6. Recomendación

1. **Dependencia interna gestionada y encapsulada**: versión exacta 2.2.0 con lockfile en la instalación central, llamada solo por `forja change` vía `node`, telemetría desactivada.
2. **Nativo solo en lo que es de FORJA**: sincronizar `tasks.md` desde SQLite, puertas de archivo (cola drenada, evidencias, validación) y proporcionalidad.
3. Reutilizar formato, `instructions`, `validate` y `archive`; no reimplementar la fusión ni distribuir una copia.
4. Una skill de FORJA sustituye a las 7+7; proyectos nuevos con `openspec init --tools none` (`INV:generated_init_none`).
5. Registrar la decisión (excepción a D-002) y corregir en esta versión C8, C9 y la spec `forja-adoption`.

Motivo: evita rehacer análisis y fusión ya disponibles (9 de 9 specs vigentes validan, `INV:…validate_all`) y deja
a Dirección una sola interfaz. Revisar si Node resulta un obstáculo real o el contrato de la CLI cambia.
