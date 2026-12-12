# Brief REV3 · Verificación final antes de publicar

Misión `ingenieria-unificada`. Revisor independiente (`executor: codex`), solo lectura salvo tu
informe.

Lee `review/REVIEW2-CODEX.md` y verifica los commits posteriores a `969e0fe` en la rama
`feat/ingenieria-unificada` (`71d1828` y `d964c0b` y siguientes): hallazgos N1 y N2, el estado
descartable de la referencia de `adopt` (hallazgo 2), la semántica de cola drenada de `archive`
(una tarea `failed` es terminal; las enlazadas exigen `completed`), los ajustes del delta
`forja-adoption`, ADOPTION y ENGINEERING, y las evidencias `evidence/VAL3-E2E.md` (motor) y
`evidence/E2E-OPERADOR.md` (operador fuera del motor, recorridos con ciclos).

El hallazgo 1 (datos de uso en el historial) es una decisión de Dirección: no lo reevalúes, solo
indica si su resolución sigue pendiente.

Entrega un único archivo `review/REVIEW3-CODEX.md`: estado de cada punto verificado, hallazgos
nuevos con gravedad P0–P3 y veredicto técnico («publicable», «publicable tras corregir …», «no
publicable»), separado de la decisión pendiente de Dirección.
