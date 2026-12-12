# Retirada definitiva de DW Forge

Orden de Dirección del 12/12/2026. Codex coordinó la misión `retirada-dwforge` con FORJA v0.5.0
desde las 12:57 CET. El expediente privado de FORJA está en
`D:\dev\forja-misiones\cierre-fundacional\retirada-dwforge`.

## Recuperación de A1

Se retiraron 76.248 ACE Deny heredadas de 76.248 objetos de `CodexSandboxOffline`. Las cuatro DACL
raíz coincidieron con las copias anteriores a A1. La comprobación elevada cubrió 87.978 objetos sin
errores. La comprobación independiente con el usuario normal enumeró 8.943 directorios y abrió
79.035 archivos. El cotejo preservó los propietarios, el grupo, los indicadores de la DACL y las
demás entradas observadas antes de la reparación. [Auditoría de recuperación](../a1/AUDITORIA-RECUPERACION.md).

Dirección autorizó dos avisos UAC. El primero pasó el ensayo con un archivo de otro propietario y
se detuvo al interpretar las copias originales UTF-16LE sin BOM. El segundo aplicó la reparación a
las 13:06 CET. La comparación histórica de las DACL y propietarios descendientes queda indeterminada
donde A1 carecía de un registro anterior al incidente.

## Respaldo y restauración

La custodia local `D:\DW-Forge-Custodia\dw-retirada-20261212-131117` usa EFS y una DACL limitada
a la cuenta de Dirección. Se verificó la apertura de la copia del certificado EFS mediante su
contraseña protegida con DPAPI. La recuperación comprobada corresponde al usuario de este host.

- Cuatro árboles con 79.035 archivos y 8.943 directorios. Los archivos restaurados se cotejaron
  uno a uno mediante SHA-256. Incluye trabajo no versionado, los cinco clones de Reparto dentro
  del runtime, evidencia histórica y configuraciones en un paquete de acceso restringido.
- 24 repositorios restaurados desde bundles en repositorios nuevos. Pasaron cotejo de refs y
  `git fsck --full`, incluidas ambas refs `forge-work` y las revisiones separadas de los worktrees.
- 69 bases SQLite copiadas mediante la API de respaldo, restauradas y comprobadas con
  `PRAGMA integrity_check`. El archivo de árboles conserva los ficheros originales y sus sidecars.
- Se reprodujeron las huellas SHA-256 del paquete y se registró la del manifiesto por separado.
  Las dos carpetas temporales se retiraron tras la comprobación posterior y la huella se verificó
  de nuevo.

Los cuatro árboles superaron su cotejo antes de que Git rechazara saltos CRLF en la entrada de
`update-ref` y en `alternates`. Se corrigió la escritura a LF binario y se reanudó desde Git usando
los árboles ya restaurados. Los dos perfiles externos se copiaron a EFS antes de retirar una
entrada de proyecto de cada uno. El perfil Codex requirió una escritura con bloqueo exclusivo
cuando Windows rechazó el reemplazo del archivo.

## Conocimiento preservado

El [índice técnico](../../../../../docs/knowledge/DW-FORGE-ARCHIVO.md) reúne procedencia y rutas de
recuperación del transporte Ollama, los modelos locales, los workers y el Director, la autonomía y
OpenCode. Conserva resultados, límites de cada ensayo, problemas encontrados y el código al que
corresponden. Los datos de runtime y la evidencia de laboratorio permanecen en la custodia privada.

## Desvinculación y retirada física

Codex eliminó una entrada de DW Forge de cada perfil de Claude y Codex. El cotejo semántico confirmó
que el resto de ambos perfiles conservó su contenido. Se descartaron lanzadores externos entre
3.443 accesos directos. La revisión de proyectos vinculados encontró menciones documentales de
ensayos en Reparto, cuyos dos repositorios principales tienen sus directorios Git propios.

Tras comprobar la huella del respaldo, los consumidores y las rutas de archivos, Codex retiró el
worktree de delegación situado en `.runtime/delegations`, los worktrees externos
`dw-forge-integration-13`, `dw-forge-local-worker-11` y `dw-forge-local-worker-12`, y la raíz
`D:\dev\central-agentes-lab` con sus lanzadores internos, evidencia y runtime. La baja de cada
worktree se registró antes de eliminar el repositorio principal.

## Validación posterior

- Quota Monitor consultó las fuentes de suscripción de Claude y Codex desde el host y ambos
  proveedores obtuvieron admisión. Los registros de uso observados quedan en el expediente privado.
- La suite con Git Bash disponible en el proceso registró 235 casos, con 232 aprobados y tres
  omitidos por falta de privilegio para crear enlaces simbólicos en el usuario normal. Esos tres
  casos habían pasado durante el recorrido elevado de A1.
- La misión `comprobacion-retirada-dwforge` verificó la ausencia física de las cuatro raíces. Shell
  registró el estado del host y Codex confirmó el resultado. Claude auditó el JSON copiado a su
  ámbito de lectura con la misma huella que el original. Hubo cuatro tareas vigentes completadas
  y dos canceladas que conservan los intentos sustituidos. El código 1 del ciclo conserva ese historial.
- La búsqueda posterior examinó 929 procesos, 322 servicios, 206 tareas programadas visibles sin
  elevar, los perfiles editados y los puertos 8794 y 8796. Registró cero coincidencias operativas.
  El inventario elevado de A1 había cubierto 286 tareas. En el motor de FORJA quedan seis menciones
  de procedencia en cabeceras Python.
- OpenSpec pasó la validación estricta del cambio y nueve especificaciones. Tras archivar el
  cambio, la validación estricta pasó las nueve especificaciones y quedaron cero cambios activos.

## Coordinación y cierre

Codex ejecutó la recuperación, el respaldo y la retirada. Claude solo participó en la revisión
de la evidencia posterior mediante FORJA. Dos intentos quedaron sin salida al aplicar su contrato
de lectura restringido y al interpretar el primer marcador como una inspección del host. El tercer
intento verificó el JSON local con un criterio de aceptación explícito.

La ETA inicial de FORJA quedó no disponible por falta de duraciones comparables. Los hitos,
las observaciones de cuota y la duración hasta confirmar la publicación se guardan en la cola y
el expediente privado. El archivo de OpenSpec incorpora la especificación vigente del motor de misión.
