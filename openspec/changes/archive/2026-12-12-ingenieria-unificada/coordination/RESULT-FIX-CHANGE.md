# RESULT-FIX-CHANGE · Revisión de `forja change`

**Misión** `ingenieria-unificada` · **Tarea** `FIX-CHANGE`

| Hallazgo | Corrección y prueba |
| --- | --- |
| 2 y 4 · Aislamiento global | El adaptador fija `XDG_CONFIG_HOME` y `XDG_DATA_HOME` en `<forja_home>/openspec/xdg/{config,data}`. `test_init_updates_only_forja_project_registry` ejecuta `init --tools none` con OpenSpec real y compara los bytes o la ausencia del registro en los directorios de usuario simulados. Comprueba que el nuevo registro solo aparece en el área de FORJA. |
| 4 · Raíz canónica | Las operaciones de proyecto requieren un `openspec/` local que OpenSpec pueda reconocer. El adaptador reserva la creación de la raíz para `init`. Rechaza `store:` también en `config.yml` y con sintaxis YAML compacta, y `new` comprueba la ubicación del cambio creado. Pruebas `test_change_rejects_missing_or_empty_root_even_below_an_openspec_project`, `test_rejects_store_in_yaml_and_yml_before_creation` y `test_new_rejects_success_without_the_expected_directory`. |
| 4 · Diagnóstico | El passthrough permite los diez comandos de lectura indicados y rechaza los selectores de store. Ayuda y versión pueden consultarse sin raíz de proyecto. Prueba `test_passthrough_allows_only_read_commands_in_the_local_root`. |
| 3 · Identidad SQLite | La lectura usa una instantánea en solo lectura de la misión. Contrasta el ID y la raíz con el proyecto o el worktree registrado como `scope_root`. Las pruebas `test_sync_rejects_mismatched_mission_and_project_without_writing`, `test_sync_accepts_registered_worktree_and_explicit_mission` y `test_archive_rejects_foreign_queue_and_displaced_link` cubren el rechazo de bases ajenas y el uso de una misión explícita válida. |
| 5 · Archivo | `archive` exige el esquema efectivo `spec-driven` y una cola con todas sus tareas en `completed` o `cancelled`. Una casilla enlazada sigue requiriendo `completed`. Pruebas `test_archive_rejects_open_queue_even_without_linked_checkboxes`, `test_archive_rejects_custom_schema_before_sync_or_archive` y `test_archive_rejects_missing_input_incomplete_task_and_open_checkbox`. |
| 8 y 13 · Plan | `plan` conserva el lote existente salvo reemplazo explícito con `--force`. Si el lote está vacío, avisa por stderr y conserva la salida JSON `[]` cuando se usa stdout. Las casillas ya marcadas conservan su avance local. Pruebas `test_plan_protects_existing_output_and_reports_an_empty_retry` y `test_plan_produces_a_repeatable_batch_accepted_by_mission_add`. |
| 9 y 10 · Archivo de tareas | `sync` rechaza `tasks.md` simbólico. El parser termina el elemento antes del cierre de comentario y rechaza un enlace desplazado en `plan`, `sync` y `archive`. Pruebas `test_sync_rejects_tasks_symlink_before_reading`, `test_plan_links_inside_comment_before_its_closing_marker`, `test_plan_and_sync_reject_displaced_links` y `test_archive_rejects_foreign_queue_and_displaced_link`. |
| 11 · Estado | La deriva no calculable se muestra como «desconocida» o como `drift: null` con `error` en JSON. La consulta de un cambio devuelve 3. `test_status_uses_queue_and_drift_and_supports_change_without_queue` cubre texto, JSON, base ausente, ID ajeno y consulta de conjunto. |

Las pruebas están en `tests/test_change_cli.py`, `tests/test_change_tasks.py` y
`tests/test_change_openspec_real.py`. Las 32 pruebas dirigidas terminaron con código 0 y una
omisión. Se ejecutaron las dos pruebas con OpenSpec 2.2.0 y Node 24.11.1. Una comprobación
adicional con esas versiones creó, validó estrictamente y archivó un cambio sintético
`spec-driven` en un temporal y verificó el `tasks.md` archivado.

## Suite completa

Comando `python -X utf8 -m unittest discover -s tests -t .`. Código de salida 1.

```text
..................................ss..............................s.........................EE..................E.................................s..............................ss.......s..........s.s.................................................................................................
======================================================================
ERROR: test_silent_process_times_out (tests.test_claude_usage.ClaudeUsageTest.test_silent_process_times_out)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\dev\worktrees\forja-v060\forja\quota\claude_usage.py", line 86, in _run
    out, err = proc.communicate(timeout=timeout)
               ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\subprocess.py", line 1220, in communicate
    stdout, stderr = self._communicate(input, endtime, timeout)
                     ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\subprocess.py", line 1644, in _communicate
    raise TimeoutExpired(self.args, orig_timeout)
subprocess.TimeoutExpired: Command '['C:\\Python314\\python.exe', 'D:\\dev\\worktrees\\forja-v060\\tests\\fixtures\\fake_claude.py', '-p', '/usage', '--output-format', 'stream-json', '--verbose', '--safe-mode', '--strict-mcp-config', '--no-session-persistence', '--tools', '', '--permission-prompts', 'none']' timed out after 2 seconds

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "D:\dev\worktrees\forja-v060\tests\test_claude_usage.py", line 82, in test_silent_process_times_out
    claude_usage.read_usage(self.home / "cwd", 2, CMD)
    ~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\dev\worktrees\forja-v060\forja\quota\claude_usage.py", line 139, in read_usage
    proc = _run(cmd or command(), timeout, cwd)
  File "D:\dev\worktrees\forja-v060\forja\quota\claude_usage.py", line 89, in _run
    proc.communicate(timeout=5)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "C:\Python314\Lib\subprocess.py", line 1220, in communicate
    stdout, stderr = self._communicate(input, endtime, timeout)
                     ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\subprocess.py", line 1644, in _communicate
    raise TimeoutExpired(self.args, orig_timeout)
subprocess.TimeoutExpired: Command '['C:\\Python314\\python.exe', 'D:\\dev\\worktrees\\forja-v060\\tests\\fixtures\\fake_claude.py', '-p', '/usage', '--output-format', 'stream-json', '--verbose', '--safe-mode', '--strict-mcp-config', '--no-session-persistence', '--tools', '', '--permission-prompts', 'none']' timed out after 5 seconds

======================================================================
ERROR: test_silent_process_times_out (tests.test_claude_usage.ClaudeUsageTest.test_silent_process_times_out)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "C:\Python314\Lib\shutil.py", line 693, in _rmtree_unsafe
    os.rmdir(fullname)
    ~~~~~~~~^^^^^^^^^^
PermissionError: [WinError 32] El proceso no tiene acceso al archivo porque está siendo utilizado por otro proceso: 'C:\\Users\\kuro\\AppData\\Local\\Packages\\sandbox.{4d6295f2-2bfb-4f9a-a3f4-0e942325a0a1}\\AC\\Temp\\tmpfwairxeo\\cwd'

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "C:\Python314\Lib\tempfile.py", line 930, in onexc
    _os.unlink(path)
    ~~~~~~~~~~^^^^^^
PermissionError: [WinError 5] Acceso denegado: 'C:\\Users\\kuro\\AppData\\Local\\Packages\\sandbox.{4d6295f2-2bfb-4f9a-a3f4-0e942325a0a1}\\AC\\Temp\\tmpfwairxeo\\cwd'

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "C:\Python314\Lib\shutil.py", line 707, in _rmtree_unsafe
    os.rmdir(path)
    ~~~~~~~~^^^^^^
PermissionError: [WinError 32] El proceso no tiene acceso al archivo porque está siendo utilizado por otro proceso: 'C:\\Users\\kuro\\AppData\\Local\\Packages\\sandbox.{4d6295f2-2bfb-4f9a-a3f4-0e942325a0a1}\\AC\\Temp\\tmpfwairxeo\\cwd'

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "C:\Python314\Lib\tempfile.py", line 930, in onexc
    _os.unlink(path)
    ~~~~~~~~~~^^^^^^
PermissionError: [WinError 5] Acceso denegado: 'C:\\Users\\kuro\\AppData\\Local\\Packages\\sandbox.{4d6295f2-2bfb-4f9a-a3f4-0e942325a0a1}\\AC\\Temp\\tmpfwairxeo\\cwd'

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "D:\dev\worktrees\forja-v060\tests\test_claude_usage.py", line 30, in tearDown
    self.tmp.cleanup()
    ~~~~~~~~~~~~~~~~^^
  File "C:\Python314\Lib\tempfile.py", line 975, in cleanup
    self._rmtree(self.name, ignore_errors=self._ignore_cleanup_errors)
    ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\tempfile.py", line 955, in _rmtree
    _shutil.rmtree(name, onexc=onexc)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\shutil.py", line 852, in rmtree
    _rmtree_impl(path, dir_fd, onexc)
    ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\shutil.py", line 697, in _rmtree_unsafe
    onexc(os.rmdir, fullname, err)
    ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\tempfile.py", line 945, in onexc
    cls._rmtree(path, ignore_errors=ignore_errors,
    ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                repeated=(path == name))
                ^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\tempfile.py", line 955, in _rmtree
    _shutil.rmtree(name, onexc=onexc)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\shutil.py", line 852, in rmtree
    _rmtree_impl(path, dir_fd, onexc)
    ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\shutil.py", line 711, in _rmtree_unsafe
    onexc(os.rmdir, path, err)
    ~~~~~^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\tempfile.py", line 945, in onexc
    cls._rmtree(path, ignore_errors=ignore_errors,
    ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                repeated=(path == name))
                ^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\tempfile.py", line 955, in _rmtree
    _shutil.rmtree(name, onexc=onexc)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\shutil.py", line 852, in rmtree
    _rmtree_impl(path, dir_fd, onexc)
    ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\shutil.py", line 711, in _rmtree_unsafe
    onexc(os.rmdir, path, err)
    ~~~~~^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\shutil.py", line 707, in _rmtree_unsafe
    os.rmdir(path)
    ~~~~~~~~^^^^^^
PermissionError: [WinError 32] El proceso no tiene acceso al archivo porque está siendo utilizado por otro proceso: 'C:\\Users\\kuro\\AppData\\Local\\Packages\\sandbox.{4d6295f2-2bfb-4f9a-a3f4-0e942325a0a1}\\AC\\Temp\\tmpfwairxeo\\cwd'

======================================================================
ERROR: test_version_timeout_kills_grandchild_through_shim (tests.test_codex.AppServerClientTest.test_version_timeout_kills_grandchild_through_shim)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\dev\worktrees\forja-v060\forja\quota\codex_appserver.py", line 58, in codex_version
    out, err = proc.communicate(timeout=timeout)
               ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\subprocess.py", line 1220, in communicate
    stdout, stderr = self._communicate(input, endtime, timeout)
                     ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\subprocess.py", line 1644, in _communicate
    raise TimeoutExpired(self.args, orig_timeout)
subprocess.TimeoutExpired: Command '['C:\\Users\\kuro\\AppData\\Local\\Packages\\sandbox.{4d6295f2-2bfb-4f9a-a3f4-0e942325a0a1}\\AC\\Temp\\tmp65p16uj0\\codex_shim.cmd', '--version']' timed out after 2 seconds

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "D:\dev\worktrees\forja-v060\tests\test_codex.py", line 74, in test_version_timeout_kills_grandchild_through_shim
    codex_appserver.codex_version(timeout=2)
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "D:\dev\worktrees\forja-v060\forja\quota\codex_appserver.py", line 61, in codex_version
    proc.communicate(timeout=5)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "C:\Python314\Lib\subprocess.py", line 1220, in communicate
    stdout, stderr = self._communicate(input, endtime, timeout)
                     ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\subprocess.py", line 1644, in _communicate
    raise TimeoutExpired(self.args, orig_timeout)
subprocess.TimeoutExpired: Command '['C:\\Users\\kuro\\AppData\\Local\\Packages\\sandbox.{4d6295f2-2bfb-4f9a-a3f4-0e942325a0a1}\\AC\\Temp\\tmp65p16uj0\\codex_shim.cmd', '--version']' timed out after 5 seconds

----------------------------------------------------------------------
Ran 296 tests in 132.645s

FAILED (errors=3, skipped=9)
```

Los tres errores proceden de dos pruebas de cuota. `test_silent_process_times_out` agotó el
plazo al recoger el proceso simulado y volvió a fallar al eliminar su directorio ocupado.
`test_version_timeout_kills_grandchild_through_shim` agotó el plazo al recoger el proceso del
shim simulado. Las dos pruebas reprodujeron los mismos tres errores sobre una copia aislada de
`474e029` extraída con `git archive`, sin las correcciones de esta tarea. Esa ejecución selectiva
informó `Ran 2 tests in 24.180s` y `FAILED (errors=3)`. El proceso del shim también mantuvo
ocupada la copia temporal durante el primer intento de limpieza.

## Pendiente de comprobación

- Windows denegó crear un enlace simbólico real con `WinError 1314`. Pasó la prueba que simula
  el enlace y comprueba el rechazo antes de leer o escribir.
- Esta tarea no volvió a ejecutar el kit E2E con ciclos, las pruebas opcionales de adopción con
  OpenSpec real ni recorridos sobre proyectos reales. Tampoco se verificó la ejecución en
  Linux o macOS.
