<!-- Plantilla FORJA de encargo (brief) para el otro agente. Formato comprobado en los bloques
     A–BE y S2-* de Reparto Bike 2. Se escribe como diferencia respecto a una base identificada.
     Si el destinatario arranca en frío, se le da el contexto crítico suficiente. No se pega la
     orden entera si basta con referencias. -->

Bloque {{ID}} · {{objetivo en una línea}} ({{origen: historia o decisión}}) · rama {{tipo/nombre}}
(desde {{rama base}} en {{SHA}}), worktree {{ruta}}

Contexto. Lee AGENTS.md y «Misión activa». {{Cambios desde la base: qué incorpora la rama base
desde el último encargo. Criterios afectados, decisiones vigentes y qué prevalece sobre qué, con
su fuente.}}

Contratos que fija el coordinador: {{firmas, formatos, archivos que el coordinador entrega y
cuándo; si no existen aún, cómo trabajar mientras tanto.}}

Tareas:
1. {{tarea}} — verificación: {{prueba o comando}}
2. {{tarea}} — verificación: {{prueba o comando}}

Archivos reservados para ti: {{rutas reales}} (registrados en «Misión activa»).
NO toques: {{rutas}}. Si necesitas cambiarlas o añadir una dependencia, pídelo en el informe.

Verificación: {{comandos exactos, con la ruta de trabajo}}.

Restricciones: {{publicación: no autorizada / autorizada según «Misión activa» (URL efectiva,
referencia, SHA revisado, operación, entorno y condiciones)}}; sin datos personales. Git según la capacidad de tu superficie (FORJA GIT-WORKFLOW §8). Si el sandbox deniega
una operación Git, deja los cambios sin commit, informa del fallo y no busques rodeos: el
integrador materializa el commit con el párrafo de trazabilidad.
Modelo y esfuerzo: {{fijados en el lanzamiento si el mecanismo lo permite; si no, «heredados»}}.
Cuota comprobada antes de lanzar: {{salida resumida de forja quota check}}.

Informe final en {{15}} líneas como máximo:

- cambios y contratos nuevos;
- pruebas cambiadas y por qué;
- resultados reales de la verificación;
- riesgos y pendientes;
- decisiones que convenga persistir.

Formato escalonado:

| Caso | Qué incluir |
| --- | --- |
| Resultado rutinario | Conclusión y referencia |
| Decisión reversible | Motivo y condición de revisión |
| Discrepancia importante | Contraejemplo, prueba reproducible, alternativas, SHA y quién decide |

Si hace falta un informe largo, va en un archivo enlazado.
