# ORDEN DE DIRECCIÓN — Descongelación, consolidación y evolución de FORJA

**Fecha:** 11/12/2026  
**Prioridad:** Alta  
**Responsable técnico:** Claude  
**Agente de apoyo y ejecución:** Codex  
**Estado:** Autorizado por Dirección

## 1. Cambio de situación operativa

El Sprint 3 de Reparto Bike 2.0 ha finalizado su fase de desarrollo, ha sido entregado y actualmente se encuentra en revisión.

Por decisión de Dirección, queda levantada la congelación de FORJA.

Hasta que Dirección entregue las especificaciones del Sprint 4 de RP2, aprovecharemos esta ventana entre sprints para realizar mantenimiento, correcciones, optimizaciones y evolución de FORJA.

Este trabajo no autoriza modificaciones funcionales en RP2 ni interferencias con las actividades de QA.

## 2. Corrección de una premisa de Dirección

Durante la preparación de la investigación I10G, ChatGPT confundió determinadas capacidades de DW Forge con capacidades de FORJA.

La investigación identificó correctamente que:

- FORJA y DW Forge son actualmente sistemas diferenciados.
- La decisión D-001 establece esa separación.
- La cola SQLite, las dependencias entre tareas y los comandos `add`, `next`, `cycle` y relacionados pertenecen a DW Forge.
- DW Forge se encuentra en `D:\dev\central-agentes-lab`.
- FORJA dispone de sus propios mecanismos de coordinación, gestión de conocimiento, procedimientos, control de cuotas y continuidad.

Dirección ha revisado esta situación y considera que mantener dos sistemas diferenciados para resolver problemas relacionados introduce una complejidad innecesaria.

Por lo tanto, se establece una nueva decisión estratégica.

## 3. Nueva decisión estratégica: unificación

**FORJA será el único sistema de orquestación, coordinación, continuidad y ejecución de agentes que mantendremos activamente.**

DW Forge dejará de evolucionar como sistema independiente una vez que sus capacidades útiles hayan sido integradas, sustituidas o declaradas obsoletas de manera justificada.

Esta decisión sustituye la separación estratégica establecida en D-001.

Actualizar el registro de decisiones preservando su trazabilidad histórica. No reescribir retroactivamente la decisión anterior como si nunca hubiera existido.

El objetivo no es renombrar DW Forge, ni copiar indiscriminadamente su código dentro de FORJA.

El objetivo es construir un sistema único, coherente, mantenible y funcional.

## 4. Fase 0 — Preflight

Antes de realizar modificaciones:

- Identificar las ubicaciones reales de ambos repositorios.
- Verificar ramas, commits, worktrees y cambios pendientes.
- Identificar procesos activos, servicios, automatizaciones y dependencias externas.
- Comprobar si DW Forge continúa siendo utilizado por algún proyecto.
- Revisar las cuotas actuales de Claude y Codex.
- Recuperar las investigaciones anteriores de FORJA, especialmente I09 e I10G.
- Revisar las decisiones arquitectónicas vigentes.
- Establecer una línea base de funcionamiento y pruebas.
- Preparar mecanismos de recuperación y rollback.

No asumir que los nombres de los sistemas o las rutas mencionadas anteriormente son necesariamente correctos sin comprobarlos.

## 5. Fase 1 — Auditoría comparativa

Delegar preferentemente esta fase a Codex.

Construir un inventario comparativo de FORJA y DW Forge que incluya:

- Arquitectura.
- Componentes.
- Funcionalidades.
- Comandos disponibles.
- Persistencia.
- Modelos de datos.
- Dependencias entre tareas.
- Gestión de estados.
- Reintentos.
- Recuperación ante fallos.
- Evidencias de ejecución.
- Gestión de agentes.
- Control de cuotas.
- Gestión de sesiones.
- Handoffs.
- Memoria y conocimiento.
- Automatizaciones.
- Seguridad.
- Pruebas existentes.
- Deuda técnica.

Clasificar cada capacidad en una de las siguientes categorías:

1. Conservar FORJA.
2. Migrar desde DW Forge.
3. Integrar capacidades complementarias.
4. Sustituir mediante una solución más sencilla.
5. Declarar obsoleta por duplicación.
6. Requiere decisión de Dirección.

Identificar especialmente las funcionalidades que perderíamos si DW Forge desapareciera hoy.

## 6. Fase 2 — Diseño de la arquitectura unificada

Diseñar FORJA como sistema único.

Evaluar la incorporación de las capacidades útiles de DW Forge, especialmente:

- Cola persistente de tareas.
- Dependencias entre tareas.
- Ejecución secuencial y paralela controlada.
- Estados persistentes.
- Reintentos limitados.
- Recuperación tras interrupciones.
- Evidencias de ejecución.
- Gestión de bloqueos.
- Pausa y reanudación.
- Priorización de trabajos.
- Prevención de ejecuciones duplicadas.
- Integración con el control de cuotas.
- Coordinación entre Claude, Codex y otros agentes autorizados.

La existencia de una funcionalidad en DW Forge no implica que deba migrarse obligatoriamente.

Priorizar simplicidad, reutilización y comportamiento verificable.

No incorporar LangGraph, Neo4j, GraphRAG ni otros frameworks por el mero hecho de haber sido investigados.

La investigación I10G concluyó que no necesitamos introducir un motor de grafos externo actualmente.

## 7. Fase 3 — Integración efectiva

Dirección autoriza la implementación de la unificación.

No limitarse a producir un informe o una propuesta teórica.

Una vez completado el preflight y diseñada una estrategia de migración segura:

- Implementar las integraciones justificadas.
- Adaptar los componentes reutilizables.
- Eliminar duplicidades dentro de la nueva arquitectura.
- Integrar los mecanismos de persistencia que resulten necesarios.
- Actualizar los procedimientos operativos.
- Actualizar la documentación.
- Incorporar pruebas automatizadas.
- Verificar compatibilidad con los flujos existentes.
- Realizar commits pequeños, identificables y reversibles.

Utilizar ramas de trabajo y entornos aislados cuando resulte necesario.

No realizar una fusión masiva sin pruebas intermedias.

FORJA debe poder funcionar de manera autónoma sin depender del repositorio antiguo de DW Forge.

## 8. Fase 4 — Incorporación de los resultados de I09 e I10G

Aprovechar esta ventana de mantenimiento para revisar las mejoras aprobadas o pendientes de aprobación de investigaciones anteriores.

En particular:

### Investigación 09

- Reducción de acumulación innecesaria de contexto.
- Lectura documental por niveles.
- Continuidad eficiente entre sesiones.
- Reducción de reconstrucciones repetitivas de contexto.
- Optimización del consumo de tokens.

### Investigación I10G

- Handoffs estructurados.
- Referencias a fuentes originales en lugar de duplicación documental.
- Identificación de commits, versiones y evidencias.
- Identificación de la autoridad de cada fuente.
- Control de vigencia de las decisiones.
- Prevención de información obsoleta.
- Recuperación selectiva de conocimiento.
- Evaluación aislada de un índice local.

No interpretar el 43,9 % de reducción de bytes del experimento sintético como un ahorro demostrado de tokens o cuota.

Realizar una evaluación empírica con relevos representativos, siempre que las cuotas disponibles lo permitan.

Medir:

- Tokens de entrada.
- Tokens de salida.
- Tiempo de ejecución.
- Consumo observado de cuota.
- Recuperación de información crítica.
- Exactitud de las referencias.
- Calidad del resultado.
- Riesgo de pérdida de contexto.

No implementar como definitiva una optimización que reduzca el contexto a costa de perder información necesaria.

## 9. Fase 5 — Validación integral

La arquitectura unificada deberá demostrar, mediante pruebas reproducibles, que puede:

1. Registrar una misión.
2. Descomponerla en tareas.
3. Establecer dependencias.
4. Asignar agentes.
5. Controlar las cuotas disponibles.
6. Ejecutar tareas independientes en paralelo cuando corresponda.
7. Ejecutar tareas dependientes en el orden correcto.
8. Registrar resultados y evidencias.
9. Gestionar errores y reintentos.
10. Detenerse ante bloqueos.
11. Pausar y reanudar una misión.
12. Recuperarse tras una interrupción.
13. Transferir el contexto entre Claude y Codex.
14. Validar los resultados.
15. Generar un handoff para Dirección.
16. Funcionar sin acceso al repositorio de DW Forge.

Utilizar misiones de prueba aisladas.

No utilizar RP2 como campo de pruebas de una integración todavía inestable.

La misión I10G puede servir como referencia para diseñar una prueba representativa de investigación coordinada.

## 10. Retirada futura de DW Forge

**Dirección se reserva personalmente la eliminación definitiva de DW Forge.**

Claude y Codex no están autorizados a borrar su repositorio, historial, bases de datos, archivos, backups ni recursos asociados.

Tampoco están autorizados a ejecutar operaciones destructivas para limpiar el sistema antiguo.

Una vez terminada la integración:

- Identificar los recursos antiguos que ya no resultan necesarios.
- Verificar que FORJA no depende de ellos.
- Identificar referencias operativas, scripts y configuraciones antiguas.
- Migrar las automatizaciones que corresponda.
- Comprobar que no existen referencias activas imprescindibles.
- Preparar un inventario exacto de elementos candidatos a retirada.
- Documentar qué se debe conservar como respaldo y durante cuánto tiempo.
- Preparar instrucciones de eliminación manual para Dirección.

La arquitectura activa deberá quedar libre de dependencias operativas de DW Forge.

La trazabilidad de las decisiones y de la migración debe mantenerse dentro de FORJA.

No ejecutar la eliminación definitiva.

## 11. Organización del trabajo entre agentes

Claude actuará como responsable técnico y coordinador.

Codex realizará preferentemente:

- Auditorías extensas.
- Análisis comparativo de repositorios.
- Investigación de dependencias.
- Implementaciones acotadas.
- Migraciones.
- Refactorizaciones.
- Pruebas automatizadas.
- Revisiones independientes.

Claude deberá:

- Diseñar y distribuir los encargos.
- Mantener la coherencia arquitectónica.
- Supervisar los resultados.
- Resolver contradicciones.
- Controlar las cuotas.
- Realizar revisiones críticas selectivas.
- Aprobar técnicamente las integraciones.
- Mantener informada a Dirección mediante handoffs persistentes.

Utilizar FORJA para coordinar el trabajo siempre que sea seguro hacerlo.

Cuando una modificación afecte al propio mecanismo de coordinación, evitar que la versión en ejecución se modifique a sí misma sin aislamiento.

La versión estable debe poder supervisar el desarrollo de su sucesora.

## 12. Control de cuotas

Continúa vigente la autorización extraordinaria de Claude para el viernes 11 de diciembre de 2026.

- Reserva semanal mínima de Claude: 3 %.
- Reinicio previsto: sábado 12 de diciembre a las 03:00, hora peninsular española.
- Comprobar los valores reales antes de comenzar.
- Mantener los límites vigentes de Codex.
- No asumir que una cuota disponible autoriza consumirla íntegramente.
- Priorizar la ejecución eficiente.
- Evitar conversaciones y revisiones redundantes.
- Utilizar handoffs estructurados y persistentes.

Si una cuota impide continuar, dejar el trabajo en un estado recuperable y documentado.

## 13. Preparación para el Sprint 4 de RP2

Dirección todavía no ha entregado las especificaciones del Sprint 4.

No anticipar ni inventar requisitos de RP2.

El objetivo de esta ventana es que FORJA llegue al siguiente sprint en mejores condiciones:

- Mayor autonomía.
- Menor duplicación.
- Mejor recuperación del contexto.
- Mejor continuidad.
- Mayor trazabilidad.
- Mejor gestión de cuotas.
- Mayor capacidad de recuperación ante errores.
- Un único sistema de coordinación y ejecución.

Cuando Dirección comunique el inicio del Sprint 4, cualquier trabajo de integración pendiente deberá poder pausarse de manera segura, sin comprometer la estabilidad de FORJA.

## 14. Entregables obligatorios

Generar y conservar:

- Auditoría comparativa de FORJA y DW Forge.
- Inventario de capacidades.
- Matriz de migración.
- Arquitectura objetivo.
- Registro actualizado de decisiones.
- Plan de integración.
- Evidencias de implementación.
- Resultados de pruebas.
- Comparativa antes y después.
- Informe de consumo de recursos.
- Inventario para la retirada manual de DW Forge.
- Procedimiento de rollback.
- Handoff final para Dirección.

El informe final deberá diferenciar claramente:

- Implementado.
- Verificado.
- Pendiente.
- Bloqueado.
- Descartado.
- Requiere autorización.

No declarar completada la unificación únicamente porque el código compile o las pruebas unitarias pasen.

Demostrar que FORJA puede ejecutar una misión representativa de principio a fin sin depender de DW Forge.

## 15. Autorización final

Queda autorizada la descongelación de FORJA, su evolución técnica y la integración de las capacidades útiles de DW Forge.

Quedan autorizadas las modificaciones de código, documentación, pruebas y configuraciones correspondientes a FORJA, siempre que sean necesarias, trazables y reversibles.

No queda autorizada la eliminación definitiva de DW Forge ni la modificación funcional de RP2.

No es necesario solicitar aprobación intermedia para decisiones técnicas ordinarias y reversibles.

Sí deberá consultarse a Dirección ante decisiones destructivas, cambios estratégicos no contemplados en esta orden o riesgos que comprometan otros proyectos.

Comenzar por el preflight y la auditoría comparativa. Coordinar con Codex y proceder con la implementación conforme a los resultados.

**Orden de Dirección: un solo sistema, FORJA.**
