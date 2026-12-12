# Changelog

## v0.6.0 · estable (12/12/2026)

Ingeniería unificada (orden de Dirección del 12/12/2026): FORJA absorbe OpenSpec y pasa a ser el
único sistema de ingeniería. [Notas de versión](docs/RELEASE-v0.6.0.md) ·
[Ciclo de ingeniería](docs/ENGINEERING.md) · [Decisiones D-032–D-036](docs/DECISIONS.md)

- **`forja change`**: `new`, `list`, `show`, `instructions`, `status`, `validate` (estricta),
  `plan`, `sync` y `archive` sobre OpenSpec interno; `forja openspec --` como escape de
  diagnóstico.
- **`forja setup`**: instala o comprueba OpenSpec 2.2.0 fijado con lockfile en `FORJA_HOME`
  (`npm ci --ignore-scripts`); telemetría y comprobación de actualizaciones desactivadas.
- **Autoridad única del avance:** las casillas `(forja: ID)` de `tasks.md` se proyectan desde
  SQLite con `sync`, sin desmarcar ni sobrescribir conflictos; `archive` exige validación, cola
  terminada y casillas cerradas.
- **`forja adopt`**: adopción, actualización y migración deterministas e idempotentes (nuevo,
  proyecto con OpenSpec, proyecto con FORJA y OpenSpec); skill única `forja` para Claude Code y
  Codex; las skills de OpenSpec solo se retiran si son idénticas a las generadas; los bloques
  anteriores se preservan literalmente en `docs/FORJA.md`.
- **Medición:** `forja mission start` y desglose del trabajo por clase (motor, ejecutores,
  coordinador, persona, espera de cuota) en `status` y `report`.
- **Normativa:** `docs/ENGINEERING.md` canónico, ADOPTION, MISSIONS y COLLABORATION
  simplificados, `docs/ROADMAP.md`, D-032–D-035 (sustituye «OpenSpec no se modifica ni se
  sustituye»), plantillas deterministas.
- Las pruebas son herméticas respecto a la guarda de recursión (`tests/__init__.py`).

## v0.5.1 · estable (12/12/2026)

- Dirección acepta el cierre de la retirada de DW Forge. Se cierra **DEF-09** con la
  recuperación de A1 verificada. El expediente conserva el historial y los límites del
  cotejo de las ACL anteriores al incidente.
- El ejecutable declara `forja 0.5.1`. El backlog registra como mejoras futuras la medición
  del trabajo directo del coordinador y el ETA inicial sin histórico comparable.

[Notas de versión](docs/RELEASE-v0.5.1.md) · [DEF-09](docs/BACKLOG.md#defectos-cerrados)

## v0.5.0 · estable (12/12/2026)

Fin de la construcción fundacional (orden de Dirección del 12/12/2026). FORJA queda liberado
para trabajo real. [Notas de versión](docs/RELEASE-v0.5.0.md) ·
[Decisiones D-022–D-029](docs/DECISIONS.md) · [Backlog](docs/BACKLOG.md)

- **Claude como ejecutor automático** (`executor: claude`): `claude -p` bajo el supervisor
  común. Antes de cada lanzamiento se verifica con `claude auth status` que se usa la
  suscripción, se rechazan los entornos de API, el perfil es `--restricted` sin MCP ni bypass
  y las herramientas de comandos solo se admiten con patrón. Concesión `--allow-claude`.
- **Coordinación bidireccional:** `forja mission coordinator` con compare-and-swap por revisión.
  Codex coordina a Claude y viceversa sin Dirección (sustituye D-009).
- **`forja mission drive`:** ciclos finitos encadenados que esperan la renovación de cuota.
- **Política de recursos por misión:** `reserve_percent` y `reserve_priority`. Un bloqueo por
  cuota solo detiene su tarea.
- **ETA** en `status` (esquema `forja.mission-status/2`) y en `report`.
- **Guardas:** un intento no abre ciclos, y los intentos no heredan la sesión del Claude padre.
- **Esquema SQLite v2** con migración, copia previa e `integrity_check`.
- **Quota Monitor:** tolera una caché de solo lectura sin relanzar `/usage`.
- **Normativa:** auditoría de restricciones, proporcionalidad, adopción sin pilotos, A1
  ampliado y retirada de DW Forge preparada.

## v0.5.0-rc.1 · candidata local (aceptada el 12/12/2026; sustituida por v0.5.0)

El tag `v0.3.0` y la candidata local `v0.4.0-rc.1` (base `02993fc`) declaraban
`0.3.0` en Python y en `forja --version`. La unificación integrada en `15fcfd6`
heredó esa versión del código. Esta candidata alinea el identificador de Python y
de la CLI en `0.5.0rc1` (PEP 440) con el nombre documental `v0.5.0-rc.1`.
Las referencias históricas conservan sus nombres. [Cierre de la unificación](openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/HANDOFF-DIRECCION.md)

- **Motor de misiones locales.** Una cola SQLite por misión, dependencias, ciclos finitos,
  admisión de Codex con cuota y concesión explícita, tareas shell en Windows y cierre
  manual para Claude y personas. Incluye pausa y drenaje, recuperación de intentos,
  referencias con SHA-256 e informes de estado.
- **Estabilización del motor.** Los informes sueltan la lectura de SQLite antes de
  consultar archivos. El ejecutor revalida insumos antes de arrancar y tras recoger
  salidas. Se corrige la señal de salida normal en Windows y el timeout no idempotente
  con árbol cerrado requiere reconciliación (`blocked/effect_uncertain`, código de ciclo
  2). Se valida `quota_policy` antes de guardar la base y se reserva `all` para el
  selector de nuevas tareas Codex.
- **Validación.** A2 superó los siete criterios de obsolescencia y recuperación. A1
  acreditó independencia funcional para el recorrido Python instrumentado. La prueba
  de aislamiento del sistema operativo sigue inconclusa y la E/S nativa de Codex
  queda fuera del alcance del ensayo.

[Instalación y actualización](docs/ADOPTION.md#instalación-y-actualización-del-ejecutable) ·
[Operación y rollback](docs/MISSIONS.md) ·
[Matriz, pruebas, limitaciones e inventario](docs/RELEASE-v0.5.0-rc.1.md)

## v0.4.0-rc.1 · candidata, sin publicar (08/12/2026)

Reclasificada por Dirección: antes «v0.3.1 candidata». El alcance supera un parche. La v0.4.0
estable queda reservada hasta completar la validación operativa en el Sprint 3 de RP2. Los commits,
las referencias y las evidencias de la misión conservan el nombre original (`fix-unico-0812`, «v0.3.1»).

FIX único de los doce puntos de la revisión de Dirección (cambio OpenSpec `fix-unico-0812`).
Misión coordinada por Claude Code (Opus 5.5). Codex (`gpt-6.2-sol`) hizo seis revisiones
independientes, las pruebas del piloto, la adopción limpia y el relevo a ciegas. Integrada solo
en local; queda pendiente de validación operativa en el Sprint 3 de RP2 y de la decisión de
Dirección sobre el mecanismo Git de Codex.

- **Normativa** (COLLABORATION, GIT-WORKFLOW, D-014 a D-020):
  - coordinador vigente intercambiable;
  - reglas de publicación con preferencia de Codex y relevo de Claude;
  - la capacidad técnica no es autoridad;
  - «Misión activa» como estado único; reservas con liberación explícita;
  - debate con propuestas independientes, autonomía para tomar bloques y validación
    experimental;
  - niveles de conocimiento L0–L3, fuentes canónicas, persistir cuando se adquiere y sesiones
    flexibles;
  - trazabilidad en los commits.
- **Seguridad:** reglas globales de Codex saneadas (73 de 104 retiradas, v5 aprobada por la
  revisión 4), con copia y restauración fuera de Git.
- **Piloto Git** (`docs/PILOTO-GIT.md`):
  - las reglas de proyecto con `allow` se descartan;
  - el perfil de permisos A3 escribe dentro del sandbox, pero la revisión de seguridad 5 lo
    rechazó; rige la contingencia del integrador;
  - la publicación sin presencia sigue sin aceptarse.
- **Plantillas y adopción:**
  - HANDOFF, BRIEF, REVIEW, AGENTS (L0), CLAUDE y FORJA.md actualizadas;
  - registro central con RP2 adoptado en v0.3.0;
  - actualización idempotente comprobada (O15 y O14b);
  - preflight de permisos y de `core.hooksPath`.
- **Conocimiento:** K-001 y K-014 rectificados; K-009 resuelto; K-017 a K-023, con K-021
  (límite de 32 KiB de AGENTS.md en Codex) validado por el experimento E06.

## v0.3.0 · 06/12/2026

Protocolo universal de adopción: «Implementa FORJA en este proyecto» funciona igual en Claude Code y
en Codex. Misión coordinada por Claude Code (Opus 5.5), con revisión y pruebas de Codex
(`gpt-6.2-sol`); integración y publicación autorizadas por el responsable.

- `docs/ADOPTION.md` reescrito como protocolo canónico: diez pasos, modos inicial, interrumpido y
  actualización, bloques delimitados `forja:start <id>`/`forja:end <id>`, precedencia de las reglas
  del proyecto, OpenSpec sin reinicializar proyectos existentes y lista de proyectos en espera.
- Descubrimiento: bloque `templates/global/forja-discovery.md` instalado en `~/.claude/CLAUDE.md` y
  `~/.codex/AGENTS.md` con copia previa (D-011).
- Plantillas: registro `docs/FORJA.md`, «Misión activa» en el handoff, bloques `agents` y `claude`
  (D-012). COLLABORATION.md: continuidad y transferencia de la coordinación. D-013 aclara D-009.
- Validado en proyectos desechables con sesiones nuevas de ambos agentes
  (`openspec/changes/archive/2026-12-06-adopcion-universal-0612/validation.md`). Especificación
  vigente `openspec/specs/forja-adoption/spec.md`. Conocimiento K-014 a K-016.

Limitaciones abiertas:

- Sin probar en sesiones interactivas (VS Code, TUI): las pruebas usaron `claude -p` y `codex exec`.
- Sin probar: misión iniciada por Claude y continuada por Codex por archivos, relevo por
  agotamiento de cuota y OpenSpec con skills de un solo agente.
- En el sandbox de Codex no hay commit, ni cuota de Claude, ni App Server (K-014): el integrador
  confirma sus cambios.
- Ningún proyecto real ha adoptado FORJA todavía; RP2, NensGo, BrunoMath y CallejeroCAT siguen en
  espera.

## v0.2.0 · 06/12/2026

Lectura automática de la cuota de Claude. Misión ejecutada por Claude Code (Opus 5.5); decisión
del responsable D-010.

Incluye:

- Quota Monitor lee la cuota de Claude con el comando local `/usage` de Claude Code
  (`claude -p /usage --output-format stream-json`, objeto estructurado `usage_report`), sin
  inferencia, sin shell y en un proceso aislado: sin herramientas, plugins, MCP ni sesión guardada.
  Ventanas de 5 h y semanal, y límites específicos de modelo cuando el servidor los informa.
- Fuentes de Claude: `/usage` bajo demanda, statusline complementaria y última observación válida
  como respaldo, con su antigüedad y el error de actualización. Caché con intervalo mínimo
  (300 s) y tiempo límite (30 s); `--offline` no lanza ningún proceso.
- Salvaguarda: cualquier indicio de inferencia en la respuesta desactiva la fuente hasta revisarla.
- `forja quota doctor` comprueba Claude Code y `/usage`; la statusline pasa a aviso.
- Localización del binario de Claude Code aunque no esté en PATH (`FORJA_CLAUDE_BIN`,
  `~/.local/bin`, extensión de VS Code).
- OpenSpec: cambios `quota-monitor-0612` y `claude-usage-quota-0612` archivados; especificación
  vigente en `openspec/specs/quota-monitor/spec.md`.
- Conocimiento K-012 y K-013; decisión D-010.
- 63 pruebas automatizadas (unittest).

Limitaciones abiertas:

- `usage_report` es experimental: si cambia de forma, la consulta falla de forma visible y se usa
  el respaldo.
- Requiere autenticación de claude.ai con plan y sin facturación por uso.
- Los límites específicos de modelo no se han observado en real (el plan Pro no los informa).
- `doctor` lanza siempre una consulta real; dos ejecuciones simultáneas pueden lanzar dos.
- La ejecución de la statusline por Claude Code sigue sin comprobarse (tarea 3.3, archivada sin
  cerrar).
- Siguen abiertas de v0.1: adopción en un proyecto real, trazabilidad de agentes por commit
  (K-009) y la rama vacía `docs/release-v0.1`.

## v0.1.0 · 06/12/2026

Primera versión. Misión inicial ejecutada por Claude Code (Opus 5.5).

Incluye:

- Repositorio Git local con identidad del responsable, `merge.ff=false` y flujo Git canónico.
- OpenSpec 2.2.0 con configuración curada y el cambio `quota-monitor-0612` (activo: falta la
  tarea 3.3).
- Quota Monitor: `forja quota status [--json] [--offline]`, `check claude|codex [--qa]`,
  `doctor`, `forja statusline [install|uninstall|status]`. Codex por App Server
  (`account/rateLimits/read`) con respaldo JSONL; Claude por la statusline nativa.
- Metodología Claude–Codex con prácticas verificadas y propuestas diferenciadas.
- Plantillas de proyecto (AGENTS.md, CLAUDE.md, OpenSpec, brief, revisión, handoff) y guía de
  adopción.
- Conocimiento transversal (K-001…K-011) y decisiones (D-001…D-008).
- 46 pruebas automatizadas (unittest).

Limitaciones abiertas:

- La extensión de VS Code de Claude Code no ejecutó la statusline durante la misión; falta
  comprobarla en la CLI interactiva. Hasta entonces la cuota de Claude es `unknown`.
- Codex no lanza a Claude: descartado por el responsable (D-009).
- Ningún proyecto ha adoptado aún FORJA; la guía de adopción solo se probó en un proyecto
  desechable.
- Trazabilidad de agentes y modelos por commit: pendiente de investigación (K-009).
- Modelo global de Codex: era `gpt-6.2-astra` + `ultra` (causa de consumo según la auditoría del
  06/12) y pasó a `gpt-6.2-sol` + `high` el 06/12 a las 16:58, fuera de FORJA. Las delegaciones
  desde Claude heredan el valor vigente; `forja quota status` lo muestra.
