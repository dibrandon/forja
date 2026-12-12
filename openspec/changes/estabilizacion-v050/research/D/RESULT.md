# Resultado D

**Estado** · COMPLETADO como investigación de §7. La automatización de Claude queda pendiente de autorización y ensayo.

**Base SHA del encargo** · `31efd084ac1e4535f814c4f5b96b59c027c545b7`.

**Git observado** · `feat/estabilizacion-v050`, HEAD `15b5ed7a0406e5b4ec69b365c00af0454d774efa`, `main` local `15fcfd6731494165f7648782d03fedf2fcb155d0`. La comparación base–HEAD para `forja/mission`, `forja/quota` y los documentos `MISSIONS`, `DECISIONS` y `COLLABORATION` salió vacía. `git diff --cached --name-status` no listó cambios preparados. El estado global del árbol quedó sin acreditar: `git status --short --branch` devolvió `fatal: this operation must be run in a work tree`. La comprobación con el worktree explícito desde la raíz devolvió `fatal: cannot come back to cwd: Permission denied`.

**Archivos entregados**

- `openspec/changes/estabilizacion-v050/research/D/PROPUESTA.md`
- `openspec/changes/estabilizacion-v050/research/D/RESULT.md`

## Trabajo y conclusión

- [HECHO] Se contrastaron la orden §7, «Misión activa», D-009/D-013/D-021, Quota Monitor y los ejecutores vigentes con documentación oficial de Anthropic. Se verificó el SHA-256 de P0 contra el handoff (`60ac422b5aad2c479063106ae2a4cd6f5825e7e6b69594dce070d2422f7522ec`). P0 y V.2 aportan antecedentes operativos del cierre manual y de la lectura de cuota. `openspec/changes/estabilizacion-v050/evidence/P0-PREFLIGHT.md:1–14` @ `082ef69`. `openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/V-RESULTADO.md:1–39` @ `31efd084`.
- [INFERENCIA] El lanzamiento local finito con `claude -p` y cargo a la cuota de suscripción es viable como hipótesis de piloto. La ayuda local acredita la interfaz. Permanecen [NO VERIFICADO] el método de facturación y el gasto efectivos de esa cuenta en un intento, el perfil completo de permisos, la salida de una sesión real, la cancelación del árbol de Claude en Windows, la continuidad real por UUID y la supervisión móvil. Se conservaron las condiciones de ensayo y los límites propuestos en el informe. [Propuesta](PROPUESTA.md)
- [PROPUESTA] Mantener `claude/manual` para la candidata. Si el coste de intervención de la fase E lo justifica, Dirección puede autorizar una excepción limitada a un piloto con datos sintéticos, sin herramientas del agente y con el operador a cargo de cada admisión. La fase D no abrió una sesión de Claude, consultó cuota en vivo, activó Remote Control ni implementó el ejecutor. `quota status` en línea puede ejecutar `-p /usage` y persistir caché. Se usó P0 como evidencia fechada de la ruta existente, sin tratarlo como veredicto actual de admisión. `forja/quota/service.py:97–142` @ `31efd084`.

## Comprobaciones ejecutadas

| Comando o inspección | Resultado observado |
| --- | --- |
| `claude --help` y `claude -p --help` por nombre | PowerShell devolvió `CommandNotFoundException` en los dos casos. Se localizaron dos binarios nativos de la extensión oficial de VS Code, en los directorios 2.1.341 y 2.1.345. |
| `<binario nativo de la extensión 2.1.345> --help` y `<binario> -p --help` | Los dos devolvieron 0. La ayuda anuncia `-p`, `--output-format` (`json`, `stream-json` y `text`), `--json-schema`, `--allowedTools`, `--disallowedTools`, `--tools`, `--permission-mode`, `--permission-prompts`, `--restricted`, `--safe-mode`, `--strict-mcp-config`, `--resume`, `--session-id`, `--no-session-persistence`, `--max-budget-usd` y Remote Control interactivo. Describe la autenticación API de `--bare` y el salto del diálogo de confianza en modo no interactivo. La ayuda no lista `--max-turns`, documentado por Anthropic. La versión anotada identifica el paquete que contiene el ejecutable. |
| `openspec.cmd list --json` | Raíz local del worktree detectada y cambio `estabilizacion-v050` activo. |
| `openspec.cmd validate --all --strict` | 6 aprobados, 0 fallos. |
| `python -X utf8 -m unittest discover -s tests -t .` | 206 pruebas, `FAILED (failures=5, errors=102, skipped=1)`. Fijé `TEMP` y `TMP` en `research/D` para respetar el perímetro. Eso impidió inicializar las bases de prueba que deben quedar fuera de Git (`La base debe quedar fuera de un árbol de Git`). También se observaron `TimeoutExpired` durante la limpieza del Claude simulado y del shim simulado de Codex, además de `WinError 32` al retirar el cwd del fixture Claude. Esta corrida no acredita la suite verde. |
| `python -X utf8 -m unittest tests.test_mission_quota tests.test_model tests.test_claude_statusline` más los cuatro casos de ClaudeUsageTest indicados abajo, en la misma invocación | 36 pruebas, `OK`. Casos añadidos a la selección: `test_reads_structured_report_in_an_empty_directory`, `test_failure_keeps_last_valid_observation_with_error`, `test_inference_disables_the_source` y `test_offline_never_starts_claude`. Usan fixtures y no acreditan una ejecución con el servicio de Anthropic. |

## Dirección e integración

**Decisión técnica** · Usar como candidato el proceso finito de CLI bajo el supervisor existente, que permite mantener los controles en FORJA. La alternativa SDK queda documentada para necesidades que la CLI no cubra.

**Decisión de Dirección** · Mantener manual para la candidata. Si se desea un piloto, aprobar explícitamente la excepción a D-009/D-013, el cambio OpenSpec, perfil, tarea, presupuesto de cuota, límites y operador. Una prueba móvil de sesión manual tendría autorización propia.

**Siguiente paso de integración** · Revisar los dos documentos y repetir la suite en el entorno del integrador con temporales autorizados fuera de Git. La siguiente fase de automatización requiere decisión de Dirección.

**Mensaje de commit propuesto**

```text
docs(stabilization): assess Claude Code as a mission executor

Context: Phase D calls for a read-only assessment before any Claude automation.
Changes: Document subscription billing, quota admission, execution safeguards,
session recovery, mobile supervision, and a bounded pilot proposal.
Validation: Official Anthropic sources, native help, six OpenSpec items and 36
focused tests checked. The full suite did not pass under the task restrictions.
Notes: Manual Claude execution remains the release candidate baseline.
```

## Fuentes oficiales de Anthropic

Fecha de consulta de todas las URL de la tabla · **2026-12-11 (Europe/Madrid)**. Se indica la fecha de actualización cuando la página de referencia la muestra explícitamente.

| Fuente y URL | Consulta | Evidencia utilizada |
| --- | --- | --- |
| [Run Claude Code programmatically](https://code.claude.com/docs/en/headless) | 2026-12-11 | Ciclo `-p`, formatos, esquema, sondeo del resultado, confianza, permisos, `--bare`, señales, reintentos y trabajo de fondo. |
| [CLI reference](https://code.claude.com/docs/en/cli-reference) | 2026-12-11 | Flags, autenticación, límites por turno y estimación, ID de sesión y alcance de búsqueda por ID. |
| [Agent SDK reference, TypeScript](https://code.claude.com/docs/en/agent-sdk/typescript) | 2026-12-11 | Resultado tipado, uso, denegaciones, `interrupt()` y tratamiento de mensajes en cola. |
| [SDKUsageReport](https://code.claude.com/docs/en/agent-sdk/typescript#sdkusagereport) | 2026-12-11 | Contrato experimental de `usage_report`, ventanas, límites nulos y `extra_usage`. |
| [Commands](https://code.claude.com/docs/en/commands) | 2026-12-11 | `/usage`, estadísticas, límites del plan y opciones al llegar al límite. |
| [Use the Claude Agent SDK with your Claude plan](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan) | 2026-12-11 | Actualización publicada 2026-10-30. Suscripción en CLI/SDK, revisión de junio y créditos API enlazados en octubre. |
| [How do usage and length limits work?](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work) | 2026-12-11 | Cuota compartida, ventanas, modelos y excepción de ventana corta según plan. |
| [Manage usage credits for paid Claude plans](https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans) | 2026-12-11 | Cobro por consumo ante agotamiento, recargas y desactivación de créditos de uso. |
| [Monthly API credits](https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-and-team-plans) | 2026-12-11 | Distinción entre crédito de Console y ejecución `-p` con login al plan. |
| [Authentication](https://code.claude.com/docs/en/authentication) | 2026-12-11 | Precedencias y rutas de autenticación de CLI, SDK y proveedores. |
| [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance) | 2026-12-11 | Binario oficial con cuenta del usuario, restricciones de intermediación de credenciales para terceros. |
| [Manage costs effectively](https://code.claude.com/docs/en/costs) | 2026-12-11 | Costes, estimaciones y medidas de control de consumo. |
| [Configure permissions](https://code.claude.com/docs/en/permissions) | 2026-12-11 | Reglas de herramientas, modos y alcance por ruta. |
| [Bash sandboxing overview](https://code.claude.com/docs/en/sandboxing) | 2026-12-11 | Soporte por plataforma y alcance efectivo de los controles de Bash. |
| [Manage sessions](https://code.claude.com/docs/en/sessions) | 2026-12-11 | Persistencia, reapertura, bifurcación y concurrencia sobre una transcripción. |
| [Remote Control](https://code.claude.com/docs/en/remote-control) | 2026-12-11 | Experiencia móvil, requisitos de producto, permisos, notificaciones y dependencia del proceso local. |
| [Claude Code in the cloud](https://code.claude.com/docs/en/claude-code-on-the-web) | 2026-12-11 | VM, cuotas, acceso móvil, traslado de repositorios y `--teleport`. |
| [Manage multiple agents with agent view](https://code.claude.com/docs/en/agent-view) | 2026-12-11 | Supervisión nativa de sesiones en segundo plano y ciclo de vida separado. |
