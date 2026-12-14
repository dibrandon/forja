# Plan de recuperación y reversión de DEV-MODE

Misión `dev-mode` · 14/12/2026. Qué hacer si algo falla durante la migración o después.

## 1. Reversión por fase

| Fallo en | Estado de los discos | Acción |
| --- | --- | --- |
| F0 (respaldo) | Sin cambios | Repetir el respaldo; **no se avanza sin G0** |
| F1 (reducir D:) | D: reducida o reducción fallida | Windows: ampliar D: de nuevo en Administración de discos. Si D: no monta: `chkdsk D: /f` y, si no basta, restaurar D: desde la imagen |
| F2 (instalación) | Particiones Linux creadas; posible `EFI/ubuntu` en una ESP | Arrancar Windows desde el menú del firmware; `bcdedit /enum firmware` → `bcdedit /delete {id}` de la entrada de Ubuntu; borrar las particiones Linux del disco 0; ampliar D:; si hay `EFI\ubuntu` en la ESP de Windows, borrarla (`mountvol S: /S`) o restaurar la copia de F0 |
| F3 (driver NVIDIA) | Linux instalado | Elegir el kernel anterior o «recovery» en GRUB; `apt purge 'nvidia-*'` y volver a instalar la versión anterior empaquetada; Timeshift «base» |
| F4–F8 | Linux operativo | Timeshift «base» restaura el sistema; los datos de `/srv` no se tocan |
| Cualquiera, con Windows dañado | — | Restaurar la imagen Clonezilla del disco afectado |

## 2. Incidentes después de la migración

| Incidente | Recuperación |
| --- | --- |
| Una actualización rompe el driver o el arranque gráfico | GRUB → kernel anterior; Timeshift; el driver está retenido con `apt-mark hold`, así que solo cambia cuando se decide |
| Frase LUKS olvidada | Clave de recuperación custodiada fuera del equipo (añadida con `cryptsetup luksAddKey` el día 1). Sin ella, los datos de Linux no se pueden recuperar: los repositorios están en GitHub y en los bundles; FORJA, en restic |
| Disco 0 dañado | Windows sigue en el disco 1; restaurar Linux desde restic (datos) y reinstalar con el manifiesto; D: desde la imagen |
| Custodia EFS inaccesible en Windows | Importar el `.pfx` de F0 (frase aparte) en el perfil de Windows; si no, la copia `/EFSRAW` + `.pfx` en otro Windows |
| Pérdida de credenciales de agentes | Volver a iniciar sesión (no se copian; nada que restaurar) |
| Base SQLite de una misión corrupta | `PRAGMA integrity_check`; restaurar desde restic o la copia `.backup` previa |
| Volver a Windows como entorno de desarrollo | Windows conserva todo lo de antes de la migración (repositorios en D:, Ollama y modelos en C:): basta con arrancarlo |

## 3. Pruebas periódicas de recuperación

- Mensual: `restic check` y restauración de un directorio de prueba.
- Trimestral: arrancar Windows y comprobar la custodia (abrir un archivo).
- Tras cada actualización mayor: comprobar que GRUB ofrece Windows.
