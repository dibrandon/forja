<!-- Informe de Codex (gpt-6.2-sol, effort medium, plugin 1.0.6 / CLI 0.166.0, solo lectura), sesión 01a25721, base 909d8e1. Copiado literalmente por Claude. -->

# FORJA v0.3.1 · Informe de revisión Codex 1

Base confirmada en `feat/fix-unico-v0.3.1`, SHA `909d8e197d4c87ff8f1d6b715ec5c508d2f123cb`. Revisé el plan, sus seis deltas de especificación, el handoff y las reglas locales. `openspec.cmd validate fix-unico-0812 --strict` pasó.

## A · Auditoría del plan

La matriz da cobertura documental a los doce puntos resumidos. Los bloqueos principales están en cómo se aplica la autoridad de publicación, cómo se liberan las reservas y qué evidencia habilita la implantación.

| Gravedad | Evidencia y propuesta |
| --- | --- |
| **Alta** | **Puntos 04–05, D4/D5.** Un `allow` persistente para `git push origin` sigue disponible al terminar la misión. `origin` es un alias local y las protecciones propuestas admiten actualizaciones válidas sobre otras referencias. El remoto bare demuestra sus propias protecciones. Exigir una autorización vigente para el repositorio, destino y referencia concretos, vinculada al SHA revisado. Si el mecanismo disponible carece de ese alcance, mantener la publicación bajo aprobación puntual o mediante el relevo autorizado. [D4–D5](/D:/dev/forja/openspec/changes/fix-unico-0812/design.md:91) |
| **Alta** | **Punto 05, D3.** D3 conserva permisos globales ambiguos y la revisión encontró escrituras y ejecución indirecta todavía permitidas. Eso contradice el requisito de retirar permisos persistentes globales que habilitan escrituras fuera del sandbox. Cerrar 2.4 con un criterio explícito para ejecución indirecta y excepciones de Dirección. [D3](/D:/dev/forja/openspec/changes/fix-unico-0812/design.md:65) · [Especificación](/D:/dev/forja/openspec/changes/fix-unico-0812/specs/mission-authority/spec.md:75) |
| **Alta** | **Puntos 02, 07 y 12.** El escenario de adopción permite interpretar que descartar trabajo concurrente basta para tomar un bloque. Continuidad exige liberación o transferencia explícita. Usar esa misma condición en ambas specs y en el caso de prueba. [Adopción](/D:/dev/forja/openspec/changes/fix-unico-0812/specs/forja-adoption/spec.md:38) · [Continuidad](/D:/dev/forja/openspec/changes/fix-unico-0812/specs/mission-continuity/spec.md:79) |
| **Media** | **Puntos 04–08, D4/D9.** El piloto cita casos por ID, omite T03 en el reparto de tareas y deja «pasó el grupo 5» como condición de instalación. Fijar antes del piloto una tabla con pasos, cliente, política efectiva, resultado esperado y evidencia. Incluir Claude Code en la matriz y definir qué casos y superficies bloquean cada instalación. Un `NO EJECUTADA` deja esa capacidad sin certificar. [Piloto](/D:/dev/forja/openspec/changes/fix-unico-0812/tasks.md:34) · [Implantación](/D:/dev/forja/openspec/changes/fix-unico-0812/tasks.md:54) |
| **Media** | **Puntos 01 y 12, D1.** El handoff todavía marca el saneamiento como pendiente pese a que 2.1–2.3 figuran hechos. La revisión de 1.3 requiere ese saneamiento, aunque el handoff indica un orden estricto de 1 a 2. Registrar el bloque C como ejecutado y pendiente de revisión, y expresar la dependencia `2.3 → revisión 1.3/2.4`. Mantener los hitos previos fechados. [Handoff](/D:/dev/forja/handoffs/2026-12-08-fix-unico-v0.3.1.md:31) · [Tareas](/D:/dev/forja/openspec/changes/fix-unico-0812/tasks.md:7) |
| **Media** | **Puntos 03 y 09, D6/D9.** E02 y E07 aparecen en la matriz sin criterio operativo en las tareas. El cierre deja un plan de observación de Sprint 3, pero falta definir quién registra las observaciones y qué evidencia permite pasar de candidato a adoptado. Añadir comprobaciones de recuperación de contexto y una condición de aceptación trazable. [Matriz](/D:/dev/forja/openspec/changes/fix-unico-0812/design.md:177) · [Cierre](/D:/dev/forja/openspec/changes/fix-unico-0812/tasks.md:60) |
| **Baja** | **Puntos 09 y 11, D7/D8.** Mantener los trailers y condicionar `Co-Authored-By` a una contribución real. Expresar Sol y los esfuerzos como valores iniciales del piloto, con el nivel efectivo registrado cuando sea verificable. La especificación deja al agente ajustar la profundidad de trabajo. [D7–D8](/D:/dev/forja/openspec/changes/fix-unico-0812/design.md:143) · [Sesiones](/D:/dev/forja/openspec/changes/fix-unico-0812/specs/knowledge-management/spec.md:95) |

### O05 · Propuesta Git independiente y contraste

Formulada antes de leer D4 y D5. Separaría **escritura local** y **publicación**. Para la primera, probaría por superficie la vía nativa de aprobación puntual, donde exista, con rama, commit e integración `--no-ff` en un repositorio desechable. Para superficies con `never`, probaría un perfil acotado si el cliente ofrece ese control. Si sigue bloqueando Git, aplicaría la contingencia de materialización por el integrador, con atribución y evidencia del bloqueo. Un clon independiente solo merece una prueba si el diagnóstico señala al gitdir común del worktree.

Para publicar, usaría la autorización vigente de Dirección para fijar repositorio, URL efectiva, referencia de destino y SHA revisado. Codex ejecutaría con el control puntual disponible y verificaría la referencia resultante. Claude asumiría el relevo previsto si Codex está impedido. Una autorización inequívoca ya registrada basta para la parte operativa. La aprobación técnica obligatoria de la superficie conserva su función.

D4 comparte la línea base, la contingencia y el piloto aislado. Probaría el perfil acotado antes que un `allow` de proyecto fuera del sandbox. D5 aporta defensa del servidor frente a reescrituras, borrados y ramas protegidas. Mantendría esa defensa y ampliaría T12 con una referencia distinta en el mismo remoto, un destino fuera del autorizado y una misión con autorización vencida. D2 y D6 ya son simples con una sola tabla de reservas y enlaces a fuentes existentes.

## B · Saneamiento de reglas globales

**Veredicto: rechazado para cerrar 2.4.** La retirada de las 11 reglas pasa. La garantía de que las reglas restantes se limitan a operaciones aceptables sigue abierta.

- **Integridad verificada.** Al quitar únicamente las líneas originales `5, 6, 7, 8, 9, 23, 55, 62, 63, 96, 104`, la reconstrucción coincide byte a byte con el archivo vivo. Pasó de 104 a 93 reglas. SHA-256 de la copia `51a775df…1b22` y del saneado y el vivo `11589622…8edf`, ambos conformes al manifiesto.
- **Permisos residuales.** Las líneas originales 26, 28 y 56 permiten `npm run check`, `npm run build` y `npm test` con el código que defina el proyecto. La 1 instala paquetes, la 61 ejecuta `npx --yes` para inspeccionar un proyecto de Vercel, la 102 permite una eliminación recursiva con guardas y la 103 permite una lectura remota de Git. La 32 permite crear un directorio y falta en las anotaciones. Los casos confirman el permiso efectivo de esas reglas en el archivo; los efectos de sus comandos dependen del entorno. Retirar o acotar los permisos globales de escritura y ejecución de código variable, y registrar explícitamente las excepciones que apruebe Dirección.
- **Restauración.** La copia validada basta para recuperar el contenido original. Conviene documentar que vuelve a habilitar permisos amplios, conservar el estado vigente si hubo cambios posteriores, comprobar el hash de ambos extremos y repetir las pruebas tras reiniciar sesiones y brokers afectados.

Ejecuté **27 casos por archivo** con `codex-cli 0.166.0`, usando `execpolicy check --rules <archivo> -- <argv>` sobre la copia, el saneado y el vivo. La comprobación de política evaluó los argumentos sin ejecutar los comandos.

| Casos | Copia original | Saneado y vivo |
| --- | --- | --- |
| `git add`, `commit`, `switch`, `pull`, `merge`, `fetch`, `push origin`; Vercel deploy; tres scripts retirados de escritura Git y acceso a credenciales | `allow` en los 11 | `matchedRules: []` en los 11 |
| Git `status`, `branch --show-current`, `diff`, `rev-parse`, `log`, `ls-remote` con argumentos fijos y `rg` | `allow` | `allow` |
| Instalación npm, `check`, `build`, `test`, creación de directorio, inspección Vercel, dos scripts de diagnóstico y borrado con guardas | `allow` | `allow` |

## Límites de la comprobación

- La orden original y los expedientes 05 y 09 quedaron fuera de la revisión. Contrasté su resumen en el plan. Quedan sin probar el piloto Git, la propagación a plugin y VS Code, la restauración efectiva y las protecciones del servidor.
- `git status` falló en el sandbox. `git ls-files` y `git diff --cached` confirmaron que los artefactos revisados coinciden con la base y que el índice carecía de cambios preparados. El árbol general tenía cambios en curso fuera del perímetro. No edité archivos del proyecto ni de reglas, ni ejecuté operaciones Git remotas.
- La primera consulta de cuota intentó actualizar su caché y el sandbox bloqueó la escritura final. Repetí con `--offline`. La cuota de Claude quedó desconocida y Codex aportó una observación local de sesión.
