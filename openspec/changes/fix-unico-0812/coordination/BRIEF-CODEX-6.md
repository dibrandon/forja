# Brief Codex 6 · Revisión cruzada final (tarea 9.1, solo lectura)

- **Base FORJA:** `feat/fix-unico-v0.3.1`, `HEAD` actual, frente a `main` (`bbbba66`).
- **Base RP2:** rama `chore/forja-v0.3.1` (`3234e00`) frente a `main` (`1672d6d`) en
  `D:\dev\nuevo-reparto-v2\reparto-bike-2`. Solo lectura: no escribas en RP2.

## Revisa

1. **RP2:** `git diff main...chore/forja-v0.3.1`.
   - ¿Corrige las contradicciones C1–C3 sin tocar Producto ni QA, sin perder particularidades
     legítimas (Jira y Confluence solo Claude; política de cuota del 80 %) y sin borrar historia?
   - ¿Coincide el histórico movido con el original?
   - ¿El bloque FORJA cabe bajo el límite de Codex?
2. **FORJA, revisión transversal** (lista del §4 de la orden). Busca:
   - una norma que permite a cualquiera coordinar frente a otra que exige que Claude integre
     siempre;
   - liberación de reservas por falta de cuota;
   - autorización en cada push frente a una autorización previa válida;
   - incapacidad absoluta de Git atribuida a Codex;
   - lectura de toda la crónica frente a «Misión activa»;
   - fuentes de decisiones sin mantener;
   - desarrollo local presentado como QA o como publicación;
   - plantillas que dupliquen reglas o reinicialicen OpenSpec;
   - recomendaciones de investigación presentadas como norma.
3. **Coherencia del estado:** handoff de la misión, `tasks.md` y `docs/PILOTO-GIT.md`.
   ¿Hay algo marcado como hecho sin evidencia, o una evidencia mal atribuida?

## Entregable

Respuesta final de 70 líneas como máximo:

- veredicto para integrar FORJA y RP2 en local: aprobado, aprobado con cambios o rechazado;
- hallazgos con gravedad, evidencia y propuesta;
- lo no comprobado.
