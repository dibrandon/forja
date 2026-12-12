param([Parameter(Mandatory=$true)][string]$Backup)

$ErrorActionPreference = 'Stop'
$custody = 'D:\DW-Forge-Custodia'
$backupEntry = Get-Item -LiteralPath $Backup -Force
if (!$backupEntry.PSIsContainer -or $backupEntry.Parent.FullName -ne $custody -or
    !$backupEntry.Name.StartsWith('dw-retirada-') -or
    ($backupEntry.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
    !($backupEntry.Attributes -band [IO.FileAttributes]::Encrypted)) {
    throw 'La ruta no es una custodia EFS de la retirada.'
}
$receipt = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $Backup 'verificado.json') | ConvertFrom-Json
$manifest = Join-Path $Backup 'SHA256.csv'
if ($receipt.repositories -lt 24 -or $receipt.sqlite -lt 69 -or
    (Get-FileHash -LiteralPath $manifest).Hash -ne $receipt.manifest_sha256) {
    throw 'El respaldo verificado no coincide con su huella.'
}
$state = 'D:\dev\forja-misiones\cierre-fundacional\retirada-dwforge\mission.sqlite3'
$queue = & 'D:\dev\forja\bin\forja.cmd' mission --db $state status retirada-dwforge --json |
    ConvertFrom-Json
if ($LASTEXITCODE -or @($queue.tasks | Where-Object {
    $_.id -eq 'VERIFICAR-RESPALDO' -and $_.state -eq 'completed'
}).Count -ne 1) {
    throw 'La cola de FORJA aún no habilita la retirada.'
}

$pattern = 'central-agentes-lab|dw-forge-(integration-13|local-worker-1[12])|central_mcp\.py|launch_local_worker\.py|mobile_panel\.py|worker13-real\.sqlite3'
$consumers = @(Get-CimInstance Win32_Process | Where-Object {
    $_.ProcessId -ne $PID -and ($_.ExecutablePath -match $pattern -or $_.CommandLine -match $pattern)
})
$listeners = @(Get-NetTCPConnection -State Listen | Where-Object { $_.LocalPort -in 8794,8796 })
$services = @(Get-CimInstance Win32_Service | Where-Object {
    ($_.Name + $_.DisplayName + $_.PathName) -match ($pattern + '|DW Forge')
})
$tasks = @(Get-ScheduledTask | Where-Object {
    $_.TaskName -match ($pattern + '|DW Forge') -or @($_.Actions | Where-Object {
        ($_.Execute + ' ' + $_.Arguments + ' ' + $_.WorkingDirectory) -match $pattern
    }).Count -gt 0
})
if ($consumers -or $listeners -or $services -or $tasks) {
    $consumers | Select-Object ProcessId,ParentProcessId,Name
    $listeners | Select-Object LocalPort,OwningProcess
    $services | Select-Object Name,State
    $tasks | Select-Object TaskName,TaskPath,State
    throw 'Resolver los consumidores y disparadores encontrados antes de eliminar.'
}

$main = 'D:\dev\central-agentes-lab'
$gitDir = Join-Path $main '.git'
$worktrees = @(
    'D:\dev\central-agentes-lab\.runtime\delegations\5b2a007f-2795-4318-a10c-429a809d3c1f\worktree',
    'D:\dev\worktrees\dw-forge-integration-13',
    'D:\dev\worktrees\dw-forge-local-worker-12',
    'D:\dev\worktrees\dw-forge-local-worker-11'
)
$expected = @($main) + $worktrees
foreach ($directory in $expected) {
    $entry = Get-Item -LiteralPath $directory -Force
    if (!$entry.PSIsContainer -or (Resolve-Path -LiteralPath $directory).ProviderPath -ne $directory -or
        ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw "Raíz inesperada: $directory"
    }
}
$lines = @(git "--git-dir=$gitDir" worktree list --porcelain)
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$actual = @($lines | Where-Object { $_ -like 'worktree *' } |
    ForEach-Object { $_.Substring(9).Replace('/','\') })
if (Compare-Object $expected $actual) { throw 'El registro de worktrees difiere del respaldado.' }

$sourceCheck = @'
from datetime import datetime
import json
import runpy
from pathlib import Path
import stat
import sys
m = runpy.run_path(sys.argv[1])
backup = Path(sys.argv[2])
cut = datetime.strptime(backup.name.removeprefix("dw-retirada-"), "%Y%m%d-%H%M%S").astimezone().timestamp()
for key, root in m["ROOTS"].items():
    frozen = set(json.loads((backup/"paquete"/f"{key}.sha256.json").read_text(encoding="utf-8")))
    live = set()
    for path, info in m["tree"](root):
        if stat.S_ISREG(info.st_mode):
            live.add(path.relative_to(root).as_posix())
            if info.st_mtime > cut:
                raise SystemExit(f"File changed since the backup began: {path}")
    if live != frozen:
        raise SystemExit(f"The source file set changed: {root}")
print("Cuatro arboles: mismas rutas que el respaldo, sin escrituras desde el comienzo de la copia.")
'@
$sourceCheck | & 'C:\Python314\python.exe' -X utf8 -B - (Join-Path $PSScriptRoot 'respaldo_dwforge.py') $Backup
if ($LASTEXITCODE) { exit $LASTEXITCODE }
Set-Location -LiteralPath 'D:\dev\forja'
foreach ($directory in $worktrees) {
    git -c core.longpaths=true "--git-dir=$gitDir" worktree remove --force -- $directory
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
    if (Test-Path -LiteralPath $directory) { throw "Worktree aún presente: $directory" }
    "Retirado: $directory"
}
$left = @(git "--git-dir=$gitDir" worktree list --porcelain | Where-Object { $_ -like 'worktree *' })
if ($LASTEXITCODE -or $left.Count -ne 1 -or $left[0] -ne 'worktree D:/dev/central-agentes-lab') {
    throw 'Quedan worktrees registrados.'
}
Remove-Item -LiteralPath $main -Recurse -Force
if (Test-Path -LiteralPath $main) { throw 'La raíz de DW Forge sigue presente.' }
"Retirado: $main"
