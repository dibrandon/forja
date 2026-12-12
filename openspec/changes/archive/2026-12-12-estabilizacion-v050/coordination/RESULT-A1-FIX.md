# Resultado A1-FIX

**Estado** PARCIAL. El kit conserva la evidencia de `clean` y diagnostica el arranque
restringido. El veredicto de A1 sigue en **2, no concluyente**.

**Base SHA** `6e7f54ef47ee15df9155e517e63f26267978f731`, `HEAD` del worktree y motor exportado
en este ensayo. La referencia de misión declara `31efd084ac1e4535f814c4f5b96b59c027c545b7`.
La evidencia real anterior corresponde a `082ef699c3b8d13f7af5611d5261199b46ecdc21`.

## Archivos

Rutas relativas a la raíz del worktree.

- `openspec/changes/estabilizacion-v050/validation/a1_run.py`
- `openspec/changes/estabilizacion-v050/validation/a1_windows.py`
- `openspec/changes/estabilizacion-v050/validation/A1.md`
- `tests/test_a1_trace.py`
- `openspec/changes/estabilizacion-v050/coordination/RESULT-A1-FIX.md`
- `openspec/changes/estabilizacion-v050/coordination/COMMIT-A1-FIX.txt`

## Diagnóstico y cambios

- [HECHO] La ejecución real anterior completó `clean` con 19/19 arranques Python trazados,
  38 procesos y cero indicios. En `lpac` y `appcontainer`, `CreateProcessW` devolvió
  `FileNotFoundError`, `WinError 2`, en `native capture`, con cero procesos. El ejecutable
  que se pidió a Windows ya era la copia temporal de Python, mediante ruta absoluta.
  `evidence/A1/A1-EVIDENCIA.md:5-27` en `6e7f54e` y `validation/a1_run.py:99-115,230-236`
  en `082ef69`.
- [HECHO] En el sandbox de Codex, ambos modos devolvieron `CreateProcessW`, `OSError`,
  `WinError 87`. `GetAppContainerFolderPath` devolvió `0x80070002` para ambos SID derivados.
  El ejecutable copiado arrancó con código 0 en ambos directorios y con su mismo entorno,
  usando el token del lanzador. `icacls /grant` devolvió 0, pero la lectura posterior de la
  DACL en este sandbox mostró ausencia de la ACE del SID en el directorio, el script y el
  ejecutable y sus DLL. El informe ahora recoge esas tres observaciones junto al error exacto.
  `validation/a1_run.py:202-273` y `validation/a1_windows.py:116-121`, cambios A1-FIX.
- [INFERENCIA] El perfil ausente es una explicación plausible para el error del host.
  Microsoft documenta el arranque con un perfil registrado, cuyo almacenamiento incluye el
  sistema de archivos y el registro del usuario. Registrar ese perfil excede el perímetro
  autorizado, incluso con una cuenta estándar. La sonda local confirma que el controlador
  puede arrancar la copia con su token. La causa exacta de `WinError 2` en el host, incluida
  una posible ACE ausente allí, queda sin verificar. [Inicio de un AppContainer](https://learn.microsoft.com/en-us/windows/win32/secauthz/implementing-an-appcontainer) · [Creación de perfil](https://learn.microsoft.com/en-us/windows/win32/api/userenv/nf-userenv-createappcontainerprofile).
- [HECHO] Corregido otro defecto del recorrido restringido. `_winapi.CloseHandle` recibía
  un `ctypes.c_void_p` y lanzaba `TypeError` al cerrar el token consultado. Ahora recibe
  el handle entero. La regresión abre y cierra un token real en Windows.
  `validation/a1_windows.py:124-139` y `tests/test_a1_trace.py:28-37`, cambios A1-FIX.

## Pruebas ejecutadas

| Comando | Resultado |
| --- | --- |
| `python -B -X utf8 -m unittest -v tests.test_a1_trace` | [HECHO] 10/10 en verde. Cubre el handle real y la conservación del error con un control de arranque simulado que no cuenta como ejecución restringida. |
| `python -B -X utf8 openspec/changes/estabilizacion-v050/validation/a1_run.py --out <temporal>` | [HECHO] Salida 2 y ambos informes. `clean` completó con 38 procesos, 19/19 Python trazados, cero activos al finalizar y cero indicios. Los dos arranques restringidos devolvieron `WinError 87`. |
| `openspec.cmd validate --all --strict` | [HECHO] 6/6 válidos. |
| `python -B -X utf8 -m unittest discover -s tests -t .` | [HECHO] 203 casos, 6 omitidos y 3 errores en los mismos dos casos de subprocesos documentados en A1. `test_silent_process_times_out` agotó la espera y encontró `WinError 32` al limpiar. `test_version_timeout_kills_grandchild_through_shim` agotó la espera. |
| `git diff --check` | [HECHO] Código 0. |

## Decisiones y límites

- Se conserva el comando `--out`, los nombres de informes, el esquema `forja.a1/1` y los
  códigos 0/1/2. `launch_diagnostics` aparece solo al fallar `CreateProcessW` en una
  pasada restringida. Las ACL se inspeccionan sin publicar sus entradas ni el SID. Los
  archivos intermedios de diagnóstico se eliminan con el temporal de la pasada.
- [NO VERIFICADO] El sandbox de Codex impide repetir el arranque desde una cuenta estándar
  fuera de AppContainer. Falta ese ensayo para discriminar la causa de `WinError 2` en el
  host y confirmar la denegación del legado con token restringido. La prueba mantiene la
  copia privada de CPython y las concesiones previstas en el temporal.

## Dirección y siguiente paso

Ninguna decisión pendiente para integrar el diagnóstico y la corrección del handle. El
coordinador puede repetir el contrato [A1](../validation/A1.md) fuera del sandbox bajo las
restricciones actuales. Si el host vuelve a rechazar el arranque, el diagnóstico permite
registrar el límite con el código exacto y conservar el veredicto 2.

## Mensaje de commit

[`test(mission): diagnose restricted A1 startup failures`](COMMIT-A1-FIX.txt), con
Context, Changes, Validation y Notes. Cambios en el árbol de trabajo, sin stage ni commit.
