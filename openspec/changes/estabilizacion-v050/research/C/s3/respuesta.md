# Guardia ante una referencia modificada · estabilizacion-v050

Evidencia congelada del 11/12/2026, SHA común `31efd084ac1e4535f814c4f5b96b59c027c545b7`. La ficha de misión consigna `main` en `15fcfd6`, a Claude Code (Opus 5.5) como coordinador desde las 20:52 y la publicación sin autorizar. Al intervenir, comprueba la identidad y la base registradas de la misión, el estado, la cuota y la autorización del siguiente ciclo. `corpus/handoffs/2026-12-11-estabilizacion-v050.md:24–38` · `corpus/docs/MISSIONS.md:9–20`

## 1. Confirmar el bloqueo y su impacto

El coordinador vigente contrasta «Misión activa» con Git (worktree, rama, HEAD y cambios sin confirmar) y la cola. La copia sitúa el trabajo en `D:\dev\worktrees\forja-estabilizacion`, rama `feat/estabilizacion-v050`. Opera con el motor estable de `D:\dev\forja` en `main`. El operador autorizado puede usar estos ejemplos PowerShell, con los marcadores sustituidos por valores verificados. `corpus/handoffs/2026-12-11-estabilizacion-v050.md:31–38` · `corpus/docs/COLLABORATION.md:81–90` · `corpus/docs/MISSIONS.md:82–101`

```powershell
$forja = 'D:\dev\forja\bin\forja.cmd'
$db = 'D:\dev\forja-misiones\estabilizacion-v050\mission.sqlite3'
$mision = 'estabilizacion-v050'
$tarea = '<ID de la tarea Codex bloqueada>'
& $forja mission --db $db status $mision --json
& $forja mission --db $db handoff $mision $tarea
& $forja mission --db $db report $mision --output '<informe-fechado>.md'
```

Localiza la causa exacta, el estado de pausa, los intentos y las dependientes directas e indirectas. En el handoff identifica la predecesora directa completada que produjo la referencia, su ruta dentro del alcance, su vigencia, la incidencia y el SHA-256 registrado. Calcula el SHA-256 de los bytes actuales y documenta la diferencia o la ausencia del archivo. Deja constancia de fecha y secuencia de evento en el informe privado y enlázalo desde «Misión activa». Si el motivo efectivo es otro, detén este procedimiento y atiende esa causa. El bloqueo corta nuevas admisiones y drena lo ya admitido. `corpus/docs/MISSIONS.md:9–15` · `corpus/docs/MISSIONS.md:88–113` · `corpus/docs/MISSIONS.md:175–189` · `corpus/docs/COLLABORATION.md:56–60`

## 2. Asegurar la reserva y detener las escrituras

El coordinador anota el incidente y el punto de continuación en «Misión activa». La ficha remite a la base para consultar bloques y reservas operativas. Concilia esa vista con la tabla de «Misión activa», que rige la titularidad. La reserva sigue con el responsable registrado del bloque, también durante el bloqueo, la pausa, la falta de cuota y el cierre en SQLite. Respeta las raíces congeladas: código en el worktree completo y en serie, investigación en `openspec/changes/estabilizacion-v050/research/<TAREA>/` con hasta dos tareas en paralelo y raíces disjuntas. `corpus/handoffs/2026-12-11-estabilizacion-v050.md:46–53` · `corpus/docs/MISSIONS.md:27–32` · `corpus/AGENTS.md:40–46` · `corpus/docs/COLLABORATION.md:117–131`

Si hace falta impedir nuevos arranques durante la intervención, el operador pausa con `& $forja mission --db $db pause $mision --reason '<motivo>'`. Espera al runner activo y confirma en `status` y en la evidencia del supervisor el fin de los árboles admitidos y la ausencia de escrituras concurrentes. Si otro runner tiene la base (`run` devuelve 4), conserva el lock y espera. Ante un intento huérfano, un ciclo autorizado con la base pausada puede conciliarlo sin admitir trabajo nuevo. Si el fin del árbol sigue incierto, mantén el bloqueo y la pausa. `corpus/docs/MISSIONS.md:22–26` · `corpus/docs/MISSIONS.md:88–91` · `corpus/docs/MISSIONS.md:103–117` · `corpus/docs/MISSIONS.md:204–211`

## 3. Elegir la recuperación

**Si se recuperan los bytes registrados**, el titular de la reserva o quien tenga autorización explícita coteja una copia conocida con el SHA-256 de la referencia. Conserva los cambios vigentes y el material necesario para auditoría en un destino autorizado. Restaura los bytes exactos en la ruta registrada y vuelve a comprobar su hash. El operador ejecuta `& $forja mission --db $db resolve $mision $tarea --reason '<restauración y evidencia verificada>'`. `resolve` reevalúa la causa y conserva el límite de intentos. Consulta de nuevo `handoff` y `status`. Continúa hacia el paso 4 si la referencia figura vigente y la tarea es elegible. Si subsiste un bloqueo, identifica la causa y mantenla detenida hasta resolverla. Para un efecto incierto, acredita su reconciliación con `--evidence '<ruta dentro del alcance de escritura de la tarea>'` y, si procede, el fin del árbol. `corpus/docs/MISSIONS.md:88–95` · `corpus/docs/MISSIONS.md:111–117` · `corpus/docs/MISSIONS.md:212–217` · `corpus/docs/COLLABORATION.md:123–131`

**Si los bytes faltan o ya se requiere un insumo distinto**, el coordinador acuerda y registra un plan revisado con el alcance, el origen de la evidencia y el impacto sobre cada dependiente. Conserva el historial, los hashes y el grafo ya registrados. Las tareas son inmutables tras el alta. Usa IDs nuevos para las tareas sustitutas y para las dependientes cuyos enlaces deban cambiar. Declara sus `depends_on`, su base, sus salidas y su configuración autorizada. El operador puede usar `& $forja mission --db $db add $mision --file '<lote-revisado.json>'` y, si el plan aprobado retira una tarea pendiente, lista o bloqueada, `& $forja mission --db $db cancel $mision '<ID retirado>' --reason '<motivo y referencia al plan>'`. Si hay efectos o procesos inciertos, reúne las evidencias exigidas antes de cancelar. Las tareas antiguas no migran al grafo nuevo ni se habilitan por una cancelación. Mantén detenido el trabajo afectado hasta consultar el grafo nuevo y comprobar que las entradas requeridas están vigentes. `corpus/docs/MISSIONS.md:9–20` · `corpus/docs/MISSIONS.md:27–50` · `corpus/docs/MISSIONS.md:87–96` · `corpus/docs/MISSIONS.md:103–117`

## 4. Autorizar el siguiente ciclo y cerrar el incidente

El coordinador comprueba dependencias, referencias vigentes, permisos, reservas y margen de intentos. El operador autorizado verifica la cuota en vivo con `& $forja quota status` y `& $forja quota check codex`. El motor aplica antes de cada inicio la política de misión: reserva QA del 10 %, mínimo semanal del 30 % y mínimo del 15 % en 5 h. Si la observación es insuficiente, ausente, antigua o inválida, queda `blocked/quota` sin consumir intento. Con las condiciones verificadas y la autorización vigente, el operador levanta la pausa, si la hay, y abre un ciclo separado con una concesión explícita para cada tarea Codex autorizada. Cada reintento necesita otra concesión. `corpus/handoffs/2026-12-11-estabilizacion-v050.md:24–29` · `corpus/docs/MISSIONS.md:54–70` · `corpus/docs/MISSIONS.md:225–229` · `corpus/docs/COLLABORATION.md:104–109`

```powershell
& $forja mission --db $db resume $mision --reason '<condiciones verificadas>'
& $forja mission --db $db run $mision --allow-codex '<ID autorizado para este ciclo>'
& $forja mission --db $db status $mision
```

El driver documentado (`bash D:/dev/forja-misiones/estabilizacion-v050/driver.sh`) usa `run --allow-codex all`. Úsalo solo con autorización para ese alcance. Gestiona la espera por cuota y se detiene ante tareas manuales de Claude o bloqueos no recuperables. Si vuelve un bloqueo persistente (`2`), consulta `status`. Un `3` indica trabajo en espera y un `1` indica fallo terminal o cancelación. Las dependientes se habilitan cuando su predecesora requerida se completa y se cumplen las demás condiciones. El coordinador registra el resultado, acepta el bloque cuando corresponda y anota expresamente cualquier liberación o transferencia con entrega, SHA y trabajo restante, tras comprobar que no haya ejecución concurrente y preservar cambios sin confirmar. Hasta esa anotación, el titular conserva la reserva. `corpus/handoffs/2026-12-11-estabilizacion-v050.md:39–44` · `corpus/docs/MISSIONS.md:14–20` · `corpus/docs/MISSIONS.md:54–59` · `corpus/docs/MISSIONS.md:103–109` · `corpus/docs/COLLABORATION.md:117–131`
