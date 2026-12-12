# HANDOFF · {{PROYECTO}} (actualizado {{DD/MM/AAAA}})

<!-- Plantilla FORJA. «Misión activa» es la única fuente de estado vigente y de reservas, y
     el punto de entrada de «Inicia la misión», «Continúa la misión» y «Asume la coordinación». Se
     actualiza en su sitio, de forma incremental. El histórico va aparte, en «Historial» o en un
     archivo enlazado, y se consulta bajo demanda: no se lee entero en cada relevo. -->

<!-- forja:start mision-activa -->
## Misión activa

<!-- Si no hay misión: «Ninguna». Quien asume la coordinación cambia «Coordinador vigente» y lo
     anota en el historial. Nunca hay dos coordinadores a la vez. -->

- Misión: {{nombre}} · origen: {{encargo, historia o decisión, con fecha}}
- Objetivo y alcance: {{…}} · fuera de alcance: {{…}}
- Autorización de publicación: {{NO}} o {{SÍ: repositorio, URL efectiva, referencia de destino,
  SHA revisado, operación, entorno y condiciones verificables; quién la dio y cuándo}}
- Cambios y cola: {{cambios activos (forja change list) y misión de la cola, si la hay}}
- Coordinador vigente: {{Claude Code / Codex}} desde {{DD/MM/AAAA HH:MM}}
- Base: {{rama base}} en {{SHA}}

### Bloques y reservas

<!-- Registro único de reservas. Antes de escribir fuera de lo reservado, se amplía la reserva.
     Una reserva solo se libera con una anotación en «Liberación»: entrega, SHA y trabajo
     restante. La pausa o la falta de cuota del responsable no la liberan. Si el responsable no
     está disponible, el coordinador registra la transferencia tras verificar que no hay trabajo
     concurrente. Una revisión de solo lectura no es una reserva. -->

| Bloque | Responsable | Estado | Depende de | Rama · worktree | Archivos reservados | Base SHA | Liberación |
| --- | --- | --- | --- | --- | --- | --- | --- |
| {{A}} | {{agente}} | {{pendiente / en curso / hecho / bloqueado}} | {{—}} | {{rama · ruta}} | {{rutas reales}} | {{SHA}} | {{—}} |

### Estado

- Hecho: {{commits y resultados}}
- Pendiente: {{…}}
- Evidencias: {{prueba, resultado, SHA, fecha}}. Distinguir integrado en local, publicado,
  desplegado y aceptado por QA.
- Decisiones: {{decisión, quién, fecha, dónde se justifica}}
- Pendiente de decisión: {{qué, quién decide}}
- Bloqueos: {{qué falta y a quién corresponde}}
- Punto exacto de continuación: {{siguiente acción concreta: archivo, casilla de tasks.md, tarea de la cola o comando}}
- Cuota observada: {{estado cualitativo fechado por proveedor: disponible, solo reserva o agotada,
  y hora de renovación}}. Sin cifras de uso: los datos de uso de las cuentas no van a Git. Es solo
  una observación: antes de lanzar trabajo, se vuelve a consultar.
<!-- forja:end mision-activa -->

## Historial

<!-- Entradas en orden cronológico inverso. Son afirmaciones históricas fechadas, no estado
     vigente. Cuando crezca, el historial antiguo puede pasar a un archivo fechado y enlazado,
     sin borrarlo. -->

### {{DD/MM/AAAA}} · {{agente}} · {{título de la sesión o misión}}

- Hecho: {{qué se implementó, con commits y cambios de especificación}}.
- Verificado: {{pruebas y comprobaciones reales, con resultados y SHA}}.
- Integrado / publicado: {{main local, remoto, despliegue; quién lo autorizó}}.
- Pendiente: {{criterios abiertos, con su motivo: dato, prueba real o decisión}}.
- Decisiones: {{decisión, quién, fecha}}.
- Siguiente paso recomendado: {{…}}.
