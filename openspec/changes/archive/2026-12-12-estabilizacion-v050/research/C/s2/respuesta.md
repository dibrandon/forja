# Guardia de FORJA ante una referencia de entrada modificada

1. **Confirmar la misión y quién decide.** La instantánea del 11/12/2026 identifica a Claude Code como coordinador, al motor estable de `D:\dev\forja` como operador sobre `D:\dev\worktrees\forja-estabilizacion` (rama `feat/estabilizacion-v050`) y deja la publicación sin autorización. SHA común de la instantánea `31efd084ac1e4535f814c4f5b96b59c027c545b7`. Al operar, contrasta identidad, base, rama y cambios pendientes con Git y la cola. Verifica permisos, reservas y autorizaciones en «Misión activa». Si discrepan la identidad, el alcance o la autoridad, detén la intervención hasta conciliarlos. (corpus/handoffs/2026-12-11-estabilizacion-v050.md:24–38, corpus/AGENTS.md:18–24, corpus/docs/COLLABORATION.md:81–90)

   ```powershell
   $forja = 'D:\dev\forja\bin\forja.cmd'
   $db = 'D:\dev\forja-misiones\estabilizacion-v050\mission.sqlite3'
   $mision = 'estabilizacion-v050'
   $tarea = '<ID de la tarea Codex bloqueada>'
   ```

2. **Diagnosticar y registrar el corte.** El operador consulta estado, causa, pausa, intentos y límite. Identifica los dependientes directos y transitivos afectados. En el handoff de la tarea localiza la predecesora directa completada que produjo la referencia, su ruta dentro del alcance, SHA-256, vigencia e incidencia. Compara el hash registrado con el de la ruta efectiva y distingue contenido cambiado, archivo ausente y otros bloqueos. Anota motivo e impacto en «Misión activa» y enlaza el informe privado con fecha y secuencia de evento. Las tres consultas de FORJA son de solo lectura y prescinden de cuota. (corpus/docs/MISSIONS.md:9–20, corpus/docs/MISSIONS.md:33–37, corpus/docs/MISSIONS.md:82–101, corpus/docs/MISSIONS.md:175–190, corpus/docs/COLLABORATION.md:44–60)

   ```powershell
   & $forja mission --db $db status $mision --json
   & $forja mission --db $db handoff $mision $tarea
   & $forja mission --db $db report $mision --output '<informe.md>'
   Get-FileHash -LiteralPath '<ruta efectiva de la referencia>' -Algorithm SHA256
   ```

3. **Asegurar que han cesado las escrituras.** El bloqueo cierra la admisión del ciclo y deja drenar los intentos ya admitidos. Si se requiere un corte sostenido para reparar o revisar el plan, el operador autorizado pausa la misión y coordina la parada del driver. Espera al runner y verifica en el resultado del supervisor que terminaron los árboles de procesos admitidos. Conserva el lock mientras pueda haber un runner activo. Si queda un huérfano, un ciclo autorizado con la base pausada puede conciliarlo sin admitir trabajo nuevo. Si el cierre sigue incierto, mantén la pausa y el bloqueo hasta acreditarlo. El responsable reconcilia cualquier efecto incierto y aporta evidencia dentro del alcance de escritura de la tarea. (corpus/docs/MISSIONS.md:22–26, corpus/docs/MISSIONS.md:111–117, corpus/docs/MISSIONS.md:204–211, corpus/handoffs/2026-12-11-estabilizacion-v050.md:39–44)

   ```powershell
   & $forja mission --db $db pause $mision --reason '<motivo y punto de continuación>'
   & $forja mission --db $db status $mision
   ```

4. **Si se recuperan los bytes registrados, restaurar y recomprobar.** El coordinador confirma quién tiene permiso y reserva sobre la ruta. Ese responsable conserva los cambios pendientes, coteja el SHA-256 de la copia recuperada con el registrado y restaura los bytes exactos en la ruta registrada. Verifica el hash en destino y pide al operador autorizado que ejecute `resolve`. Adjunta `--evidence '<ruta de evidencia>'` cuando se reconcilie un efecto incierto. Comprueba con `handoff` y `status` que la referencia está vigente, el bloqueo se ha levantado y la tarea puede volver a ser elegible con intentos disponibles. `resolve` conserva el límite de intentos. Si queda otro bloqueo, diagnostícalo antes de seguir. (corpus/docs/MISSIONS.md:92–95, corpus/docs/MISSIONS.md:111–117, corpus/docs/MISSIONS.md:175–190, corpus/docs/COLLABORATION.md:117–131)

   ```powershell
   & $forja mission --db $db resolve $mision $tarea --reason '<restauración y SHA-256 comprobado>'
   & $forja mission --db $db handoff $mision $tarea
   & $forja mission --db $db status $mision
   ```

5. **Si faltan los bytes o la tarea original ya no es viable, acordar otro plan.** Mantén detenida la cadena afectada. El coordinador registra en «Misión activa» el alcance revisado, la fuente aceptada, la validación y los responsables. Conserva el historial y los hashes registrados. Las tareas dadas de alta son inmutables. El operador registra un lote con IDs nuevos para las sustituciones y los dependientes que deban cambiar de predecesora. Declara las dependencias, la base, las salidas y las raíces autorizadas. Cancela las tareas obsoletas que estén en estado cancelable si el plan lo prevé, con evidencia de reconciliación para efectos inciertos y acreditación del fin del árbol para procesos inciertos. Verifica el grafo y los estados tras el alta. Detente si falta autorización, una entrada aceptada o una ruta de escritura autorizada. (corpus/docs/MISSIONS.md:9–20, corpus/docs/MISSIONS.md:27–50, corpus/docs/MISSIONS.md:86–96, corpus/docs/COLLABORATION.md:117–131)

   ```powershell
   & $forja mission --db $db add $mision --file '<lote revisado.json>'
   & $forja mission --db $db cancel $mision '<ID obsoleto cancelable>' --reason '<motivo aprobado>'
   & $forja mission --db $db status $mision --json
   ```

6. **Autorizar y verificar el siguiente ciclo.** El coordinador comprueba en vivo cola, permisos, cuota y autorización. Esta misión aplica la reserva QA Codex del 10 %, el mínimo semanal del 30 % y el mínimo del 15 % en 5 h. El motor lo verifica antes de cada inicio. Una observación insuficiente, ausente, antigua o inválida deja `blocked/quota` sin consumir intento. Si hay pausa, el operador autorizado ejecuta `resume` y luego un `run` separado. Cada intento Codex necesita una concesión explícita para ese ciclo. El driver de la misión usa `--allow-codex all`, espera y resuelve bloqueos de cuota y se detiene ante tareas manuales Claude o bloqueos no recuperables. Úsalo solo con ese alcance autorizado y sin otro runner activo. Tras el ciclo consulta `status`. La salida 0 indica que todo se completó, 1 señala fallo terminal o cancelación, 2 bloqueo persistente, 3 espera y 4 que otro runner tiene la base. (corpus/handoffs/2026-12-11-estabilizacion-v050.md:24–44, corpus/docs/MISSIONS.md:54–70, corpus/docs/MISSIONS.md:88–114, corpus/docs/COLLABORATION.md:81–90)

   ```powershell
   & $forja quota status
   & $forja quota check codex
   & $forja mission --db $db resume $mision --reason '<reanudación autorizada, si estaba pausada>'
   & $forja mission --db $db run $mision --allow-codex '<ID elegible y autorizado>'
   & $forja mission --db $db status $mision --json
   ```

7. **Verificar dependientes y reserva.** Cada dependiente puede avanzar cuando sus predecesoras requeridas constan completadas, sus referencias están vigentes y cumple las demás condiciones de admisión. Confirma estados y hashes antes de dar por recuperada la cadena. El agente registrado conserva su reserva durante el bloqueo, la pausa, la falta de cuota, la cancelación o el cierre en SQLite. El coordinador registra la aceptación de bloque y cualquier liberación o transferencia explícita en «Misión activa», con estado de entrega, SHA y trabajo restante. Antes de transferir, confirma que no hay ejecución concurrente y conserva los cambios pendientes. Si la concurrencia sigue incierta, deja intacto ese alcance. (corpus/docs/MISSIONS.md:9–20, corpus/AGENTS.md:40–46, corpus/docs/COLLABORATION.md:56–64, corpus/docs/COLLABORATION.md:117–131)
