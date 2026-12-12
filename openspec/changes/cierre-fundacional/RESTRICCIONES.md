# Inventario de restricciones · auditoría del cierre fundacional (orden §4 y §17)

Revisados: AGENTS.md, CLAUDE.md, DECISIONS, COLLABORATION, MISSIONS, GIT-WORKFLOW, QUOTA-MONITOR,
ADOPTION, plantillas de proyecto, OpenSpec, código de `forja/mission` y `forja/quota`, y la
configuración de los agentes. Categorías de la orden: C = control técnico necesario, S =
protección de seguridad, E = protección económica, P = límite real del proveedor, T = temporal
o de piloto, R = autorización humana redundante, X = operativa excesiva, H = histórica sustituida.

## Eliminadas o sustituidas

| Restricción | Dónde | Cat. | Acción |
| --- | --- | --- | --- |
| Codex no lanza a Claude; sin canal | D-009, D-013, D-021, AGENTS §8, COLLABORATION §2.1 y §3.2, plantilla | H/X | Sustituida por D-023 y D-024: lanzamiento mutuo por la cola |
| Claude solo como tarea `manual`; el responsable abre la sesión del otro agente | MISSIONS, COLLABORATION §2.1 | R | Ejecutor `claude` automático; la tarea manual queda opcional |
| «Automatización del lanzamiento de Claude» fuera de alcance | AGENTS §8 | H | Retirada |
| Un bloqueo cualquiera cierra la admisión de todo el ciclo, también la cuota | `store.py` | X | Un bloqueo por cuota detiene solo su tarea |
| Mínimo semanal del 30 % de Codex y excepción del 3 % de Claude como ejemplos operativos | MISSIONS | T | Retirados; la política es por misión (D-025) |
| «Serializar encargos con la ventana de 5 h por encima del 50 %» | COLLABORATION §7 [P] | X | Sustituida por la política por misión |
| Piloto de `claude -p` sujeto a una autorización nueva | INFORME de estabilización, D | T/R | Implementado (orden §7) |
| Pilotos por proyecto o confirmación extra para adoptar | ADOPTION («proyectos en espera»), informe Q2 (GO con condiciones) | R | La invocación de Dirección autoriza (D-022) |
| Driver privado fuera del repositorio para esperar cuota | misión de estabilización | X | `forja mission drive` |
| Tareas 5.5, 6.1 y 6.2 de `fix-unico-0812`, que exigían que Dirección abriese sesiones | OpenSpec | T | Cerradas con el relevo real; cambio archivado |
| Prohibición general de ejecución desatendida y de producción | informes previos | X | Autorizadas dentro del alcance de la misión (D-022) |

## Flexibilizadas

| Restricción | Cat. | Nueva forma |
| --- | --- | --- |
| Reserva QA de Codex del 10 % como límite fijo | E | Valor general por defecto; cada misión fija `reserve_percent` y `reserve_priority` |
| Ceremonia completa para cualquier tarea | X | Proporcionalidad (COLLABORATION §2, AGENTS flujo 2) |
| Concesión por ciclo (`--allow-*`) | E | Se conserva; `drive` la reutiliza en cada ciclo y fija `all` al abrir |

## Conservadas, con justificación

| Restricción | Cat. | Motivo |
| --- | --- | --- |
| Sin `--dangerously-skip-permissions`, `bypassPermissions` ni APIs de pago | S/E | Orden §7 |
| Login de suscripción verificado antes de lanzar Claude; veto de variables de API | E | Evita costes no autorizados |
| `--restricted`, sin MCP, `--permission-prompts none`, Bash solo con patrón | S | Mínimo privilegio sin persona que apruebe |
| Concesión explícita por intento automático y ciclo | E/C | Evita bucles de reintentos y consumo descontrolado |
| Un único coordinador (CAS con revisión) | C | Autoridad única (§18) |
| Lock por base y guarda de recursión de intentos | C | Sin duplicados ni recursión |
| Ciclos finitos; sin servicios residentes | C | Recuperable y supervisable |
| Publicación solo con autorización de Dirección (D-015) | S | §14–§15; la preferencia de Codex no bloquea |
| Sin permisos globales nuevos (D-016) | S | Revisión de seguridad 5 |
| Plantillas Git A3 rechazadas, no instaladas | S | Revisión de seguridad 5 (ADOPTION, GIT-WORKFLOW) |
| Reservas liberadas solo de forma explícita | C | Sin solapamientos |
| Datos de uso y credenciales fuera de Git | S | AGENTS §4 |
| FORJA no modifica otros proyectos sin invocación | C | Aislamiento entre proyectos |
| Eliminación de DW Forge reservada a Dirección | S | Orden §6 |
| `/usage` no se relanza sin caché escribible | P/E | D-010: intervalo mínimo y desactivación por inferencia |
| Sandbox de Codex: `.git` de solo lectura, `LOCALAPPDATA` redirigido | P | Limitación del proveedor, documentada (GIT-WORKFLOW §8, MISSIONS) |
| Claude Code aprueba por sí mismo comandos de solo lectura | P | Comportamiento del proveedor, documentado (MISSIONS) |

## Burocracia observada y simplificada (§17)

- Driver ad hoc por misión → `drive` común.
- Autorizaciones redundantes de adopción y de relevo → eliminadas (D-022 y D-024).
- Estado duplicado de coordinador solo en Markdown → evento en SQLite y «Misión activa».
- Tres cambios OpenSpec abiertos a la vez → dos archivados; queda uno activo.
