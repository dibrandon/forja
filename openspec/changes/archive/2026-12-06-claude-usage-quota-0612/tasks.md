# Tasks

## 1. Investigación y prueba

- [x] 1.1 Revisar la documentación oficial de `/usage`, statusline, modo `-p` y Agent SDK; verificado con citas de code.claude.com (06/12/2026).
- [x] 1.2 Prueba mínima real con Claude Code 2.1.337; verificada con `model <synthetic>`, `num_turns 0`, `duration_api_ms 0`, `total_cost_usd 0` y sin procesos residuales.

## 2. Fuente `/usage`

- [x] 2.1 `forja/quota/claude_usage.py`: localización del ejecutable, invocación fija sin shell, lectura de stream-json, salvaguarda de inferencia y normalización; verificado con un ejecutable simulado (correcto, sin `usage_report`, inferencia, silencio) en `tests/test_claude_usage.py`.
- [x] 2.2 Caché, intervalo mínimo, respaldo y `--offline` en `service.py`; verificado con pruebas de intervalo, fallo con observación previa, caché dañada y desactivación.
- [x] 2.3 `doctor` con ejecutable y consulta `/usage`; statusline como aviso; verificado por prueba y ejecución real (`claude_usage: /usage respondió sin inferencia en 1.8 s con 2 límites`).

## 3. Validación real y documentación

- [x] 3.1 `forja quota status` y `--json` reales desde PowerShell y Git Bash; verificados el 06/12/2026 a las 20:36 (Claude `claude-usage` con ventanas de 5 h y 7 días, Codex `codex-app-server`; segunda llamada desde la caché, sin procesos residuales).
- [x] 3.2 `docs/QUOTA-MONITOR.md` y conocimiento (K-012, K-013) actualizados con fuentes, limitaciones y uso.

## Workflow follow-up

- Archivar después de `quota-monitor-0612`, cuando el responsable lo autorice.
