# ORDEN DE DIRECCIÓN — FORJA · Estabilización, validación y preparación de v0.5.0-rc.1

Fecha: 11/12/2026 · Responsable: Dirección · Coordinador: Claude Code · Ejecutor técnico
principal: Codex · Sistema: FORJA. (Copia literal de la orden recibida en la conversación, sin
cambios de contenido.)

## 1. Contexto

Dirección ha revisado el informe completo de la investigación I10G y de la unificación de FORJA
con DW Forge. Se acepta la dirección arquitectónica adoptada y la decisión D-021, por la cual
FORJA pasa a ser el único sistema de orquestación, coordinación, continuidad y ejecución de
agentes. La unificación está integrada en "main" local, commit "15fcfd6", con 193 pruebas
superadas y 3 omitidas. Sin embargo, todavía no consideramos FORJA suficientemente estabilizada
para asumir automáticamente el desarrollo de un proyecto de producción. Vamos a aprovechar el
intervalo entre los Sprints 3 y 4 de Reparto Bike 2.0 para completar dicha estabilización.

## 2. Objetivo de la misión

Consolidar FORJA como sistema único, independiente, fiable, recuperable y preparado para
coordinar proyectos reales de ingeniería de software con intervención mínima de Dirección. No
buscamos incorporar funcionalidades por el mero hecho de disponer de ellas. Buscamos demostrar
que las funcionalidades existentes son fiables y aportan valor.

## 3. Preflight obligatorio

Antes de comenzar: consultar el estado de Git; consultar Quota Monitor; revisar las decisiones
vigentes; leer el handoff de la unificación; revisar las investigaciones I09 e I10G; revisar los
resultados V1, V2 y E; verificar las especificaciones de OpenSpec; identificar las tres pruebas
omitidas y justificar su situación; registrar la nueva misión y establecer un punto de rollback;
confirmar que RP2 permanece intacto. La implementación deberá realizarse en un worktree aislado.
Claude será responsable de la coordinación, revisión y aceptación técnica. Codex asumirá
preferentemente las investigaciones técnicas, implementaciones y pruebas. Utilizar las
capacidades de FORJA que ya estén suficientemente verificadas para gestionar esta misma misión.
FORJA debe comenzar a demostrar su utilidad mediante su propio desarrollo.

## 4. Fase A — Cerrar la validación de la unificación

Completar los puntos pendientes de los 16 requisitos originales.

**A1. Independencia de DW Forge.** Demostrar mediante evidencia de ejecución real que FORJA no
depende de: archivos de DW Forge; bases de datos de DW Forge; configuraciones externas
pertenecientes a DW Forge; ejecutables, módulos o scripts del sistema anterior; variables de
entorno específicas; servicios o tareas programadas. Utilizar una traza nativa de acceso a
archivos y procesos, mediante Procmon o una alternativa técnicamente equivalente. Realizar
también una prueba en un entorno donde DW Forge no esté disponible, sin borrar ni modificar el
repositorio original.

**A2. Bloqueo ante información obsoleta.** Ejecutar una misión real en la cual una referencia
válida sea modificada después de generar el handoff. Demostrar que FORJA: 1. detecta el cambio;
2. identifica la referencia obsoleta; 3. bloquea la tarea correspondiente; 4. no ejecuta tareas
dependientes indebidamente; 5. informa del motivo del bloqueo; 6. permite resolverlo mediante el
procedimiento autorizado; 7. continúa correctamente después de resolverlo.

**A3. Handoff para Dirección.** Verificar que el cierre del punto 15 cumple íntegramente los
requisitos originales. Actualizar la matriz de validación indicando qué está demostrado en
ejecución real, qué está demostrado mediante pruebas automatizadas y qué continúa pendiente. No
declarar 16/16 sin evidencia suficiente.

## 5. Fase B — Estabilización técnica

Auditar el nuevo motor de misiones. Prestar especial atención a: estados y transiciones;
condiciones de carrera; integridad de SQLite; migraciones de bases de datos; recuperación tras
interrupciones; procesos huérfanos; timeouts; reintentos; bloqueos; ejecución paralela; control
de cuotas; referencias obsoletas; integridad de evidencias; seguridad frente a instrucciones
maliciosas incrustadas en documentos; diferencias de comportamiento dentro y fuera del sandbox
de Codex; compatibilidad con el entorno Windows existente. Investigar y corregir únicamente
defectos reales o riesgos suficientemente justificados. No introducir complejidad arquitectónica
innecesaria.

## 6. Fase C — Evaluación del consumo de contexto

Retomar la evaluación E de I09/I10G. La evaluación anterior fue inconclusa y no permite afirmar
un ahorro significativo de tokens o cuota. Repetir o completar el experimento bajo condiciones
metodológicamente comparables. Registrar por separado: tokens de entrada totales; tokens de
entrada en caché; tokens de entrada no cacheados; tokens de salida; tokens de razonamiento,
cuando estén disponibles; duración; consumo observable de cuota; calidad del resultado;
evidencias críticas recuperadas; errores y omisiones; intervenciones humanas necesarias.
Investigar por qué una reducción sintética del 43,9 % en bytes seleccionados produjo solamente
una diferencia aproximada del 2 % en tokens de entrada en la pareja real completada. No confundir
bytes, tokens, tokens cacheados y consumo de cuota. Determinar qué porcentaje del contexto procede
realmente de: instrucciones del sistema; AGENTS.md; documentación del proyecto; handoffs;
resultados de herramientas; lecturas repetidas; conversación acumulada; otros elementos
identificables. Si no hay cuota suficiente, dejar esta fase registrada como pendiente, sin
comprometer las reservas. No implementar FTS5, GraphRAG, LangGraph ni Neo4j como parte de esta
fase.

## 7. Fase D — Investigación sobre automatización de Claude

Realizar una investigación de solo lectura sobre la posibilidad de incorporar Claude Code como
ejecutor automático mediante "claude -p" o mecanismos oficiales equivalentes. Estudiar:
compatibilidad con el sistema de suscripción actual; control y monitorización de cuota;
lanzamiento de sesiones; continuidad entre sesiones; captura de resultados estructurados;
permisos; seguridad; cancelación; timeouts; recuperación; costes; interacción con Codex;
prevención de ciclos de delegación infinitos; posibilidad de supervisión desde el móvil.
Determinar si es viable que FORJA gestione tanto a Claude como a Codex sin depender de una sesión
interactiva permanentemente abierta. Entregar una propuesta con alternativas, riesgos y
recomendación. No implementar ni activar la ejecución automática de Claude sin autorización
expresa de Dirección. Las decisiones D-009 y D-013 continúan vigentes.

## 8. Fase E — Primera misión operativa de FORJA

Diseñar y ejecutar una misión útil para FORJA utilizando su propio motor de misiones. No utilizar
RP2 como campo de pruebas. La misión deberá producir un resultado aprovechable, no limitarse a
reproducir un escenario sintético. Deberá incluir: descomposición en tareas; dependencias;
ejecución paralela cuando corresponda; participación de Codex; participación manual de Claude;
validación mediante herramientas locales; control de cuota; evidencias; handoff entre agentes;
informe final para Dirección. Medir especialmente: cuántas intervenciones de Dirección fueron
necesarias; cuántas intervenciones de Claude fueron necesarias; tiempo total de ejecución;
tiempo efectivo de trabajo; tiempo de espera por cuota; consumo de recursos; fallos y
recuperaciones; calidad del resultado. El objetivo es comenzar a medir el grado real de
autonomía de FORJA.

## 9. Fase F — Preparación de la versión

Resolver la discrepancia entre la versión declarada en el código y la documentación histórica.
Preparar la versión candidata v0.5.0-rc.1, siempre que los resultados técnicos lo justifiquen.
Preparar: changelog; documentación de instalación; documentación de actualización; guía de
operación; procedimiento de rollback; limitaciones conocidas; matriz de capacidades verificadas;
estado de las pruebas; deuda técnica pendiente; inventario actualizado para la retirada de DW
Forge. Dejar preparada la publicación, pero no realizar push, release ni publicación remota sin
autorización expresa de Dirección.

## 10. Capacidades heredadas de DW Forge

Revisar la matriz de 47 capacidades elaborada durante la unificación. Clasificar especialmente
las capacidades que quedaron pendientes de decisión: Director con modelos locales; Worker de
Ollama; Panel móvil; Continuidad entre proyectos; Task-toolkit; otras capacidades no migradas.
Para cada una, indicar: qué problema resolvía; si ese problema continúa existiendo; qué
alternativa ofrece actualmente FORJA; qué valor aportaría recuperarla; coste estimado de
implementación y mantenimiento; prioridad recomendada. No recuperar estas funcionalidades
automáticamente. El panel móvil, la utilización de modelos locales y la autonomía supervisada
siguen siendo posibles líneas de evolución, pero deben responder a necesidades demostrables.

## 11. Restricciones generales

No borrar DW Forge. No modificar DW Forge. No modificar RP2. No iniciar el Sprint 4 de RP2. No
alterar las configuraciones globales sin autorización. No contratar servicios ni generar costes
adicionales. No realizar push ni publicar releases. No introducir frameworks innecesarios. No
sacrificar calidad para reducir tokens. No ocultar errores ni resultados inconclusos. No
confundir implementación con validación. No modificar criterios de aceptación para conseguir
artificialmente resultados positivos. Mantener como mínimo la reserva semanal del 3 % de Claude y
los umbrales de admisión de Codex establecidos durante la unificación, salvo autorización
expresa de Dirección. Utilizar Quota Monitor como fuente de información sobre disponibilidad. Si
una cuota se agota, FORJA deberá preservar el estado de la misión y continuar cuando corresponda,
siempre que el mecanismo existente permita hacerlo de manera segura.

## 12. Criterios de aceptación

La misión podrá considerarse técnicamente completada cuando: 1. FORJA haya demostrado su
independencia respecto de DW Forge. 2. Los requisitos pendientes de validación real estén
cerrados o tengan una justificación documentada. 3. Las pruebas existentes continúen
superándose. 4. Las pruebas omitidas estén justificadas. 5. Los defectos relevantes detectados
estén corregidos. 6. Exista evidencia de una misión operativa gestionada mediante FORJA. 7. La
investigación sobre automatización de Claude esté entregada. 8. La evaluación del consumo de
contexto esté completada o quede formalmente pendiente por una limitación demostrada. 9. La
versión candidata esté preparada, sin publicar. 10. Dirección disponga de información suficiente
para decidir la retirada definitiva de DW Forge y la incorporación de FORJA al Sprint 4 de RP2.

## 13. Informe final para Dirección

Entregar un documento Markdown autocontenido que incluya: resumen ejecutivo; cronología; trabajo
realizado; cambios arquitectónicos; commits; resultados de pruebas; evidencias de ejecución;
consumo de cuotas y tokens; fallos detectados; intervenciones humanas; grado de autonomía
alcanzado; comparación con el estado anterior; funcionalidades implementadas; funcionalidades
verificadas; funcionalidades pendientes; riesgos; decisiones que requieren autorización;
recomendación GO, GO CON CONDICIONES o NO-GO para utilizar FORJA en el Sprint 4 de RP2.

## 14. Principio rector

FORJA no debe convertirse en un proyecto cuya complejidad consuma más recursos que los proyectos
que pretende gestionar. Su éxito se medirá por su capacidad para reducir la intervención humana,
preservar el conocimiento, aprovechar eficientemente las cuotas disponibles y producir software
verificable. No queremos acumular agentes, herramientas ni funcionalidades. Queremos construir un
sistema de ingeniería fiable que permita a Dirección concentrarse en decidir qué construir,
mientras FORJA se ocupa de coordinar cómo construirlo.

Autorizado el inicio de la misión dentro del alcance establecido.
