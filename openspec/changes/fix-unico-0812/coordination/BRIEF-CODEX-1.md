# Brief Codex 1 · Auditoría del plan y revisión del saneamiento (solo lectura)

- **Misión:** FIX único v0.3.1 de FORJA. El estado vigente está en «Misión activa» de
  `D:\dev\forja\handoffs\2026-12-08-fix-unico-v0.3.1.md`.
- **Base:** rama `feat/fix-unico-v0.3.1` de `D:\dev\forja`. El SHA es el `HEAD` actual
  (`git rev-parse HEAD`).
- **Coordinador:** Claude Code. **Tu papel:** revisor independiente (tareas 1.3 y 2.4 de
  `openspec/changes/fix-unico-0812/tasks.md`).
- **Modo:** solo lectura. No edites, no hagas commit y no ejecutes nada que escriba fuera del
  sandbox. No tienes reservas de escritura. No contactes remotos.

## Encargo A · Auditoría del plan

Lee `openspec/changes/fix-unico-0812/` (proposal, specs, design y tasks) y el handoff de la
misión. La orden de Dirección no está en el repositorio: el plan la resume. Busca y clasifica por
gravedad (alta, media o baja):

1. Requisitos de la orden que el plan no cubre o contradice. Los doce puntos están en la matriz
   de cobertura de `design.md`.
2. Riesgos de seguridad o de autoridad: permisos técnicos que se confundan con autoridad, o
   publicación posible sin autorización.
3. Decisiones de diseño D1–D9 que veas más complejas de lo necesario, o con una alternativa más
   simple.
4. Tu propuesta independiente para la alternativa Git (D4 y D5), antes de leer cualquier
   propuesta de Claude. Es la parte O05 del punto 06: escribe tu propuesta como si D4 y D5 no
   existieran y luego compárala.

## Encargo B · Revisión de seguridad del saneamiento

Claude ha saneado `~/.codex/rules/default.rules`:

- copia original: `%LOCALAPPDATA%\forja\backups\codex-default.rules.20261208T2035.bak`;
- archivo saneado: `….sanitized`;
- manifiesto: `….manifest.md`.

Comprueba de forma independiente:

1. Que las 11 reglas retiradas son exactamente las del manifiesto y que no se ha retirado ni
   añadido nada más. Compara la copia original con el archivo vivo.
2. Que no queda ninguna regla `allow` que escriba en Git, publique, despliegue o toque
   credenciales. Revisa también las reglas «conservadas con anotación».
3. Que la verificación es correcta. Usa `codex execpolicy check --rules <archivo> -- <argv>`,
   que no hace inferencia, sobre los mismos casos o sobre otros que te parezcan necesarios.
4. Que la restauración descrita en el manifiesto es suficiente.

## Entregable

Un informe en tu respuesta final, de 120 líneas como máximo, con:

- **A:** hallazgos (gravedad, evidencia, propuesta) y tu propuesta independiente para Git,
  comparada después con D4 y D5;
- **B:** veredicto (aprobado, aprobado con cambios o rechazado), con los casos ejecutados y su
  resultado;
- lo que no pudiste comprobar.

Claude lo guardará en `coordination/REVIEW-CODEX-1.md`. No pegues contenido sensible: ni
credenciales ni el texto completo de los scripts.
