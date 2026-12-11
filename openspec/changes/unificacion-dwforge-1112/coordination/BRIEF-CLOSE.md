# Bloque CLOSE · Puntuación E, V.3 y consolidación V.4

Lee `coordination/BRIEF-C-COMUN.md`, `tasks.md` §9–§10, `coordination/V2-EJECUCION.md` y
`coordination/E-EJECUCION.md` (los escribe Claude con las rutas privadas de las ejecuciones
reales y lo que observó).

0. **Defecto de timeout (E3).** Tras un timeout en Windows, el supervisor deja
   `process_uncertain` («El proceso raíz aún no está señalado») aunque el Job Object ya cerró el
   árbol (`E-EJECUCION.md`). Reproduce el defecto con una prueba: un shell que supere su timeout
   debe acabar en un estado cierto (`failed` con motivo timeout y árbol confirmado vacío) cuando
   el Job confirma que no quedan procesos. Mantén `process_uncertain` solo cuando la
   confirmación sea realmente imposible. Corrígelo con el cambio mínimo.
   También en el runbook de V.2 y en E-PROTOCOLO: `Get-Command codex.exe` falla con la
   instalación npm; documenta la ruta nativa del paquete (`V2-EJECUCION.md`) o resuélvela sin
   ejecutar el shim. Y en `docs/MISSIONS.md`: `Get-Content -Encoding UTF8` para leer el informe
   en Windows PowerShell 5.1.
1. **E (tarea 9.3).** Las salidas ciegas están en
   `D:\dev\forja-misiones\unificacion-dwforge-1112\e-ciegas\` y la rúbrica en
   `...\e-review\rubrica.json`. Puede que tu sandbox no te deje leerlas; si es así, dilo y
   puntúa a partir de lo que el coordinador haya copiado. Hay 2 sesiones válidas (una pareja
   A/B) y la segunda pareja está incompleta: aplica la regla de §9 tal cual. Puntúa las 4 salidas de E a ciegas: el coordinador te da
   `E-CIEGAS/` con las salidas renombradas al azar; el mapeo está en la zona privada y solo lo
   abres **después** de puntuar. Usa la rúbrica congelada y mide los tokens desde las capturas
   que registró FORJA. Escribe `E-RESULTADO.md` con la regla de aceptación de §9: no
   recomiendes la optimización como definitiva si no se cumple.
2. **V.3 (tarea 10.3).**
   - Ensaya el rollback sobre una **copia** temporal del repositorio (clone local), nunca sobre
     `D:\dev\forja`: comprueba que el tag `pre-unificacion-20261211` restaura `02993fc` y que la
     versión estable sigue leyendo la cuota.
   - Escribe `V-INVENTARIO-RETIRADA.md`: recursos de DW Forge, ubicaciones, consumidores, qué
     conservar como respaldo y cuánto tiempo, qué decide Dirección, e instrucciones de borrado
     **manual** para Dirección. No borres ni muevas nada.
   - Escribe `docs/ROLLBACK.md` si `docs/MISSIONS.md` no cubre ya el procedimiento.
3. **V.4 (tarea 10.4, tu parte).** `V-RESULTADO.md`:
   - tabla de los 16 puntos con su evidencia (V.1 pruebas y V.2 ejecución real), con estado
     DEMOSTRADO / PARCIAL / NO DEMOSTRADO;
   - comparativa antes/después (FORJA 02993fc frente a la rama);
   - consumo observado.
   Marca las tareas `[x]` que queden cumplidas.

Entrega `RESULT-CLOSE.md` y `COMMIT-CLOSE.txt`.
