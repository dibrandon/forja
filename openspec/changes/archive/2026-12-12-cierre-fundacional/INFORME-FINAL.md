# FORJA · Informe final del cierre fundacional

**Para Dirección · 12/12/2026 · coordinador: Claude Code · misión `cierre-fundacional`**

## Resumen ejecutivo

**FORJA v0.5.0 está publicado y operativo.** El SHA es `cad306a` en `main`, con el tag `v0.5.0` y
la [release de GitHub](https://github.com/dibrandon/forja/releases/tag/v0.5.0). La asimetría
Claude–Codex está resuelta: Claude es ejecutor automático con `claude -p`, con la facturación de la
suscripción verificada antes de cada lanzamiento. Cualquiera de los dos agentes coordina al otro
con un relevo registrado. Se probó un relevo real en el que Codex coordinó un ciclo que lanzó a
Claude, sin intervención de Dirección. Las cuotas se gestionan por misión, y `drive` espera la
renovación y continúa. El ETA aparece en `status` y en los informes.

La retirada de DW Forge está preparada. Su independencia está demostrada funcionalmente con DW
Forge denegado a nivel de SO y los tres ejecutores reales. Falta una comprobación integral, que
requiere **una UAC de Dirección**. Esa comprobación no bloquea el uso de FORJA, pero sí la
eliminación física de DW Forge. FORJA puede trabajar desde ya en RP2 y en cualquier proyecto en
el que Dirección lo invoque.

## Estado final por categoría

| Categoría | Contenido |
| --- | --- |
| **Implementado y verificado** | Ejecutor `claude`, coordinador con compare-and-swap, `drive`, política de recursos por misión, ETA, esquema v2, guarda de recursión, aislamiento de la sesión padre y caché de cuota de solo lectura. Suite de 235 pruebas OK y pruebas reales (ver Resultados). |
| **Operativo** | Todo lo anterior, más Quota Monitor, la cola, el ejecutor Codex, la adopción universal y la publicación. |
| **Limitado** | A1 integral (traza nativa, denegación completa, enlaces simbólicos), pendiente de UAC. Defectos conocidos DEF-01 a DEF-10 ([BACKLOG](../../../../docs/BACKLOG.md)), ninguno crítico. |
| **Pendiente de Dirección** | Ejecutar `a1_admin.ps1` (una UAC) y, después, la retirada de DW Forge. |
| **Descartado** | Router inteligente, director avanzado, paneles, servicios residentes, grafos, GraphRAG, Neo4j, LangGraph, nuevos motores y analítica o predicción avanzadas ([BACKLOG](../../../../docs/BACKLOG.md)). |

## Decisiones ejecutadas

D-022 a D-029 en [DECISIONS](../../../../docs/DECISIONS.md), con la tabla de vigencia:

- D-022: liberación operativa; la invocación de Dirección autoriza.
- D-023: Claude es ejecutor automático. **Sustituye a D-009.**
- D-024: coordinación bidireccional. **Modifica D-013.**
- D-025: política de recursos por misión.
- D-026: investigaciones de contexto cerradas.
- D-027: backlog.
- D-028: DW Forge inactivo y retirada preparada.
- D-029: ETA.

D-021 queda modificada. D-015 y D-016 siguen vigentes. No se borró ninguna fila.

## Restricciones

El inventario completo está en [RESTRICCIONES.md](RESTRICCIONES.md).

- **Eliminadas:**
  - Codex no podía lanzar a Claude.
  - Claude solo podía participar como tarea manual.
  - La automatización de Claude estaba fuera de alcance.
  - Un bloqueo por cuota detenía todo el ciclo.
  - Los umbrales del 30 % y el 3 % se usaban como ejemplos operativos.
  - Se exigían pilotos o confirmación extra para adoptar FORJA.
  - Hacía falta un driver privado para esperar cuota.
  - Las tareas de `fix-unico-0812` pedían a Dirección abrir sesiones.
  - La ejecución desatendida estaba prohibida de forma general.
- **Flexibilizadas:**
  - La reserva QA del 10 % pasa a ser el valor general por defecto, y cada misión fija la suya
    y la prioridad que puede usarla.
  - Se aplica proporcionalidad metodológica.
- **Conservadas:**
  - Prohibición de bypass de permisos y de APIs de pago.
  - Verificación de la suscripción.
  - Perfil `--restricted` y comandos solo con patrón.
  - Concesión por intento.
  - Coordinador único.
  - Lock y guarda de recursión.
  - Ciclos finitos.
  - Publicación solo con autorización.
  - Sin permisos globales.
  - Credenciales fuera de Git.
  - Eliminación de DW Forge reservada a Dirección.
  - Límites del proveedor documentados.

## Cambios de arquitectura y funcionalidades

No hay un motor nuevo. El perfil `claude` se suma a `codex` y `shell` sobre el mismo runner,
supervisor, SQLite, evidencias, reintentos y recuperación. El esquema v2 amplía el CHECK de
ejecutores con el procedimiento documentado de SQLite y deja una copia v1. La coordinación es un
evento append-only. `drive` es un bucle finito sobre `run`. El ETA es un cálculo de lectura.
Detalle: [notas de v0.5.0](../../../../docs/RELEASE-v0.5.0.md) y [MISSIONS](../../../../docs/MISSIONS.md).

## Resultados de pruebas

| Prueba | Resultado |
| --- | --- |
| Suite completa en `cad306a`, fuera del sandbox | 235 pruebas, OK, 3 omitidas (enlaces simbólicos, por privilegio) |
| OpenSpec estricto | 10/10 |
| Rollback | El revert del merge reproduce el árbol de `9684326` (`4c3852f`) |
| E2E de Claude real (`claude.exe` 2.1.346) | Escritura correcta. Un `git commit` fue denegado (1 denegación, sin commit). Un timeout de 8 s cerró el árbol sin huérfanos y dejó `effect_uncertain`. La suscripción `pro` se verificó antes de lanzar y la sesión devuelta coincidió con la lanzada |
| Relevo real | Codex, en sandbox, leyó la revisión, asumió la coordinación (revisión 2 → 3) y abrió un ciclo que lanzó a Claude: tarea completada |
| A1 con DW Forge denegado por ACL | Suite 235 OK, `quota status` 0 y misión shell + Claude + Codex 3/3. Restauración con 0 ACE residuales en 87.978 elementos |
| Revisión independiente | Codex: 5 hallazgos altos y 8 medios. 9 corregidos con pruebas y 5 documentados como DEF-01 a DEF-06 |

## A1 e independencia de DW Forge

Veredicto: **independencia funcional demostrada**, con la denegación de SO parcial descrita abajo
([A1-CIERRE](a1/A1-CIERRE.md) y [matriz de los 16 requisitos](a1/MATRIZ-VALIDACION.md): 15
requisitos en ejecución real y el 16 parcial ampliado). La UAC solicitada se canceló.

Sin elevar, se denegó todo lo que el usuario posee. La propagación de la herencia se interrumpe
en los subárboles de la cuenta `CodexSandboxOffline` (copias de proyectos en `.runtime`), y en una
muestra aleatoria 139 de 300 archivos quedaron ilegibles. No apareció ninguna dependencia activa.

## Inventario definitivo de retirada

[retirada/](retirada), preparado por Codex y revisado por Claude:

- 47 capacidades, cada una con un único destino;
- inventario de 24 repositorios y 69 archivos SQLite;
- procedimiento paso a paso: respaldo (bundles y API `backup` con manifiesto SHA-256),
  verificación por restauración, conservación (12 meses los históricos y 90 días las
  exportaciones), desvinculación, eliminación, comprobaciones y recuperación.

Requisito previo: A1 integral.

## Coordinación bidireccional y cuotas

Reglas sencillas, sin router ([COLLABORATION §2.1](../../../../docs/COLLABORATION.md)):

1. Coordina quien ya coordina mientras tenga cuota.
2. Si se interrumpe o se queda sin cuota, el otro agente asume tras comprobar que no hay runner
   activo, y registra el relevo con compare-and-swap.
3. Las tareas bloqueadas por cuota se replanifican al otro agente.
4. Los intentos no coordinan.

Políticas de cuota por misión: `reserve_percent`, `reserve_priority`, `weekly`, mínimos por
ventana y frescura.

## Commits

| SHA | Contenido |
| --- | --- |
| `afa9e8a` | Apertura de la misión |
| `c9afc77`, `3fcc91f` | Retirada de DW Forge (Codex), integrada |
| `9b224b7` | Motor: Claude, coordinación, cuota y ETA |
| `d3107d0` | Correcciones de la revisión de Codex |
| `ab4d65d` | Caché de cuota de solo lectura |
| `1d5a3cf` | Normativa, A1 y v0.5.0 |
| **`cad306a`** | Merge `--no-ff` en `main`. **SHA publicado** con el tag **`v0.5.0`** (objeto `b27db4a`) y la **release** https://github.com/dibrandon/forja/releases/tag/v0.5.0 |

Recuperación: tag local `pre-cierre-20261212` (`9684326`).

## Consumo de recursos

Ventanas de 10:40 a 11:44:

- **Claude:** de 1 % a 32 % en la ventana de 5 h y de 2 % a 6 % en la semanal (coordinación y
  ejecutor).
- **Codex:** de 0 % a 26 % en la ventana de 5 h y de 0 % a 4 % en la semanal.

Tokens de Codex observados:

- C2: 127.565;
- revisión: 96.671;
- relevos: 38.456;
- tres tareas A1: unos 55.000 de entrada cada una.

Las tareas reales de Claude como ejecutor (cuatro E2E, tres A1 y una de relevo) suman menos de
0,01 USD de coste estimado a precio de lista. No es un cargo: se usó la suscripción. No hubo
costes adicionales ni APIs de pago.

## Limitaciones y backlog

[BACKLOG](../../../../docs/BACKLOG.md):

- defectos DEF-01 a DEF-10, ninguno crítico;
- mejoras de eficiencia del cierre de I09 e I10G;
- funcionalidades de §16 valoradas como útiles, potenciales o descartadas.

Las investigaciones de contexto quedan cerradas (D-026).

## Acciones manuales pendientes de Dirección

1. **A1 integral (una UAC).** Ejecutar
   `Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','D:\dev\forja\openspec\changes\cierre-fundacional\a1\a1_admin.ps1'`
   y pedir al agente que lance la carga sin elevar ([A1-CIERRE](a1/A1-CIERRE.md)).
2. **Retirada de DW Forge.** Después de A1, ejecutar
   [PROCEDIMIENTO-RETIRADA](retirada/PROCEDIMIENTO-RETIRADA.md).
3. **RP2 Sprint 4.** Cuando Producto cierre sus definiciones, basta la orden de inicio
   («Inicia la misión» en RP2).
