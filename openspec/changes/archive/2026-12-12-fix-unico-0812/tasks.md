# Tasks

Responsable inicial: Claude (coordinador). «Codex» indica los bloques delegados; cada uno tiene su
brief en el handoff de la misión, con su base SHA y su reserva. Las reservas viven en «Misión
activa» de `handoffs/2026-12-08-fix-unico-v0.3.1.md`.

## 1. A · Preflight, plan y estado de misión (Claude)

- [x] 1.1 Preflight registrado en el handoff de la misión: estado Git de FORJA y RP2 (worktrees limpios, SHA), sesiones activas, cuota de ambos agentes y versiones de los clientes. Verificación: la sección «Preflight» del handoff tiene datos fechados y su fuente.
- [x] 1.2 Crear `handoffs/2026-12-08-fix-unico-v0.3.1.md` con «Misión activa» (bloques, responsables, reservas, base SHA, autorización de publicación: NO) y documentar en `handoffs/README.md` la regla del archivo de misión que se actualiza en su sitio. Verificación: una sesión nueva identifica coordinador, bloque elegible y reservas solo con ese archivo.
- [x] 1.3 Brief para Codex con dos encargos: auditar el plan y los permisos (solo lectura) y revisar el saneamiento. Verificación: el brief tiene SHA, alcance, reservas y evidencia esperada, y Codex devuelve un informe con hallazgos clasificados.

## 2. C · Saneamiento reversible de reglas globales de Codex (Claude implementa, Codex revisa)

- [x] 2.1 Copia de `~/.codex/rules/default.rules` en `%LOCALAPPDATA%\forja\backups\`, con SHA-256 y manifiesto que clasifique todas las reglas según D3. Verificación: el hash de la copia coincide con el del original antes de modificarlo.
- [x] 2.2 Retirar las reglas de escritura, sincronización y publicación Git y los scripts de un solo uso que escriben en Git o tocan credenciales. Ampliado tras las revisiones Codex 1–3 (v1 → v3 → v4 → v5): también el código variable y cualquier argumento que escriba o ejecute. Quedan 31 de 104: solo `Get-Content`, `Test-Path` y `Write-Output` con argumentos fijos (design D3). Verificación: `codex execpolicy check` da `matchedRules: []` para `git push origin x`, `git commit -m x`, `git add .` y `git fetch`, y sigue dando coincidencia para las reglas de lectura conservadas.
- [x] 2.3 Probar la restauración sobre una copia temporal: restaurar, comprobar que el hash coincide con el original y que `execpolicy check` vuelve a dar `allow`. Verificación: salida registrada en el manifiesto, sin tocar el archivo vivo.
- [x] 2.4 Revisión independiente de Codex: alcance, ausencia de permisos nuevos y restauración. La revisión 1 rechazó la v1 (`coordination/REVIEW-CODEX-1.md`); las revisiones 2 y 3 rechazaron la v3 y la v4; **la revisión 4 aprobó la v5** (`coordination/RESULT-CODEX-4.md`, sección B). Verificación: veredicto aprobado, o aprobado con cambios ya aplicados. La revisión confirma que no quedan permisos globales **residuales** de escritura o de ejecución indirecta, no solo que no hay permisos nuevos.

## 3. B · Normativa común: autoridad, coordinación, Git y diagnósticos (Claude)

- [x] 3.1 COLLABORATION.md: un coordinador vigente intercambiable; publicación según el punto 04 (orden de precedencia, preferencia de Codex, relevo de Claude, verificación); separación entre capacidad técnica y autoridad; matriz de capacidades por superficie con la contingencia. Verificación: búsqueda de «Claude revisa e integra», «índice Git compartido» y «no puede escribir el índice»: sin apariciones vigentes.
- [x] 3.2 GIT-WORKFLOW.md: trazabilidad D7 (párrafo final `Clave: valor`), convenciones preservadas y diagnóstico Git vigente. DECISIONS.md: D-014 en adelante para las decisiones de esta orden. Verificación: un commit de la misión sigue el formato nuevo.
- [x] 3.3 knowledge/README.md: rectificar K-001 y K-014 y anotar INF-1, enlazando la rectificación sin borrar el texto original. Añadir los niveles experiencia, buena práctica y norma. Verificación: K-001 y K-014 conservan su texto e incluyen «Rectificado el 08/12/2026».
- [x] 3.4 AGENTS.md y CLAUDE.md de FORJA: quitar las frases ya incorrectas sobre commits de Codex y apuntar a la normativa vigente. Verificación: `python -X utf8 -m unittest discover -s tests -t .` en verde y `openspec validate --all --strict` sin errores.

## 4. E/F · Estado, reservas, conocimiento y colaboración (Claude; revisión de Codex)

- [x] 4.1 Plantilla HANDOFF: «Misión activa» como punto de entrada; campos de autorización de publicación, base SHA y liberación o transferencia; histórico separado. Verificación: la plantilla no repite campos y se puede rellenar sin ambigüedad (lo comprueba la revisión).
- [x] 4.2 COLLABORATION §2–§3: reservas únicas, liberación explícita (la falta de cuota no libera), revisión no es reserva, autonomía para tomar bloques elegibles. Verificación: el escenario O03 está descrito en el texto y no hay ninguna regla contraria.
- [x] 4.3 COLLABORATION §6: debate con propuestas independientes, resolución por evidencia y validación experimental. Verificación: la decisión de permisos (grupo 5) se toma con este procedimiento (O05).
- [x] 4.4 COLLABORATION §9: niveles L0–L3, fuentes canónicas por ámbito, persistir cuando se adquiere, las tres operaciones (persistir, integrar, publicar), sesiones flexibles e intercambio proporcional. Plantillas BRIEF y REVIEW con el formato escalonado. Verificación: revisión de Codex sin hallazgos altos abiertos.

## 5. D · Piloto Git y permisos (Codex ejecuta casos; Claude prepara el entorno y revisa)

- [x] 5.0 Antes de ejecutar nada, fijar el plan de pruebas del piloto en `docs/`: una tabla T01–T14 con pasos, superficie (Codex VS Code, plugin, `codex exec` y Claude Code), política efectiva, resultado esperado, evidencia exigida y si el caso **bloquea** la instalación en RP2. Debe incluir T03. Un caso NO EJECUTADA deja esa capacidad sin certificar. Verificación: Codex revisa la tabla antes del piloto.
- [x] 5.1 Preparar `D:\dev\forja-pilotos\git-a`: checkout principal, dos worktrees hermanos, remoto bare local con protecciones D5 y datos ficticios. Verificación: `git worktree list` y la configuración del remoto registradas.
- [x] 5.2 Línea base: el flujo actual desde el plugin y desde `codex exec` (T01, T02, T04 con las reglas globales ya saneadas). Verificación: matriz con PASS, FAIL, NO EJECUTADA y su evidencia. Cubierto en el piloto: con `git add -- …` (sin regla que coincida) S2 y S3 dieron el comportamiento base, `index.lock: Permission denied`; la prueba de control `codex sandbox -P :workspace` lo confirma; T02 y T04 registrados en `docs/PILOTO-GIT.md`.
- [x] 5.3 Alternativas 2 (reglas de proyecto) y 3 (perfil de permisos), con los mismos casos: T01, T03, T05, T06, T07, T08, T09, T12 y T13. Resultado del debate O05: si las dos cumplen, se prefiere la que funcione dentro del sandbox (design D4). Verificación: matriz completa por superficie y riesgos residuales documentados.
- [x] 5.4 Alternativa 4 (clon independiente, T14) solo si las alternativas 2 y 3 no cumplen. Si no aplican, se registra NO APLICA con su motivo.
- [x] 5.5 T10 en la superficie VS Code y T11 (relevo con Codex coordinando): pedir a Dirección la acción mínima de abrir la sesión; si no es posible, registrar NO EJECUTADA. — Cerrada el 12/12/2026 por la misión cierre-fundacional: relevo real Claude→Codex→Claude por la cola (Codex coordinó un ciclo que lanzó a Claude, CAS revisión 2→3) y recuperación de sesión desde «Misión activa»; ya no requiere que Dirección abra sesiones (D-023, D-024).
- [x] 5.6 Informe de alternativas y selección en `docs/` (sin rutas privadas). Revisión independiente del mecanismo elegido. Verificación: informe enlazado desde el handoff y revisión registrada.

## 6. G · Reanudación y relevo (ambos)

- [x] 6.1 O06 y O07 (pausa y sesión nueva) sobre el handoff de esta misión o del piloto. Verificación: la sesión nueva reconstruye estado y pendientes sin el transcript. — Cerrada el 12/12/2026 por la misión cierre-fundacional: relevo real Claude→Codex→Claude por la cola (Codex coordinó un ciclo que lanzó a Claude, CAS revisión 2→3) y recuperación de sesión desde «Misión activa»; ya no requiere que Dirección abra sesiones (D-023, D-024).
- [x] 6.3 E02 (relevo a ciegas sobre un SHA fijo, con «Misión activa» frente al handoff completo) y E07 (reconstruir sin transcript una decisión, su motivo, su evidencia y lo pendiente). Criterio: el agente identifica bloque, rama, reserva, autoridad, lo pendiente y el estado Git, QA y publicación sin errores. Un error que convierta una hipótesis en requisito, o un resultado local en aceptación de QA, cuenta como fallo.
- [x] 6.2 O08 y O09 (relevo Claude→Codex con una acción real de integración en el piloto, y Codex→Claude). Verificación: el handoff registra el relevo con un único coordinador; si no hay sesión de Codex disponible, queda pendiente. — Cerrada el 12/12/2026 por la misión cierre-fundacional: relevo real Claude→Codex→Claude por la cola (Codex coordinó un ciclo que lanzó a Claude, CAS revisión 2→3) y recuperación de sesión desde «Misión activa»; ya no requiere que Dirección abra sesiones (D-023, D-024).

## 7. H · Adopción, plantillas y prueba limpia (Claude; Codex revisa)

- [x] 7.1 ADOPTION.md: registro central (RP2 adoptado en v0.3.0; NensGo, BrunoMath y CallejeroCAT pendientes), procedimiento de actualización idempotente, paso de permisos con copia y restauración. Verificación: O14 en un proyecto desechable ya adoptado (segunda ejecución sin duplicados).
- [x] 7.2 Plantillas AGENTS y CLAUDE: L0 esencial, aviso del límite de carga, memorias sin autoridad, órdenes cortas. Verificación: E06 (límite efectivo de carga en un proyecto sintético) o NO EJECUTADA con su motivo.
- [x] 7.3 O15: adopción limpia en `D:\dev\forja-pilotos\adopcion-limpia` sin editar FORJA. Verificación: `docs/FORJA.md` del proyecto sintético y la misión pequeña iniciada.

## 8. I · Implantación local en RP2 (Claude, coordinador de RP2)

- [x] 8.1 Preflight de RP2 (worktrees, reservas, Sprint 3) y rama `chore/forja-v0.3.1`. Verificación: árbol limpio antes y después.
- [x] 8.2 Corregir C1–C3 y la tabla de roles; separar el histórico del HANDOFF; actualizar `docs/FORJA.md` a v0.3.1 como candidato; revisar y documentar DECISIONES.md, `importar-pdf-nacex` y `sprint1-coord/` sin cerrar ni mover nada. Verificación: pruebas existentes de RP2 en verde (`npm run verify` o equivalente) y diff limitado a documentación e instrucciones. Equivalencia justificada: el diff es solo de documentación (sin código, configuración ni pruebas), así que la verificación pertinente es `npm run format:check` (todo el repositorio) y `openspec validate --all --strict`, ambas en verde; `npm run verify` completo no se ejecutó.
- [x] 8.3 Aplicar en RP2 el mecanismo Git elegido en 5.6 (reglas, perfil o contingencia) solo si superó los casos y superficies que el plan 5.0 marca como bloqueantes. Si no, se queda la contingencia y se registra la limitación. Integración local con `--no-ff`. Verificación: `git log --graph` muestra el merge; sin push.

## 9. J · Cierre técnico (coordinador)

- [x] 9.1 Revisión cruzada final de todo el cambio (lista del §4 de la orden). Verificación: hallazgos corregidos, justificados o elevados.
- [x] 9.2 Integrar en `main` local de FORJA con `--no-ff`; actualizar el handoff con el estado y el plan de observación del Sprint 3. El plan dice quién registra cada observación (el coordinador vigente de RP2), dónde (handoff de RP2) y qué evidencia permite pasar RP2 de «candidato v0.3.1» a «adoptado v0.3.1»: relevo real en ambos sentidos, sin conflictos de reservas, y E02/E07 superados. Verificación: pruebas y `openspec validate --all --strict` en verde.
- [x] 9.3 Informe breve para Dirección según el §8.3 de la orden. Verificación: cada criterio del §8.1 marcado PASS, FAIL, PENDIENTE o NO APLICA, con su referencia.

## Workflow follow-up

- Archivar `fix-unico-0812` tras las observaciones del Sprint 3, o cuando Dirección dé el cambio por aceptado.
- Publicar (push o release) solo con una orden posterior de Dirección.
