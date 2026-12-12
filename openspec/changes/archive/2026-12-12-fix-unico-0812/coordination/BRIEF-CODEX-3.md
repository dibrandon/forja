# Brief Codex 3 · Revisión de la v4 y del plan del piloto (solo lectura)

- **Base:** `feat/fix-unico-v0.3.1` en `D:\dev\forja`, `HEAD` actual. Tus revisiones anteriores
  están en `coordination/REVIEW-CODEX-1.md` y `REVIEW-CODEX-2.md`.
- **Modo:** solo lectura, sin remotos. **Papel:** revisor independiente (tareas 2.4 y 5.0).

## B · Saneamiento v4 (tarea 2.4)

Archivos: `….sanitized-v4` y `….manifest-v4.md` en la carpeta de backups de FORJA. Resuelve la
ruta real como indica el manifiesto. El archivo vivo es `~/.codex/rules/default.rules`.

1. Integridad: el archivo vivo es idéntico a la v4, y la v4 es la copia original sin las líneas
   del manifiesto.
2. Ausencia de permisos globales **residuales** de escritura o de ejecución indirecta en las 34
   reglas que quedan: 29 `Get-Content` con ruta fija, 2 `Select-Object`, `Test-Path`,
   `Write-Output` y `git rev-parse`. Ten en cuenta cualquier argumento posterior al prefijo.
3. El procedimiento de restauración del manifiesto v4.

Veredicto: aprobado, aprobado con cambios o rechazado.

## C · Plan del piloto (tarea 5.0)

Revisa `docs/PILOTO-GIT.md` **antes** de que se ejecute. ¿Faltan casos? ¿Algún resultado
esperado es incorrecto? ¿Es correcta la clasificación de los casos que bloquean la instalación?
¿El entorno descrito (remoto bare con `receive.denyNonFastForwards`, `receive.denyDeletes` y un
hook `update` sobre `main`) es suficiente para T03, T12 y T13?

El repositorio del piloto ya existe en `D:\dev\forja-pilotos\` y lo puedes inspeccionar sin
escribir.

Comprueba también que tus hallazgos de la revisión 2 en A y en la normativa quedan resueltos en
el `HEAD` actual.

## Entregable

Respuesta final de 60 líneas como máximo. Cada hallazgo con gravedad, evidencia y propuesta.
