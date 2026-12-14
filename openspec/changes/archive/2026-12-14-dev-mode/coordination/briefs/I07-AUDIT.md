# Brief I07-AUDIT · Auditoría de portabilidad de FORJA a Linux (solo lectura)

**Misión:** `dev-mode` (orden de Dirección del 14/12/2026, `openspec/changes/dev-mode/ORDEN-DIRECCION.md`,
apartado I07). **Coordinador:** Claude Code. **Ejecutor:** Codex.

## Objetivo

Medir el esfuerzo real de llevar FORJA a Linux (destino previsto: una distribución de escritorio
moderna, x86_64, systemd, cgroups v2, Python ≥ 3.11). **No implementar nada.**

## Qué auditar

1. **FORJA v0.6.0**: es exactamente el árbol de este worktree (`HEAD` = `1759bdb`, tag `v0.6.0`).
   Paquete `forja/`, `bin/`, `tests/`, `templates/` y la skill `.claude/skills/forja/` y
   `.agents/skills/forja/`.
2. **Rama candidata v0.7.0** (`feat/inteligencia-hibrida`, congelada): léela **solo desde el almacén
   de objetos de Git**, desde este worktree:
   `git diff --stat 1759bdb feat/inteligencia-hibrida`, `git show feat/inteligencia-hibrida:<ruta>`,
   `git grep <patrón> feat/inteligencia-hibrida -- <rutas>`. Interesan sobre todo
   `openspec/changes/inteligencia-hibrida/validation/` (kits i01–i04) y cualquier cambio en `forja/`.
   **Prohibido** entrar o ejecutar nada en `D:\dev\worktrees\forja-v070` y en
   `D:\dev\forja-misiones\inteligencia-hibrida` (misión congelada por Dirección).

## Dimensiones obligatorias (orden I07)

PowerShell · WMI y CIM · Windows Job Objects · lanzadores `.cmd` · rutas absolutas · gestión de
procesos (creación, grupos, señales, terminación de árboles, `CREATE_NO_WINDOW`) · bloqueos de
archivos (`msvcrt`/`fcntl`, renombrado atómico) · permisos (ACL frente a modos POSIX, `0o700`) ·
contadores de hardware (RAM, *commit charge*, GPU, temperaturas) · codificaciones y finales de
línea (cp1252, `-X utf8`, CRLF, `.gitattributes`) · detección de ejecutables (`.exe`, `.cmd`,
`shutil.which`, PATHEXT, ruta de `claude`/`codex`/`npm`) · almacenamiento y recuperación de
credenciales (dónde leen Claude y Codex sus credenciales y cómo las consulta FORJA para las cuotas).

Añade cualquier otra dependencia de plataforma que encuentres (por ejemplo `LOCALAPPDATA`,
nombres reservados de Windows, tipo de unidad, `os.replace` sobre archivos abiertos, `signal`).

## Clasificación (obligatoria por dependencia)

1. Compatibilidad inmediata (ya existe rama POSIX y es verosímil que funcione; dilo y di cómo
   comprobarlo). 2. Adaptación pequeña. 3. Adaptación significativa. 4. Rediseño necesario.

Para cada dependencia: archivo y línea (`ruta:línea`), mecanismo Windows, equivalente Linux
concreto (por ejemplo `os.setsid`/`killpg`, `prctl(PR_SET_PDEATHSIG)`, `pidfd`, `systemd-run
--scope`/cgroup v2 `cgroup.kill`, `fcntl.flock`, `/proc/meminfo`, `nvidia-smi`, `XDG_STATE_HOME`),
clase 1–4, esfuerzo estimado (horas, marcado como estimación) y pruebas afectadas.

Presta atención especial a `forja/mission/process.py` y `process_windows.py`: el supervisor de
procesos cualificado solo existe en Windows y bloquea todo intento automático en otras plataformas.
Describe qué contrato cumple hoy (terminación acreditada del árbol, límites, códigos) y qué diseño
Linux lo cumpliría con garantías equivalentes o mejores (cgroups v2 vía `systemd-run --user
--scope`, grupos de procesos, `pidfd`), con sus riesgos.

## Cómo trabajar

- Solo lectura fuera de tu carpeta de salida. No ejecutes la batería de pruebas (escribe archivos
  temporales); análisis estático con `git grep`, `rg` o lectura directa.
- Separa en el informe **hecho comprobado** (con `ruta:línea`), **estimación** e **hipótesis**.
- Nada de credenciales, tokens ni datos de uso de cuentas en el informe.

## Salida (única)

`openspec/changes/dev-mode/research/I07/I07.md`, en español, con:

1. Resumen (5–10 líneas): veredicto de portabilidad y esfuerzo total estimado por clase.
2. Tabla de dependencias v0.6.0 (una fila por dependencia, columnas anteriores).
3. Tabla de dependencias exclusivas de v0.7.0 (kits y cambios de la rama).
4. Diseño propuesto del supervisor POSIX (contrato, mecanismo, riesgos, pruebas).
5. Orden de trabajo recomendado para la portabilidad (qué primero y por qué) y qué puede validarse
   el mismo día de la migración con la batería existente.
6. Lo que no se pudo determinar.
