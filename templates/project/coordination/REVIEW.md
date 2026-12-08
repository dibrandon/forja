<!-- Plantilla FORJA de revisión cruzada. Una sola ronda acotada, sin bucles. El revisor no
     modifica archivos reservados por el autor: si hace falta corregir, se acuerda quién corrige y
     cuándo. En seguridad y permisos, quien implementa nunca es el único validador. -->

# Revisión {{bloque o cambio}} · {{fecha}}

Revisor: {{agente}} ({{modelo y esfuerzo, si se pueden verificar}}) · base o SHA revisado: {{…}} ·
modo: solo lectura · ¿independiente del autor?: {{sí / no, motivo}}

Veredicto: {{aprobado / aprobado con cambios / rechazado}}

| # | Gravedad | Hallazgo | Evidencia o prueba que lo reproduce | Archivo:línea | Propuesta | Estado |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | {{crítica / alta / media / baja}} | {{qué falla y en qué condiciones}} | {{prueba, comando o contraejemplo}} | {{…}} | {{…}} | {{abierto / corregido en SHA / justificado / elevado}} |

<!-- Nivel de intercambio: rutinario → conclusión y referencia; reversible → más motivo y
     condición de revisión; discrepancia importante → contraejemplo, prueba reproducible,
     alternativas, SHA y quién decide. -->

Comprobaciones ejecutadas y resultado real: {{…}}

No comprobado o fuera del alcance: {{…}}

<!-- Los hallazgos se conservan con su evidencia y estado (corregido, justificado o elevado). No
     se resumen como «revisión hecha». -->
