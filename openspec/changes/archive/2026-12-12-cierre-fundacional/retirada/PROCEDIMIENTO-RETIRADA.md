# Retirada definitiva de DW Forge

[HECHO] La orden de retirada del 12/12/2026 transfiere a Codex la ejecución y eliminación tras comprobar la recuperación de A1 y restaurar el respaldo. La orden anterior queda como antecedente. El [inventario](INVENTARIO-FINAL.md) identifica la base de partida y [D-030](../../../../../docs/DECISIONS.md) registra el cambio de autoridad.

[NO VERIFICADO] C2 preparó estos comandos para ejecutar por etapas en PowerShell en el host, con las cuentas propietarias y elevación puntual cuando se necesite. El cierre A1 y la ejecución del procedimiento requieren evidencia propia.

## 0a. Restaurar los permisos de DW Forge

El [informe de auditoría](../a1/AUDITORIA-RECUPERACION.md) documenta el alcance, el respaldo
original disponible y los defectos del reparador inicial. Codex ejecuta el
[reparador revisado](../a1/restaurar_acl_a1.ps1) con elevación puntual. El ensayo comprueba la
operación contra un archivo de otro propietario. El reparador verifica las DACL originales de las
cuatro raíces, registra un inventario completo y comprueba la identidad, propietario y cada ACE
después de la escritura. Un error de lectura o enumeración impide emitir el marcador de verificación.
La evidencia y las huellas SHA-256 se conservan en el expediente privado de la misión.

## 0. Confirmar A1 y detener el sistema

[INFERENCIA] Abrir el expediente A1 de §5 y registrar el SHA probado, el veredicto favorable de independencia y las superficies cubiertas. Un resultado inconcluso o una dependencia activa bloquea la retirada física. Reservar la ventana de mantenimiento con los operadores y evitar nuevos arranques durante ella.

~~~powershell
$ErrorActionPreference = 'Stop'
function Invoke-Checked([scriptblock]$Command) {
    $global:LASTEXITCODE = 0
    & $Command
    if ($LASTEXITCODE -ne 0) { throw "Código de salida $LASTEXITCODE" }
}
$dw = 'D:\dev\central-agentes-lab'
$forja = 'D:\dev\forja'
$gitDir = Join-Path $dw '.git'
$expr = 'central-agentes-lab|dw[- ]forge|(?:launch_local_worker|central_mcp|local_worker_mcp|project_worker_mcp|opencode_central)\.py'
$registered = @(Invoke-Checked { git --git-dir=$gitDir worktree list --porcelain })
$registered
$processes = @(Get-CimInstance Win32_Process)
$processes | Where-Object {
    $_.ProcessId -ne $PID -and ($_.ExecutablePath -match $expr -or $_.CommandLine -match $expr)
} | Select-Object ProcessId,ParentProcessId,Name
Get-NetTCPConnection -State Listen | Where-Object LocalPort -eq 8794 |
    Select-Object LocalAddress,LocalPort,OwningProcess
$services = @(Get-CimInstance Win32_Service | Where-Object {
    ($_.Name + ' ' + $_.DisplayName + ' ' + $_.PathName) -match $expr
})
$services | Select-Object Name,State,StartMode
$tasks = @(Get-ScheduledTask | Where-Object {
    $_.TaskName -match $expr -or @($_.Actions | Where-Object {
        ($_.Execute + ' ' + $_.Arguments + ' ' + $_.WorkingDirectory) -match $expr
    }).Count -gt 0
})
$tasks | Select-Object TaskName,TaskPath,State
~~~

[INFERENCIA] **Resultado esperado.** Dirección valida también los wrappers, los procesos hijos y los puertos alternativos de A1. Cierra de forma ordinaria cada sesión identificada y espera al cierre de su árbol. Si hay tarea o servicio exclusivo de DW vivo, use Stop-ScheduledTask o Stop-Service con su identificador verificado, acuerde una ventana sin reactivación y repita las consultas. Para un proceso huérfano, compruebe PID, identidad y descendientes antes de Stop-Process -Id. Mantenga los disparadores compartidos bajo control de su titular.

[INFERENCIA] **Parada.** Si falta acceso para comprobar algún consumidor, reaparece un proceso, un disparador puede reactivar DW o no se puede atribuir un escritor de SQLite, resolverlo con su titular antes del respaldo. Registrar a quién pertenecen las cinco copias Reparto dentro de R y cualquier trabajo local que requiera preservación. No reutilizar la ventana tras un nuevo arranque.

## 1. Crear respaldo privado

En la ejecución de `retirada-dwforge`, ambos volúmenes del host estaban descifrados por BitLocker.
Codex preparó una carpeta con EFS y DACL exclusiva de la cuenta custodia y verificó la lectura
y el cifrado en una muestra. El [respaldo operativo](respaldo_dwforge.py) conserva los cuatro
árboles completos, separa las configuraciones sensibles dentro de la custodia y restaura cada
árbol, bundle y SQLite antes de registrar la huella del manifiesto. El resto de esta sección
conserva los pasos manuales del procedimiento de partida.

[INFERENCIA] Elegir una carpeta nueva en un volumen local cifrado, fuera de las raíces de DW y de Git. Comprobar espacio para árboles, paquetes y una restauración íntegra. Dar acceso solo a Dirección y al custodio que designe. Revisar inventario y reglas de exclusión antes de copiar. Los ficheros de autenticación, secretos y configuraciones con credenciales quedan fuera de las copias ordinarias. Si aparecen secretos en el historial, evidencia o backups de configuración, detenerse y resolver con el custodio antes de generar la copia de ese ámbito. La copia física SQLite conserva los registros históricos en almacenamiento privado y el expediente de retirada solo anota metadatos.

~~~powershell
$vault = Read-Host 'Ruta existente del volumen cifrado de custodia'
$vault = (Resolve-Path -LiteralPath $vault).ProviderPath
Get-Acl -LiteralPath $vault | Select-Object Owner,AccessToString
if ($vault -notmatch '^[A-Za-z]:\\' -or
    $vault -match '^[A-Za-z]:\\dev(?:\\|$)') { throw 'Seleccione una custodia local fuera de dev' }
$backup = Join-Path $vault ('dw-retirada-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
if (Test-Path -LiteralPath $backup) { throw 'La carpeta de respaldo ya existe' }
$null = New-Item -ItemType Directory -Path $backup
$stage = Join-Path $backup 'temporal'
$packet = Join-Path $backup 'paquete'
$null = New-Item -ItemType Directory -Path $stage,$packet
$roots = [ordered]@{
    oficial = $dw
    v13 = 'D:\dev\worktrees\dw-forge-integration-13'
    v12 = 'D:\dev\worktrees\dw-forge-local-worker-12'
    v11 = 'D:\dev\worktrees\dw-forge-local-worker-11'
}
$delegacion = Join-Path $dw '.runtime\delegations\5b2a007f-2795-4318-a10c-429a809d3c1f\worktree'
$removePaths = @($delegacion,$roots.v13,$roots.v12,$roots.v11)
$observed = @($registered | Where-Object { $_ -like 'worktree *' } |
    ForEach-Object { $_.Substring(9).Replace('/','\') })
if (Compare-Object (@($dw) + $removePaths) $observed) { throw 'Cambió el inventario de worktrees' }
~~~

[INFERENCIA] La comparación anterior cubre R y los cuatro worktrees. Registrar rutas canónicas y revisar archivos no versionados, cambios y staging con git --no-optional-locks -C RUTA status --short --untracked-files=all. Si hay junctions o enlaces, revisar sus destinos con Get-Item -LiteralPath RUTA -Force y darles respaldo explícito cuando contengan trabajo necesario. Para configuraciones externas y registros del paso 4, guardar desde ahora en una carpeta privada de custodia separada una exportación saneada con valores sensibles omitidos y versión de partida de cada entrada. Revisar accesos heredados con el método del paso 4.

~~~powershell
$reposByPath = [ordered]@{}
$reposByPath[$gitDir] = $true
foreach ($key in $roots.Keys) {
    $source = $roots[$key]
    foreach ($dir in (Get-ChildItem -LiteralPath "$source\.runtime" -Directory -Force -Recurse)) {
        if (($dir.Name -eq '.git' -or $dir.Name.EndsWith('.git')) -and
            (Test-Path -LiteralPath (Join-Path $dir.FullName 'HEAD') -PathType Leaf)) {
            $reposByPath[$dir.FullName] = $true
        }
    }
}
if ($reposByPath.Count -lt 24) { throw 'Faltan repositorios del inventario' }

$bundleMap = @()
foreach ($sourceGit in $reposByPath.Keys) {
    $name = 'repo-{0:d2}' -f ($bundleMap.Count + 1)
    $mirror = Join-Path $stage "$name.git"
    $bundle = Join-Path $packet "$name.bundle"
    $objects = @(Invoke-Checked { git --git-dir=$sourceGit rev-parse --path-format=absolute --git-path objects })
    if ($objects.Count -ne 1 -or !(Test-Path -LiteralPath $objects[0] -PathType Container)) {
        throw "Objetos no localizados para $sourceGit"
    }
    $format = Invoke-Checked { git --git-dir=$sourceGit rev-parse --show-object-format }
    Invoke-Checked { git init --bare --object-format=$format $mirror }
    $utf8 = [Text.UTF8Encoding]::new($false)
    [IO.File]::WriteAllText("$mirror\objects\info\alternates", ($objects[0].Replace('\','/') + [char]10), $utf8)
    $refs = @(Invoke-Checked { git --git-dir=$sourceGit for-each-ref '--format=%(objectname) %(refname)' })
    $symbolic = @(Invoke-Checked { git --git-dir=$sourceGit for-each-ref '--format=%(refname) %(symref)' } |
        Where-Object { $_ -match '^refs/\S+ refs/\S+$' })
    $trees = @(Invoke-Checked { git --git-dir=$sourceGit worktree list --porcelain })
    $heads = @($trees | Where-Object { $_ -match '^HEAD [0-9a-f]{40,64}$' } |
        ForEach-Object { $_.Substring(5) } | Sort-Object -Unique)
    $expectedRefs = @($refs)
    foreach ($sha in $heads) {
        $ref = "refs/heads/c2-rescate/$sha"
        if ($refs -match " $([regex]::Escape($ref))$") { throw "Colisión de ref $ref" }
        $expectedRefs += "$sha $ref"
    }
    if (!$expectedRefs) { throw "Repositorio sin historial referenciado $sourceGit" }
    $expectedRefs | ForEach-Object { "create $($_.Split(' ')[1]) $($_.Split(' ')[0])" } |
        git --git-dir=$mirror update-ref --stdin
    if ($LASTEXITCODE -ne 0) { throw "No se copiaron las refs de $sourceGit" }
    Invoke-Checked { git --git-dir=$mirror bundle create $bundle --all }
    [IO.File]::WriteAllLines("$packet\$name.refs.txt", [string[]]$expectedRefs, $utf8)
    [IO.File]::WriteAllLines("$packet\$name.symrefs.txt", [string[]]$symbolic, $utf8)
    [IO.File]::WriteAllLines("$packet\$name.worktrees.txt", [string[]]$trees, $utf8)
    $bundleMap += [pscustomobject]@{ Repo = $sourceGit; Bundle = "$name.bundle"; Formato = $format }
}
$bundleMap | Export-Csv -LiteralPath "$packet\repositorios.csv" -NoTypeInformation -Encoding UTF8
~~~

[INFERENCIA] Los bundles de ambos repositorios privados de task-toolkit se identifican en repositorios.csv por sus rutas y los dos HEAD de la tabla Git. Las refs de rescate existen en los mirrors temporales y conservan HEAD separados aunque falten ramas. Revisar las rutas descubiertas, refs y worktrees de los repositorios anidados. Si aparecen dependencias fuera del conjunto registrado, incorporarlas al respaldo y a la lista de retirada antes de continuar.

~~~powershell
$treesRoot = Join-Path $stage 'arboles'
$null = New-Item -ItemType Directory -Path $treesRoot
$excludeFiles = @('.env','.env.*','.git-credentials','.netrc','_netrc','.npmrc','.pypirc',
                  'auth.json','credentials*','*token*.json','*.pem','*.pfx','*.key',
                  'config','config.worktree')
$excludeDirs = @('node_modules','__pycache__','.venv')
foreach ($key in $roots.Keys) {
    $snap = Join-Path $treesRoot $key
    robocopy.exe $roots[$key] $snap /E /XJ /SL /R:0 /W:0 /NFL /NDL /NJH /NJS /NP /XF $excludeFiles /XD $excludeDirs
    if ($LASTEXITCODE -notin 0,1) { throw "Copia de árbol incompleta: $key ($LASTEXITCODE)" }
    $links = @(Get-ChildItem -LiteralPath $snap -Recurse -Force -Attributes ReparsePoint)
    if ($links.Count) { throw "Resolver enlaces de $key antes de archivar" }
    Invoke-Checked { tar.exe -czf "$packet\$key.arbol.tar.gz" -C $treesRoot $key }
}
~~~

[INFERENCIA] Completar las exclusiones tras revisar el contenido de riesgo de cada fuente, especialmente configuraciones embebidas en .runtime y evidencia de laboratorio. Registrar el motivo y el alcance de cada exclusión, y verificar que no afecta al historial requerido. La copia de árboles incluye .runtime, evidence, documentación, archivos locales y metadatos Git recuperables. No reutilizar punteros Git de esa imagen para operar.

[INFERENCIA] Desde la imagen congelada, usar la API SQLite para cada base visible. Aplicar el siguiente bloque en la misma sesión. Abre otra copia temporal junto a sus sidecars para que el acceso SQLite no toque DW Forge ni la imagen archivada.

~~~powershell
$sqlitePath = Join-Path $packet 'sqlite'
$scratch = Join-Path $stage 'replay-sqlite'
@'
import csv
import shutil
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

tree, scratch, output = map(Path, sys.argv[1:])
output.mkdir()
suffixes = {".sqlite", ".sqlite3", ".db"}
dbs = [p for p in tree.rglob("*") if p.is_file() and p.suffix.lower() in suffixes]
if len(dbs) < 69:
    raise SystemExit("Faltan bases del inventario")
with (output / "indice.csv").open("w", encoding="utf-8", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["Ruta", "Integridad"])
    for frozen in sorted(dbs):
        rel = frozen.relative_to(tree)
        source, target = scratch / rel, output / rel
        source.parent.mkdir(parents=True, exist_ok=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(frozen, source)
        for suffix in ("-wal", "-shm", "-journal"):
            sidecar = frozen.with_name(frozen.name + suffix)
            if sidecar.exists():
                shutil.copy2(sidecar, source.with_name(source.name + suffix))
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src:
            src.execute("PRAGMA query_only=ON")
            with closing(sqlite3.connect(target)) as dst:
                src.backup(dst)
                if dst.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                    raise SystemExit(f"Integridad fallida: {rel}")
        writer.writerow([rel.as_posix(), "ok"])
'@ | python -X utf8 -B - $treesRoot $scratch $sqlitePath
if ($LASTEXITCODE -ne 0) { throw 'Fallo en el respaldo SQLite' }
function Get-Hashes([string]$Root) {
    Get-ChildItem -LiteralPath $Root -File -Force -Recurse |
        Sort-Object FullName | ForEach-Object {
            [pscustomobject]@{
                Ruta = $_.FullName.Substring($Root.Length + 1).Replace('\','/')
                SHA256 = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
            }
        }
}
Get-Hashes $treesRoot | Export-Csv -LiteralPath "$packet\arboles.sha256.csv" -NoTypeInformation -Encoding UTF8
$manifest = Join-Path $backup 'SHA256.csv'
Get-Hashes $packet | Export-Csv -LiteralPath $manifest -NoTypeInformation -Encoding UTF8
Get-FileHash -LiteralPath $manifest -Algorithm SHA256
~~~

[INFERENCIA] **Resultado esperado.** Un bundle por repositorio (24 como mínimo con el corte C2), cuatro tar, un respaldo SQLite por archivo del inventario y manifiesto de paquetes. Guardar la huella del manifiesto por separado en el registro privado. Conservar con cada cola 13 su ruta original, ref, base, snapshots, recibos y verificadores. Para la delegación, conservar también su worktree, parche y comprobaciones. Verificar los dos pares y las copias Reparto con sus titulares.

[INFERENCIA] **Parada.** Cualquier inconsistencia, error de lectura o SQLite con WAL/journal que no se pueda copiar e integrar detiene el paso. Mantener el original y repetir el respaldo en una carpeta nueva tras resolver el problema.

## 2. Restaurar en temporal y verificar

~~~powershell
if (Compare-Object @(Import-Csv -LiteralPath $manifest) @(Get-Hashes $packet) -Property Ruta,SHA256) {
    throw 'Manifiesto SHA-256 distinto'
}
$restore = Join-Path $stage ('restauracion-' + [guid]::NewGuid().ToString('N'))
$restoredTrees = Join-Path $restore 'arboles'
$null = New-Item -ItemType Directory -Path $restoredTrees
foreach ($row in (Import-Csv -LiteralPath "$packet\repositorios.csv")) {
    $name = [IO.Path]::GetFileNameWithoutExtension($row.Bundle)
    $restoredGit = Join-Path $restore "$name.git"
    $bundle = Join-Path $packet $row.Bundle
    Invoke-Checked { git init --bare "--object-format=$($row.Formato)" $restoredGit }
    Invoke-Checked { git --git-dir=$restoredGit bundle verify $bundle }
    Invoke-Checked { git --git-dir=$restoredGit fetch --no-tags $bundle '+refs/*:refs/*' }
    foreach ($line in (Get-Content -LiteralPath "$packet\$name.symrefs.txt")) {
        $ref, $target = $line.Split(' ')
        Invoke-Checked { git --git-dir=$restoredGit symbolic-ref $ref $target }
    }
    $actual = @(Invoke-Checked { git --git-dir=$restoredGit for-each-ref '--format=%(objectname) %(refname)' })
    if (Compare-Object @(Get-Content -LiteralPath "$packet\$name.refs.txt") $actual) {
        throw "Refs distintas en $name"
    }
    Invoke-Checked { git --git-dir=$restoredGit fsck --full }
}
foreach ($key in $roots.Keys) {
    Invoke-Checked { tar.exe -xzf "$packet\$key.arbol.tar.gz" -C $restoredTrees }
}
if (Compare-Object @(Import-Csv -LiteralPath "$packet\arboles.sha256.csv") @(Get-Hashes $restoredTrees) -Property Ruta,SHA256) {
    throw 'El árbol restaurado difiere del archivado'
}
$restoredSqlite = Join-Path $restore 'sqlite'
Copy-Item -LiteralPath $sqlitePath -Destination $restoredSqlite -Recurse
@'
import csv
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

root = Path(sys.argv[1])
with (root / "indice.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
if not rows:
    raise SystemExit("Faltan bases en el índice")
for row in rows:
    path = root / row["Ruta"]
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise SystemExit(f"Restauración no íntegra: {row['Ruta']}")
print(f"Bases verificadas: {len(rows)}")
'@ | python -X utf8 -B - $restoredSqlite
if ($LASTEXITCODE -ne 0) { throw 'Restauración SQLite fallida' }
~~~

[INFERENCIA] **Resultado esperado.** Comparaciones sin diferencias, Git verificable con repositorios recién creados y todas las SQLite restauradas con ok. Cotejar también la huella del manifiesto con la registrada por separado, las tres refs de rescate y ambas refs forge-work con el inventario. Confirmar que los paquetes se recuperan desde el volumen de custodia y anotar hora y resultado.

[INFERENCIA] **Parada.** Ante diferencias de hashes, refs, archivos, permisos o integridad, rehacer el paquete afectado y repetir la restauración completa antes de desvincular. Retirar las copias temporales al cerrar la comprobación posterior, dentro de la ruta de custodia comprobada.

## 3. Fijar conservación

[INFERENCIA] Plazos propuestos desde la retirada, con Dirección como titular del expediente y un custodio designado por ella.

| Clase | Dónde | Plazo |
| --- | --- | --- |
| Historial de DW, copias Reparto contenidas, runtime y evidencia | Paquete cifrado privado. Mantener juntos repositorios, bases, documentación y expedientes pendientes. | 12 meses |
| Copias saneadas de configuración externa y exportaciones de disparadores | Carpeta privada de custodia separada del paquete de ejecución. | 90 días |
| Inventario, destinos, procedimiento y acta saneada | Documentación de FORJA para los entregables y registro privado de Dirección para el acta. | Permanente |

~~~powershell
$fechaRetirada = Get-Date
$fechaRetirada.AddMonths(12).ToString('yyyy-MM-dd')
$fechaRetirada.AddDays(90).ToString('yyyy-MM-dd')
Get-Item -LiteralPath $packet,$manifest | Select-Object Name,LastWriteTimeUtc
~~~

[INFERENCIA] **Resultado esperado.** El registro privado indica titular, custodio, ubicaciones exactas, plazos y huella SHA-256. Guardar las exportaciones saneadas del paso 1 en su clase de 90 días, con su propio manifiesto. **Parada.** Si la custodia, las exclusiones o la entrega a los titulares de expedientes quedan sin verificar, mantener los originales.

## 4. Desvincular entradas

[HECHO] La traza nativa de A1 registró que la aplicación **Claude Desktop** (WindowsApps) accede
a `D:\dev\central-agentes-lab` porque la tiene registrada como proyecto. Además existe el
historial de sesiones `%USERPROFILE%\.claude\projects\d--dev-central-agentes-lab`. Antes de
eliminar, incluir ese directorio en el respaldo del paso 1, retirar la carpeta de los proyectos
o recientes de Claude Desktop y, tras verificar la copia, borrar ese historial. Windows Search
también indexa la ruta: no requiere acción, porque deja de indexarla al desaparecer.

[INFERENCIA] Aplicar exclusivamente a candidatos atribuidos. Revisar el estado de cada archivo y su recuperación antes de editar. Para los dos clientes MCP, actuar sobre la configuración y el ámbito exactos. El inventario C2 muestra claves de proyecto históricas y ningún servidor Claude/Codex confirmado como legado. Quitar solo el registro de proyecto obsoleto que corresponda. Para perfiles OpenCode compartidos, retirar el bloque DW y conservar las otras entradas. Respaldar previamente las configuraciones globales conforme a AGENTS.md. Conservar una copia saneada y, si un secreto impide recuperar el resto de la configuración, resolverlo con su titular antes de editar.

~~~powershell
$desktop = [Environment]::GetFolderPath('DesktopDirectory')
$locations = @($desktop,"$env:PUBLIC\Desktop",
    "$env:APPDATA\Microsoft\Windows\Start Menu",
    "$env:ProgramData\Microsoft\Windows\Start Menu",
    "$env:APPDATA\Microsoft\Internet Explorer\Quick Launch")
$wsh = New-Object -ComObject WScript.Shell
foreach ($where in ($locations | Select-Object -Unique)) {
    if (!(Test-Path -LiteralPath $where -PathType Container)) { continue }
    foreach ($file in (Get-ChildItem -LiteralPath $where -Recurse -File -Force -Include '*.lnk','*.url')) {
        if ($file.Extension -eq '.lnk') {
            $link = $wsh.CreateShortcut($file.FullName)
            $target = $link.TargetPath + ' ' + $link.Arguments + ' ' + $link.WorkingDirectory
        } else {
            $target = Get-Content -LiteralPath $file.FullName -Raw
        }
        if (($file.Name + ' ' + $target) -match $expr) { $file.FullName }
    }
}
$projectRoots = @(Get-ChildItem -LiteralPath 'D:\dev' -Directory -Force |
    Where-Object Name -NotIn 'central-agentes-lab','.git','node_modules')
$searchArgs = @('-li','--hidden','--no-ignore','-g','!.git','-g','!node_modules',
    '-g','!**/.env*','-g','!**/.runtime/**','-g','!**/sessions/**',
    '-g','!**/logs/**','-g','!**/credentials*','-g','!**/auth.json','-g','!*.jsonl',
    '-g','!*.log','-g','!**/nacex-private/**','-e','central-agentes-lab|DW Forge','--') + $projectRoots.FullName
& rg @searchArgs
if ($LASTEXITCODE -gt 1) { throw 'Búsqueda de referencias incompleta' }
~~~

[INFERENCIA] Para cada entrada confirmada, usar el comando correspondiente y comprobar que el resto conserva su valor previo. Los nombres de variables son rutas e identificadores exactos obtenidos en la inspección y confirmados por su titular. Si la lista de una clase está vacía, registrar cero cambios.

| Entrada | Comando de Dirección |
| --- | --- |
| Lanzador externo, link o perfil exclusivo | Remove-Item -LiteralPath $entradaConfirmada -WhatIf, verificar el destino y repetir sin -WhatIf. Las copias dentro de los árboles DW se retiran junto con su árbol. |
| MCP de Claude/Codex o perfil OpenCode compartido | notepad.exe $configConfirmada para editar la clave exacta revisada. Validar sintaxis JSON/JSONC/TOML con el parser aplicable y reabrir el cliente. Comprobar nombres de servidores y destinos sin volcar parámetros privados. |
| Tarea programada exclusiva | Disable-ScheduledTask -TaskPath $taskPath -TaskName $taskName. Verificar Disabled. En el paso 5 ejecutar Unregister-ScheduledTask con esos mismos dos valores y confirmación de Dirección. |
| Servicio exclusivo | Set-Service -Name $serviceName -StartupType Disabled. Confirmar con Get-Service -Name $serviceName y Get-CimInstance Win32_Service. En el paso 5 usar sc.exe delete $serviceName y comprobar su código si el servicio es exclusivamente de DW. |
| PATH, Inicio o referencia activa en otro proyecto | Confirmar cada valor y actualizar solo esa entrada desde su propietario. PATH de usuario o máquina se actualiza con [Environment]::SetEnvironmentVariable('Path',$pathRevisado,$scopeConfirmado) tras resolver ámbito y preservar el valor original. Para código o configuración de otro proyecto, usar su editor y revisión de diff; validar el consumidor sobre FORJA. |

[INFERENCIA] Después de la verificación del paso 2, dar de baja los worktrees registrados desde fuera de ellos. El primer bloque aborta si Git exige forzar. Ante trabajo local, comparar con la restauración, registrar su preservación y usar git --git-dir=$gitDir worktree remove --force -- RUTA solo para una ruta registrada y comprobada de la lista, con decisión explícita de Dirección. Para worktrees de repositorios anidados descubiertos en el paso 1, usar su propio git dir y el mismo control, antes de remover su contenedor.

~~~powershell
Set-Location -LiteralPath $forja
foreach ($p in $removePaths) {
    if (!(Test-Path -LiteralPath $p)) { continue }
    if ((Resolve-Path -LiteralPath $p).ProviderPath -ne $p) { throw "Ruta distinta: $p" }
    Invoke-Checked { git --git-dir=$gitDir worktree remove -- $p }
}
Invoke-Checked { git --git-dir=$gitDir worktree list --porcelain }
~~~

[INFERENCIA] **Resultado esperado.** Ningún consumidor activo llama al legado, solo R queda en el registro principal y el backup permite recuperar cada entrada retirada. Conservar las menciones de procedencia en FORJA y la documentación histórica. **Parada.** Si un wrapper compartido, worktree u otra dependencia sigue sin atribuirse, mantener su recurso y suspender la eliminación.

## 5. Eliminar componentes de DW en orden inverso

En `retirada-dwforge`, Codex ejecuta este paso con [la comprobación de retirada](retirar_dwforge.ps1).
El script exige el cierre de la restauración en la cola y comprueba la huella, los consumidores, las
rutas, los worktrees y las rutas de archivos del inventario fuente antes de borrar. La
[desvinculación de los perfiles](desvincular_dwforge.py) conserva la copia recuperable de cada
archivo editado y comprueba que el resto de la configuración coincide.

[INFERENCIA] Dirección confirma el acta de A1, el respaldo y la restauración, repite el paso 0 para descartar reactivación y sigue este orden: disparadores exclusivos ya deshabilitados, copias externas confirmadas de sus entradas, worktrees registrados conforme a §4, runtime y evidencia de DW, y repositorio principal. No desinstalar Python, Git, Node, Ollama u OpenCode compartidos. Las cinco copias Reparto de R siguen el respaldo y la entrega a sus titulares del paso 2.

~~~powershell
$expectedRoot = 'D:\dev\central-agentes-lab'
if ((Resolve-Path -LiteralPath $expectedRoot).ProviderPath -ne $expectedRoot) { throw 'Ruta DW distinta' }
$left = @(Invoke-Checked { git --git-dir=$gitDir worktree list --porcelain } |
    Where-Object { $_ -like 'worktree *' })
if ($left.Count -ne 1 -or $left[0] -ne 'worktree D:/dev/central-agentes-lab') {
    throw 'Todavía quedan worktrees registrados'
}
foreach ($path in @("$expectedRoot\.runtime","$expectedRoot\evidence",$expectedRoot)) {
    if (!(Test-Path -LiteralPath $path)) { continue }
    $item = Get-Item -LiteralPath $path -Force
    if ($item.FullName -ne $path -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw "Ruta inesperada: $path"
    }
    if (Get-ChildItem -LiteralPath $path -Recurse -Force -Attributes ReparsePoint | Select-Object -First 1) {
        throw "Resolver enlaces bajo $path antes de borrar"
    }
    Remove-Item -LiteralPath $path -Recurse -Force -WhatIf
}
~~~

[INFERENCIA] **Resultado esperado.** WhatIf identifica solo los tres destinos exactos. Ejecutar el mismo bloque sin WhatIf tras revisar la salida y comprobar Test-Path de R y de los cuatro worktrees (False). Verificar ausencia de los disparadores exclusivos con sus cmdlets de consulta. **Parada.** Un error, ruta distinta o reparse point detiene el borrado. Registrar lo ya retirado y preservar el resto hasta resolver.

## 6. Comprobar FORJA después de la retirada

La [validación posterior](validacion_posterior.ps1) ejecuta una misión acotada sobre el estado real
del host. Shell acredita la ausencia de las raíces y Claude y Codex verifican la evidencia en
sus propios ámbitos. Quota Monitor, la suite y OpenSpec completan el resultado de la comprobación.

~~~powershell
Set-Location -LiteralPath $forja
Invoke-Checked { & "$forja\bin\forja.cmd" quota status }
Invoke-Checked { python -X utf8 -B -m unittest discover -s tests -t . }
$sample = Join-Path $restore ('forja-ejemplo-' + [guid]::NewGuid().ToString('N'))
$project = Join-Path $sample 'proyecto'
$null = New-Item -ItemType Directory -Path $project
$handoff = Join-Path $project 'MISION.md'
'# Misión activa de comprobación posterior' | Set-Content -LiteralPath $handoff -Encoding ASCII
Invoke-Checked { git -C $project init }
Invoke-Checked { git -C $project add -- MISION.md }
$tree = Invoke-Checked { git -C $project write-tree }
$sha = Invoke-Checked {
    git -C $project -c user.name='Prueba local' -c user.email='prueba@example.invalid' commit-tree $tree -m 'Base sintética'
}
Invoke-Checked { git -C $project update-ref HEAD $sha }
$python = Invoke-Checked { python -c "import sys; print(sys.executable)" }
$planPath = Join-Path $sample 'tareas.json'
$missionManifest = Join-Path $sample 'mision.json'
$db = Join-Path $sample 'mission.sqlite3'
$utf8 = [Text.UTF8Encoding]::new($false)
$plan = @(@{ id='T1'; block_id='PRUEBA'; base_sha=$sha; agent='shell'; executor='shell';
    config=@{ cwd=$project; write_root=$project; timeout=30; argv=@($python,'-c','print(1)') } })
[IO.File]::WriteAllText($planPath, (ConvertTo-Json -InputObject $plan -Depth 8), $utf8)
[IO.File]::WriteAllText($missionManifest, (@{ project_root=$project; scope_root=$project;
    handoff_path='MISION.md'; base_sha=$sha } | ConvertTo-Json), $utf8)
$cmd = "$forja\bin\forja.cmd"
Invoke-Checked { & $cmd mission --db $db init retirada-ejemplo --manifest $missionManifest }
Invoke-Checked { & $cmd mission --db $db add retirada-ejemplo --file $planPath }
Invoke-Checked { & $cmd mission --db $db run retirada-ejemplo }
$status = (Invoke-Checked { & $cmd mission --db $db status retirada-ejemplo --json }) | ConvertFrom-Json
if ($status.tasks.Count -ne 1 -or $status.tasks[0].state -ne 'completed') {
    throw 'El ejemplo no completó la tarea'
}
Invoke-Checked { & $cmd mission --db $db report retirada-ejemplo }
& rg @searchArgs
if ($LASTEXITCODE -gt 1) { throw 'Búsqueda residual incompleta' }
~~~

[INFERENCIA] **Resultado esperado.** Registrar SHA de FORJA, cuota según fuentes disponibles, suite verde en el host, ciclo shell con código 0, una tarea completed y evidencia en el informe. Repetir las consultas del host y cotejar las referencias residuales con los antecedentes del inventario. El ejemplo comprueba el motor local, y A1 aporta la evidencia de las superficies de agentes.

[INFERENCIA] **Parada.** Si una entrada sigue apuntando a DW, corregirla dentro de su ámbito y repetir las comprobaciones. Si FORJA falla, mantener el respaldo, registrar el fallo y usar §7 para recuperar la información necesaria de forma aislada.

## 7. Recuperar información histórica

~~~powershell
if (Compare-Object @(Import-Csv -LiteralPath $manifest) @(Get-Hashes $packet) -Property Ruta,SHA256) {
    throw 'Manifiesto SHA-256 distinto'
}
Import-Csv -LiteralPath "$packet\repositorios.csv" |
    Where-Object Repo -Like '*task-toolkit*' | Select-Object Repo,Bundle,Formato
Import-Csv -LiteralPath "$packet\sqlite\indice.csv" |
    Where-Object Ruta -Match 'worker13-real|integration13\.TEST|calls\.sqlite3'
~~~

[INFERENCIA] **Resultado esperado.** Identificar el paquete por ruta original y corte, repetir la restauración de §2 en una carpeta temporal privada nueva y consultar el SHA o la SQLite restaurada. Para inspección SQLite usar URI mode=ro y PRAGMA query_only=ON. Para recuperar código, partir de la ref de rescate o forge-work en un repositorio restaurado y cotejar la ref con su base, los recibos y la evidencia del mismo expediente. Entregar al titular autorizado únicamente el dato requerido. Mantener rutas, entradas de arranque y capacidad de ejecución de DW Forge fuera de servicio.

[INFERENCIA] **Parada.** Si faltan hashes, permisos, recibos o pareja de base y repositorio, registrar el dato como no recuperado. Conservar el paquete y consultar al custodio.
