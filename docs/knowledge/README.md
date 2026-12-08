# Conocimiento transversal

Lo que no pertenece a un producto sino a nuestra forma de desarrollar: problemas de colaboración,
soluciones, configuraciones, experiencias con herramientas, contexto, cuotas, experimentos.

## Cómo proponer una entrada

Cualquier agente que descubra una mejora reutilizable trabajando en otro proyecto la propone aquí,
en una rama `docs/knowledge-<tema>` de FORJA, sin tocar ese otro proyecto. Cada entrada lleva:

- **Estado**: `PROPUESTA` (sin comprobar), `EN PRUEBA`, `VALIDADA` (con evidencia) o
  `DESCARTADA` (se conserva con el motivo).
- **Fuente y fecha**: dónde y cuándo se observó.
- **Evidencia**: commit, informe, prueba o salida real. Sin evidencia no pasa de `PROPUESTA`.

- **Nivel de autoridad** (desde v0.3.1, D-020): cada entrada es por defecto una **experiencia**
  (informativa). Una **buena práctica** es una recomendación con evidencia y condiciones de
  validez: se indica en el resumen. Las **normas** solo las aprueba Dirección y viven en
  COLLABORATION, GIT-WORKFLOW o DECISIONS, no aquí.
- **Rectificaciones**: un diagnóstico rectificado no se borra. Se marca «Rectificado el
  AAAA-MM-DD» y se enlaza la entrada que lo corrige.

Nada se incorpora a la metodología, a AGENTS.md ni a las plantillas mientras esté en `PROPUESTA`
o `EN PRUEBA`. Una entrada que cambia el comportamiento de una herramienta de FORJA pasa además
por OpenSpec. Decisiones transversales: [../DECISIONS.md](../DECISIONS.md).

## Entradas

| Id | Tema | Estado | Fuente | Resumen |
| --- | --- | --- | --- | --- |
| K-001 | Git en worktrees | VALIDADA | RP2, 05/12/2026 | El sandbox de Codex lanzado desde Claude no puede escribir el índice Git compartido de un worktree: deja los cambios sin commit y el integrador hace el commit indicando `Implemented by Codex, reviewed and committed by Claude.` **Rectificado el 2026-12-08 (K-017):** el índice es de cada worktree, no compartido; Codex tampoco escribe `.git` fuera de un worktree; el fallo depende de la protección del sandbox y de las reglas de ejecución |
| K-002 | Cuota Codex | VALIDADA | Auditoría de cuota 06/12/2026 (`nuevo-reparto-v2/auditoria-cuota-codex-2026-12-06`) | La delegación desde Claude hereda modelo y esfuerzo de `~/.codex/config.toml`. `gpt-6.2-astra` gastó unas 4,6 veces más ventana de 5 h por llamada que `gpt-6.2-sol` con el mismo esfuerzo; `ultra` añade subagentes. Fijar modelo y esfuerzo por encargo. El global era Astra/`ultra` desde el 05/12 por la tarde y volvió a `gpt-6.2-sol`/`high` el 06/12 a las 16:58 (fecha de modificación de `config.toml`); las ejecuciones con Astra desde Claude se explican por esa herencia, no por opciones de lanzamiento |
| K-003 | Cuota Codex | VALIDADA | FORJA, 06/12/2026 | `account/rateLimits/read` de Codex App Server devuelve la cuota actual sin crear sesiones; es mejor fuente que el último `rate_limits` de los JSONL, que puede tener horas |
| K-004 | Windows | VALIDADA | FORJA, 06/12/2026 | La consola de Windows usa cp1252: los scripts Python que imprimen texto no ASCII fallan con `UnicodeEncodeError`. Ejecutar con `python -X utf8` (con `-I` se ignora `PYTHONIOENCODING`) |
| K-005 | Windows | VALIDADA | RP2 | Vitest carga dos instancias si la ruta empieza por `d:\` en minúscula; usar `Set-Location 'D:\...'` |
| K-006 | OpenSpec | VALIDADA | FORJA y RP2, 06/12/2026 | Las skills de OpenSpec son estándar; la curación de cada proyecto está en `openspec/config.yaml` y AGENTS.md. Regenerar skills con `openspec update`, no editarlas |
| K-007 | Plugin Codex | PROPUESTA | Documento OpenSpec de NensGo, 22/11/2026 | No activar el *review gate* del plugin de Codex: puede encadenar revisiones y agotar límites |
| K-008 | Statusline | EN PRUEBA | FORJA, 06/12/2026 | La extensión de VS Code de Claude Code (2.1.337) no ejecutó `statusLine` tras instalarla; pendiente de comprobar en la CLI interactiva. Desde D-010 la statusline es complementaria (K-012) |
| K-009 | Trazabilidad | RESUELTA (D-018, 08/12/2026) | Enmienda Git, 06/12/2026 | Estándar para registrar agente autor, ejecutor y revisor, modelo y razonamiento por commit. No implementar hasta evaluar trailers, coautoría y metadatos (docs/GIT-WORKFLOW.md §7) |
| K-010 | Codex config | VALIDADA | FORJA, 06/12/2026 | `codex app-server` avisa de que `computer_use.windows.always_allowed_app_ids` en `config.toml` es una clave no reconocida en 0.166.0 (no afecta a la consulta) |
| K-011 | OpenSpec | VALIDADA | FORJA, 06/12/2026 | En `openspec/config.yaml`, una regla con `": "` sin comillas se lee como mapa YAML y OpenSpec **ignora todas las reglas de ese artefacto**, con un aviso solo en stderr. Entrecomillar la regla y comprobar con `openspec instructions <artefacto> --change <cambio> --json` |
| K-012 | Cuota Claude | VALIDADA | FORJA, 06/12/2026 | `claude -p /usage --output-format stream-json` devuelve el objeto estructurado `usage_report` (ventanas `session` y `weekly_all` con porcentaje y reinicio) sin inferencia: `model <synthetic>`, `num_turns 0`, `duration_api_ms 0`, coste 0. Funciona con el binario de la extensión de VS Code (2.1.337) aunque `claude` no esté en PATH |
| K-013 | Windows | VALIDADA | FORJA, 06/12/2026 | Git Bash (MSYS) convierte un argumento que empieza por `/` en ruta de Windows: `claude -p "/usage"` llegó como `C:/Program Files/Git/usage`, Claude Code lo trató como mensaje normal y **hizo una inferencia**. Lanzar comandos con barra sin shell (lista de argumentos) o con `MSYS_NO_PATHCONV=1` |
| K-014 | Sandbox de Codex | VALIDADA | FORJA, pruebas de adopción 06/12/2026 (`codex exec --sandbox workspace-write`, Codex CLI 0.166.0) | En el sandbox `workspace-write` de Codex, `.git` del proyecto es de solo lectura (no puede crear ramas ni commits, tampoco fuera de un worktree), App Server no tiene red (Quota Monitor cae al respaldo JSONL), no puede escribir la caché de `FORJA_HOME` ni lanzar `/usage` (cuota de Claude «desconocida») y `gh` devuelve 401. Codex deja los cambios sin commit y el integrador los confirma; amplía K-001 **Rectificado el 2026-12-08 (K-017, K-018):** la protección de `.git` es correcta, pero «no puede crear ramas ni commits» generaliza de más: ese día no se intentó ningún commit y las ramas fallaron por la forma de los comandos frente a las reglas `allow` |
| K-015 | Git | VALIDADA | FORJA, prueba de adopción 06/12/2026; reproducido con Git 2.38.1 | `git config merge.ff false` hace fallar `git merge --squash` (`options '--squash' and '--no-ff.' cannot be used together`). En proyectos que integran con squash no se fija `merge.ff`; se registra como desviación |
| K-016 | Windows / Git | PROPUESTA | FORJA, prueba de adopción 06/12/2026 (Claude) | Con `core.autocrlf=true` los archivos nuevos de la adopción se guardan con CRLF en la copia de trabajo. Valorar un `.gitattributes` en las plantillas de proyecto; sin probar |
| K-017 | Sandbox de Codex | VALIDADA | Investigación 05 (Claude y Codex), 08/12/2026; documentación oficial *Agent approvals & security* | `workspace-write` protege `<raíz>/.git` y el gitdir resuelto de un archivo `.git` puntero (worktrees), de forma recursiva. Cada worktree tiene su índice y su `HEAD`; objetos y refs son comunes. Dentro del sandbox no hay escritura Git; fuera, solo con escalada aprobada (`on-request`) o con una regla `allow` |
| K-018 | Reglas de Codex | VALIDADA | Investigación 05, 08/12/2026; *Rules*; código de 0.166.0 (`exec_policy.rs`) citado por Codex | Una regla `allow` de `~/.codex/rules` ejecuta el comando **fuera del sandbox sin preguntar, también con `approval_policy = never`**. Se aplica cuando todos los segmentos del comando coinciden; con `if`, variables o `exit $LASTEXITCODE` no coincide y el comando vuelve al sandbox. Sin verificar cómo se trocean los scripts de PowerShell. Explica los resultados contradictorios de INF-1 (NensGo, 29/11), que se diagnosticó como «el primer commit no puede ir en la misma sesión» (**rectificado**) |
| K-019 | Permisos / autoridad | VALIDADA | Investigación 05, 08/12/2026 | Aprobar «siempre» en Codex Desktop o VS Code escribe una regla en el archivo **global** `~/.codex/rules/default.rules`, que se aplica en todos los proyectos. Ejemplo: `git push origin`, aprobado en RP2 (03/12), se ejecutó en NensGo el 04/12 sin preguntar. Esa operación sí estaba autorizada por el responsable; el riesgo es el alcance transversal. Saneado el 08/12: 70 de 104 reglas retiradas (D-016). Buena práctica: revisar el archivo global tras aprobar «siempre» |
| K-020 | Cuota Codex | VALIDADA (fuentes en conflicto) | Expediente 05/09, 08/12/2026: Centro de ayuda de OpenAI y guía de desarrolladores | Con sesión de ChatGPT, el Centro de ayuda dice que auto-review no cuenta para los límites del plan. La guía de desarrolladores dice, sin matices, que «can add to Codex usage». Rectifica la atribución de cuota de la auditoría del 06/12, contaminada por la concurrencia. Auto-review no es autoridad de misión |
| K-021 | Contexto Codex | PROPUESTA | Documentación oficial *AGENTS.md*, 08/12/2026 | Codex deja de añadir archivos AGENTS.md cuando la suma alcanza `project_doc_max_bytes` (32 KiB por defecto). Sin comprobar en local (experimento E06 de `fix-unico-0812`). El AGENTS.md de RP2 ocupa 16,2 KB |
| K-022 | Contexto Claude | VALIDADA | Investigación 09 (Claude), 08/12/2026: registros de RP2 | Tras una compactación automática (07/12, de 353 k tokens), Claude necesitó unas 15 llamadas para recuperar de su propio registro los criterios de Jira que el resumen había perdido. Después de compactar, Claude Code reinyecta CLAUDE.md y la memoria y relee hasta cinco archivos; lo leído de herramientas externas solo sobrevive resumido. Buena práctica: guardar los criterios externos en un archivo antes de usarlos (COLLABORATION §9) |
