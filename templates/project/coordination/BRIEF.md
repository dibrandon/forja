<!-- Plantilla FORJA v0.2 de encargo (brief) para el otro agente. Formato comprobado en los
     bloques A–BE de Reparto Bike 2. Escribir como diferencia respecto al handoff: no repetir
     contexto que ya está en AGENTS.md o docs/HANDOFF.md. -->

Bloque {{ID}} · {{objetivo en una línea}} ({{origen: historia o decisión}}) · rama {{tipo/nombre}}
(desde main {{commit}}), worktree {{ruta}}

Contexto. Lee AGENTS.md. {{Solo lo nuevo desde el último handoff: decisiones, criterios vigentes
y qué prevalece sobre qué.}}

Contratos que fija el coordinador: {{firmas, formatos, archivos que el coordinador entrega y
cuándo; si no existen aún, cómo trabajar mientras tanto.}}

Tareas:
1. {{tarea}} — verificación: {{prueba o comando}}
2. {{tarea}} — verificación: {{prueba o comando}}

Archivos reservados para ti: {{rutas}}.
NO toques: {{rutas}} (si necesitas cambiarlas o una dependencia nueva, pídelo en el informe).

Verificación: {{comandos exactos, con la ruta de trabajo}}.

Restricciones: sin push, sin despliegues, sin datos personales. {{Si el agente corre en sandbox
sin acceso al índice Git: «deja los cambios sin commit; el integrador los revisa y confirma».}}
Modelo y esfuerzo: {{fijados en el lanzamiento, si el mecanismo lo permite}}.
Cuota comprobada antes de lanzar: {{salida resumida de forja quota check}}.

Informe final en {{15}} líneas como máximo: cambios, contratos nuevos, pruebas cambiadas y por
qué, resultados reales de la verificación, riesgos y pendientes.
