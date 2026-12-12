# B-AUD · Auditoría del motor de misiones (solo lectura)
Lee primero `openspec/changes/estabilizacion-v050/coordination/REGLAS-CODEX.md` y la sección de la orden (`coordination/ORDEN-DIRECCION.md`) citada. Trabaja de forma autónoma; sin preguntas. Orden §5. Escribe solo en `openspec/changes/estabilizacion-v050/research/B/`.

Audita `forja/mission/*` y sus pruebas con todos los ejes de §5. Para cada hallazgo:
severidad (alta/media/baja), evidencia `ruta:línea`, escenario de fallo concreto, si es
**reproducible** (escribe un script o test de reproducción en `research/B/repro/` y ejecútalo
si se puede en sandbox), fix mínimo propuesto y su riesgo. Separa defectos reales de riesgos
teóricos. No propongas complejidad nueva. Entrega `research/B/AUDITORIA.md` y
`research/B/RESULT.md` con la lista priorizada **FIX-01…** que propones corregir.
