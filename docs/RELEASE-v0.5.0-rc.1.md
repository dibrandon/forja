# FORJA v0.5.0-rc.1

Candidata local preparada para revisión y aceptación técnica. La versión que informa la
CLI es `0.5.0rc1`. El coordinador valida el SHA que se vaya a integrar, concilia los
resultados pendientes y registra la aceptación en «Misión activa». Dirección decide la
publicación y la retirada del legado. El rollback de esta candidata parte de
`pre-estabilizacion-20261211` (`15fcfd6`).

[Historial](../CHANGELOG.md) · [Instalación y actualización](ADOPTION.md#instalación-y-actualización-del-ejecutable) ·
[Operación](MISSIONS.md) · [Rollback](MISSIONS.md#pausa-y-vuelta-a-la-versión-estable)

Para preparar la publicación, el integrador revisa el diff de F, repite la suite
completa y OpenSpec estricto sobre el SHA integrado y adjunta los resultados a Q.
Cuando consten la aceptación y la autorización de Dirección, ese SHA sirve de
referencia para la etiqueta propuesta `v0.5.0-rc.1` y la entrada del changelog.
[Flujo de publicación](COLLABORATION.md#5-ramas-worktrees-integración-y-publicación)

## Capacidades verificadas

| Capacidad o evaluación | Resultado y alcance | Evidencia versionada |
| --- | --- | --- |
| Cola SQLite, dependencias, pausa, recuperación y cierre manual | [HECHO] V.2 cerró 7/7 tareas. Hubo pausa y drenaje, interrupción real del runner con recuperación, un reintento tras fallo y revisión de salidas. Se usó un caso de investigación aislado. | [V.2, tabla de 16 criterios](../openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/V-RESULTADO.md), líneas 1–40, `19a51af`. |
| Admisión, cuota y paralelismo Codex | [HECHO] V.2 registró tres sesiones reales con cuota fresca y dos en paralelo con raíces de escritura disjuntas. C registró cuatro sesiones reales nuevas encadenadas con una admisión por intento. Los veredictos de cuota y las concesiones se comprueban en cada arranque. | [V.2, criterios 4–8](../openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/V-RESULTADO.md), `19a51af` · [C, integridad y telemetría](../openspec/changes/archive/2026-12-12-estabilizacion-v050/research/C/RESULTADO-E2.md), líneas 7–32, `55474ba`. |
| A1 · Independencia del recorrido probado | [HECHO] `clean` y `denied` completaron shell, cierre manual por script y validación shell con el motor real. Ambas pasadas registraron 19/19 arranques Python y cero indicios de DW Forge durante la misión. En `denied`, los ocho controles de acceso a DW Forge fueron denegados por el hook CPython. Veredicto global 2, no concluyente. LPAC y AppContainer fallaron al arrancar. [NO VERIFICADO] Aislamiento del SO, E/S nativa de `codex.exe` y otros recorridos. | [A1-RUN3](../openspec/changes/archive/2026-12-12-estabilizacion-v050/evidence/A1/A1-EVIDENCIA.md), líneas 3–62, motor `8542804`, evidencia `1e2e278`. |
| A2 · Referencia obsoleta | [HECHO] 7/7 criterios con CLI real y Git y datos sintéticos. Se detectó el digest distinto, X se bloqueó antes de arrancar, Y quedó pendiente y el informe explicó el motivo. Tras restaurar el archivo y resolver, se completó el ciclo. | [A2-RUN3, criterios 1–7](../openspec/changes/archive/2026-12-12-estabilizacion-v050/evidence/A2/A2-EVIDENCIA.md), líneas 3–182, motor `1e2e278`, evidencia `afd6cc9`. |
| B · Estabilidad de intentos y validación del plan | [HECHO] El bloque registró 12 regresiones reproducidas y corregidas. Cubren la lectura lenta del informe, cambios de insumos, timeout no idempotente, señal de cierre, política de cuota e ID reservado, además de casos de los kits A1/A2. La suite del integrador pasó tras aplicar las correcciones. | [B-FIX, correcciones y pruebas](../openspec/changes/archive/2026-12-12-estabilizacion-v050/coordination/RESULT-B-FIX.md), líneas 39–69, e [integración](../openspec/changes/archive/2026-12-12-estabilizacion-v050/evidence/INTEGRACION-B-FIX.txt), `8542804`. |
| C · Coste del handoff estructurado | [HECHO] Las cuatro respuestas alcanzaron 6/6 críticos, 100 % de precisión de citas y 2/2 de aplicabilidad. El único par válido registró un 25,24 % más de entrada total con el handoff estructurado. El segundo par fue descriptivo. El ensayo quedó inconcluso y se conserva la lectura vigente. [NO VERIFICADO] Ahorro de cuota atribuible al handoff. | [C, resultado y validez](../openspec/changes/archive/2026-12-12-estabilizacion-v050/research/C/RESULTADO-E2.md), líneas 1–12, 34–56 y 78–97, `55474ba`. |
| D · Participación de Claude | [HECHO] El cierre manual se ejerció en V.2. D verificó la ayuda local y estudió la CLI y el SDK. [NO VERIFICADO] Ejecutor automático, facturación efectiva, contención, recuperación de sesión y control móvil en un piloto. Claude se mantiene como tarea manual. | [D, trabajo y conclusión](../openspec/changes/archive/2026-12-12-estabilizacion-v050/research/D/RESULT.md), líneas 12–33, `c29e469`. |
| CAP · Capacidades heredadas | [HECHO] Se evaluaron 47 filas y se contrastaron seis bases en lectura y dos refs privadas. Los antecedentes de DW Forge cubren pruebas de laboratorio y expedientes de uso con alcances distintos. Sirven para evaluar continuidad y custodia. | [CAP, resultado](../openspec/changes/archive/2026-12-12-estabilizacion-v050/research/CAP/RESULT.md), líneas 13–36, y [matriz completa](../openspec/changes/archive/2026-12-12-estabilizacion-v050/research/CAP/CAPACIDADES.md), `bbd83a7`. |
| Vuelta a una versión anterior | [HECHO] V ensayó la vuelta a `02993fc` en un clon, con cuota offline sintética y reapertura de la copia de SQLite con un lector compatible. F comprobó el destino del tag `pre-estabilizacion-20261211`. [NO VERIFICADO] Rollback completo de la candidata sobre una misión operativa. | [V, vuelta a estable](../openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/V-RESULTADO.md), líneas 42–54, `19a51af` · [Resultado F](../openspec/changes/archive/2026-12-12-estabilizacion-v050/coordination/RESULT-F.md). |

## Estado de las pruebas

- [HECHO] En el Windows del integrador, B-FIX, A1-RUN3 y A2-RUN3 registraron
  218 pruebas en cada corrida, 3 omitidas y salida 0. OpenSpec estricto validó 6/6.
  Las tres omisiones del entorno corresponden a enlaces simbólicos en Windows.
  [B-FIX](../openspec/changes/archive/2026-12-12-estabilizacion-v050/evidence/INTEGRACION-B-FIX.txt) ·
  [A1-RUN3](../openspec/changes/archive/2026-12-12-estabilizacion-v050/evidence/INTEGRACION-A1-RUN3.txt) ·
  [A2-RUN3](../openspec/changes/archive/2026-12-12-estabilizacion-v050/evidence/INTEGRACION-A2-RUN3.txt) ·
  [Preflight](../openspec/changes/archive/2026-12-12-estabilizacion-v050/evidence/P0-PREFLIGHT.md)
- [HECHO] En F, la selección de motor y kits pasó (93 casos, 5 omitidos) y OpenSpec
  validó 6/6. La suite del sandbox reprodujo dos casos de timeout de subprocesos
  ya registrados en B. La comprobación de la suite sobre el SHA final corresponde
  a la integración de F. [RESULT-F](../openspec/changes/archive/2026-12-12-estabilizacion-v050/coordination/RESULT-F.md)
- [NO VERIFICADO] Cierre y aceptación integral de esta primera misión operativa. El
  motor estable opera la misión sobre el worktree de la candidata. El informe de E
  y la aceptación Q se registran mediante el flujo de la misión.
  [Misión activa](../handoffs/2026-12-11-estabilizacion-v050.md) ·
  [Plan](../openspec/changes/archive/2026-12-12-estabilizacion-v050/tasks.md)

## Limitaciones y deuda técnica

- El supervisor de arranques automáticos está cualificado para Windows. La cobertura
  de V.2 y A1 depende del host, del ejecutable y del perfil usados. Quedan por
  demostrar aislamiento a nivel de SO, E/S nativa de Codex y cobertura de
  intermediarios y otras cuentas antes de aceptar la retirada. [A1-RUN3](../openspec/changes/archive/2026-12-12-estabilizacion-v050/evidence/A1/A1-EVIDENCIA.md)
- La comprobación de archivos y el registro en SQLite ocurren en operaciones
  separadas. Queda una ventana entre el último cotejo y el inicio o cierre. Un cambio
  observado después de ejecutar puede dejar efectos que el operador deba revisar.
  Un timeout no idempotente o un cierre de árbol incierto requieren la reconciliación
  indicada en la guía. [B-FIX, decisiones y riesgos](../openspec/changes/archive/2026-12-12-estabilizacion-v050/coordination/RESULT-B-FIX.md#decisiones-riesgos-y-desviaciones)
- SQLite de misión permanece en revisión 1. La auditoría ejercitó una migración
  sintética v1 → v2. Quedan por validar la primera migración real y la recuperación
  ante corte eléctrico durante el respaldo. Para bases antiguas con un ID Codex
  `all`, ese valor en la CLI sigue siendo el selector global. Prepara un plan revisado
  si necesitas operar esa tarea de forma individual. [Auditoría B](../openspec/changes/archive/2026-12-12-estabilizacion-v050/research/B/AUDITORIA.md)
- El estudio de Claude deja la automatización y la supervisión móvil pendientes de
  decisión y de ensayo con permisos, cuota y cierre de proceso verificados. El
  handoff estructurado conserva su uso como referencia de evidencias. El experimento
  de reducción de contexto requeriría otra pareja válida para cerrar su protocolo.
  [D](../openspec/changes/archive/2026-12-12-estabilizacion-v050/research/D/RESULT.md) ·
  [C](../openspec/changes/archive/2026-12-12-estabilizacion-v050/research/C/RESULTADO-E2.md)

## Inventario para la retirada de DW Forge

Corte de CAP integrado en `bbd83a7`, complementado con A1-RUN3 y A2-RUN3. Rutas,
SHA, recuentos, refs y plazos de retención propuestos constan en el
[inventario actualizado de CAP](../openspec/changes/archive/2026-12-12-estabilizacion-v050/research/CAP/INVENTARIO-RETIRADA-ACTUALIZADO.md).

| Recursos inventariados | Conciliación pendiente |
| --- | --- |
| Repositorio oficial en `088d77b`, tres worktrees históricos y worktree de delegación | Preservar HEAD, refs, archivos de trabajo y runtime asociado. CAP comprobó refs y metadatos. El estado completo de los árboles está por comprobar. |
| Colas de la raíz, bases v1.1/v1.2 y delegación | Mantener bases, expedientes y salidas juntos. Resolver los estados `review` y el expediente de delegación fallido. La base predeterminada del lanzador oficial estaba ausente de la raíz. |
| Cola de uso v1.3 y cola de ensayo, con repositorios privados `task-toolkit` | Conservar cada par SQLite/Git con su ref, recibos y verificadores. Conciliar recibos con refs y autorizaciones. Distinguir la cola de ensayo de la de uso. |
| Evidencias, snapshots, expedientes de laboratorio y respaldo de configuración | Determinar cuáles requieren continuidad, quién los custodia y qué plazos se aprueban. Mantener el respaldo de configuración en almacenamiento privado con acceso restringido. |
| Lanzadores, accesos, MCP, programador, servicios y procesos | A1-RUN3 vio 206 tareas y 322 servicios de la cuenta sin coincidencias directas. Verificar consumidores indirectos, wrappers, otras cuentas y perfiles de OpenCode antes de sustituir o desactivar entradas. |

[PROPUESTA] Dirección decide la retirada una vez resuelto el criterio de independencia,
identificados los propietarios y conciliados los expedientes. El custodio verifica
restauración de copias privadas y consistencia de cada par SQLite/Git. El operador
verifica el recorrido de cada consumidor que deba continuar. El PASS de A2 cubre
referencias de FORJA. La conclusión de A1 sigue limitada al recorrido Python instrumentado.
[Secuencia de retirada](../openspec/changes/archive/2026-12-11-unificacion-dwforge-1112/coordination/V-INVENTARIO-RETIRADA.md)
