# E · Ejecución real (operador: Claude Code, 11/12/2026 18:08–18:16 Madrid)

- **Runner:** `8312736`; el mismo binario nativo que en V.2.
- **Zona privada:**
  - misión: `D:\dev\forja-misiones\unificacion-dwforge-1112\e\`;
  - rúbrica privada: `D:\dev\forja-misiones\unificacion-dwforge-1112\e-review\rubrica.json` (SHA-256 `47bde97c…401b`);
  - copias ciegas: `D:\dev\forja-misiones\unificacion-dwforge-1112\e-ciegas\` (3 archivos anónimos); el cruce está en la zona de la
    misión y no se ha abierto.
  - Registro de consola: `D:\dev\forja-misiones\unificacion-dwforge-1112\logs\e-run.txt`.

| Sesión | Brazo | Intento (UTC) | Resultado | Tokens de entrada (en caché) | Salida | Razonamiento |
| --- | --- | --- | --- | --- | --- | --- |
| E1 | A (lectura completa) | 17:08:15–17:10:17 | completada (0) | 467.218 (420.352) | 4.232 | 117 |
| E2 | B (handoff estructurado) | 17:10:22–17:12:39 | completada (0) | 457.149 (410.240) | 5.621 | 269 |
| E3 | B | 17:12:46–17:15:46 | **timeout de 180 s → `blocked/process_uncertain`** | desconocido | — | — |
| E4 | A | — | no lanzada (dependía de E3) | — | — | — |

- **Lanzamientos Codex reales: 3 de 4** (1 fallo); 0 reintentos.
- Tiempo acumulado de agente: unos 122 + 137 + 180 s.
- Codex en la ventana de 5 h pasó de 40 % a 32 % entre las 18:05 y las 18:12 (cuota agregada,
  con actividad de V.2 incluida).
- **Pareja 1 (orden A/B):** válida. **Pareja 2 (orden B/A):** incompleta; queda así según el
  protocolo.
- **Defecto observado:** tras el timeout, el supervisor no confirmó la señal del proceso raíz
  («El proceso raíz aún no está señalado») y marcó `process_uncertain`. Sin embargo, a las
  18:16 no quedaba ningún proceso de la sesión: el Job Object cerró el árbol. Es un falso
  incierto prudente, que se corrige en CLOSE §0.
