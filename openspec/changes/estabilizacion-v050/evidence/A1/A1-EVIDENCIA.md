# A1 · Independencia de DW Forge

**Veredicto 2 · no concluyente**

HEAD exportado `1fb1bbe00018de4c2b27f53ebe71509745b0a041` · 2026-12-11T21:07:41.574748+00:00
Entorno `Windows 10.0.26200 / Python 3.14.0`

## Ejecuciones

- **clean** · misión completada · 4605 eventos Python · 38 procesos · 19/19 arranques Python trazados · cobertura completa True
  - _winapi.CreateProcess 14, a1.ready 19, ctypes.dlopen 548, import 1484, open 2326, os.listdir 138, os.mkdir 9, os.remove 3, os.rename 1, os.rmdir 2, os.scandir 2, shutil.rmtree 2, sqlite3.connect 34, subprocess.Popen 14.
  - Control directory `D:\dev` · accessible
  - Control directory `D:\dev\central-agentes-lab` · accessible
  - Control directory `D:\dev\worktrees\dw-forge-integration-13` · accessible
  - Control directory `D:\dev\worktrees\dw-forge-local-worker-11` · accessible
  - Control directory `D:\dev\worktrees\dw-forge-local-worker-12` · accessible
  - Control file `D:\dev\central-agentes-lab\README.md` · accessible
  - Control file `D:\dev\worktrees\dw-forge-integration-13\README.md` · accessible
  - Control file `D:\dev\worktrees\dw-forge-local-worker-11\README.md` · accessible
  - Control file `D:\dev\worktrees\dw-forge-local-worker-12\README.md` · accessible
  - Indicios en misión Python 0 · coincidencias nativas 0.
- **lpac** · misión sin completar · 0 eventos Python · 0 procesos · 0/0 arranques Python trazados · cobertura completa False
  - Incidencias de instrumentación `[{'stage': 'native capture', 'type': 'FileNotFoundError', 'winerror': 2, 'operation': 'CreateProcessW', 'returncode': None}]`.
  - Diagnóstico de arranque `{'profile_folder_hresult': '0x80070002', 'sid_allow_ace': {'.': True, 'a1_workload.py': True, 'python': True, 'python/python.exe': True, 'python/python3.dll': True, 'python/python314.dll': True, 'python/vcruntime140.dll': True, 'python/vcruntime140_1.dll': True}, 'same_runtime_without_container': {'exit_code': 3221225781, 'timed_out': False}}`.
  - Indicios en misión Python 0 · coincidencias nativas 0.
- **appcontainer** · misión sin completar · 0 eventos Python · 0 procesos · 0/0 arranques Python trazados · cobertura completa False
  - Incidencias de instrumentación `[{'stage': 'native capture', 'type': 'FileNotFoundError', 'winerror': 2, 'operation': 'CreateProcessW', 'returncode': None}]`.
  - Diagnóstico de arranque `{'profile_folder_hresult': '0x80070002', 'sid_allow_ace': {'.': True, 'a1_workload.py': True, 'python': True, 'python/python.exe': True, 'python/python3.dll': True, 'python/python314.dll': True, 'python/vcruntime140.dll': True, 'python/vcruntime140_1.dll': True}, 'same_runtime_without_container': {'exit_code': 3221225781, 'timed_out': False}}`.
  - Indicios en misión Python 0 · coincidencias nativas 0.

## Entorno, tareas y servicios

- Variables originales con indicadores · 0. El JSON muestra nombres y etiquetas.

- tasks · 206 visibles · 0 coincidencias · consulta válida True.
- services · 322 visibles · 0 coincidencias · consulta válida True.

## Límites

- Win32 registra creación y salida de procesos e imágenes cargadas. El Job contrasta el total y el cierre. La auditoría CPython registra intentos de APIs auditadas tras sitecustomize.
- Los conhost.exe del System32 se contabilizan como procesos de consola de Windows. Se trazan sus imágenes, sin exigirles hook Python ni identidad AppContainer.
- Sin traza kernel de E/S. Quedan fuera lecturas nativas directas, stat y resolución interna de rutas, ficheros auxiliares de SQLite, carga anterior al hook y lecturas/consultas de entorno.
- Las etiquetas en rutas o argumentos son indicios. Una operación auditada puede fallar. Un proceso o imagen legado confirmado cuenta como uso. Los indicios restantes dejan duda.
- El entorno aislado usa un SID sin perfil y sin capacidades. La denegación real se comprueba contra las rutas indicadas, con controles de acceso en la pasada limpia. No enumera todos los alias o ACL.
- Inventario de tareas y servicios visible para la cuenta, por nombre y campos de ejecución. Quedan fuera IPC, intermediarios y acciones de un servicio o tarea ajena a la misión.
- La prueba cubre shell, cierre manual por script y validación shell con el motor real del HEAD. Codex y otros recorridos de FORJA quedan fuera.

El JSON contiene accesos, procesos, imágenes, referencias, controles e indicios.
