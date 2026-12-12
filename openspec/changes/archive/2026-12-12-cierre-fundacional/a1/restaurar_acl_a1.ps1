$ErrorActionPreference = 'Stop'
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
$sid = 'S-1-5-21-2463993066-486505690-2528437458-1001'
if ($identity.User.Value -ne $sid -or
    !$principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'La reparación requiere elevar la cuenta que aplicó las ACE de A1.'
}

$evidence = 'D:\dev\forja-misiones\cierre-fundacional\a1'
$private = 'D:\dev\forja-misiones\cierre-fundacional\retirada-dwforge'
foreach ($directory in @('D:\dev', 'D:\dev\forja-misiones',
                        'D:\dev\forja-misiones\cierre-fundacional', $private, $evidence,
                        'D:\dev\worktrees')) {
    $item = Get-Item -LiteralPath $directory -Force
    if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw "Directorio inesperado: $directory"
    }
}
$run = Join-Path $private ('acl-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$null = New-Item -ItemType Directory -Path $run
& "$env:SystemRoot\System32\manage-bde.exe" -status |
    Out-File -LiteralPath (Join-Path $run 'volumenes.txt') -Encoding UTF8
$probe = Join-Path $run 'ensayo'
$probeOutput = Join-Path $run 'verificacion-ensayo'
$nested = Join-Path $probe 'subcarpeta'
$null = New-Item -ItemType Directory -Path $nested, $probeOutput
$file = Join-Path $nested 'otro propietario.txt'
Set-Content -LiteralPath $file -Value 'Prueba de restauracion A1' -Encoding Ascii

$python = 'C:\Python314\python.exe'
$repair = Join-Path $PSScriptRoot 'restaurar_acl_a1.py'
try {
    & icacls.exe $nested /inheritance:e
    if ($LASTEXITCODE) { throw 'No se pudo habilitar la herencia en el directorio de prueba.' }
    & icacls.exe $file /inheritance:e
    if ($LASTEXITCODE) { throw 'No se pudo habilitar la herencia en el archivo de prueba.' }
    & icacls.exe $file /setowner '*S-1-5-32-544'
    if ($LASTEXITCODE) { throw 'No se pudo asignar un propietario distinto a la prueba.' }
    $owner = (Get-Acl -LiteralPath $file).Owner
    $ownerSid = [Security.Principal.NTAccount]::new($owner).Translate([Security.Principal.SecurityIdentifier]).Value
    if ($ownerSid -ne 'S-1-5-32-544') { throw 'El propietario de la prueba no coincide.' }
    & icacls.exe $probe /deny ('*' + $sid + ':(OI)(IO)(F)')
    if ($LASTEXITCODE) { throw 'No se pudo reproducir la ACE heredada.' }
    try {
        $null = Get-Content -LiteralPath $file -Raw
        $blocked = $false
    } catch [UnauthorizedAccessException] {
        $blocked = $true
    }
    if (!$blocked) { throw 'El ensayo requiere que la ACE bloquee la lectura antes de reparar.' }
    & $python -X utf8 -B $repair $probeOutput $evidence $sid 'probe-elevated' $probe |
        Tee-Object -FilePath (Join-Path $run 'ensayo.txt')
    if ($LASTEXITCODE) { throw 'Falló el ensayo elevado. DW Forge aún no se ha modificado.' }
    if ((Get-Content -LiteralPath $file -Raw).Trim() -ne 'Prueba de restauracion A1') {
        throw 'El archivo reparado del ensayo debe ser legible.'
    }
    & $python -X utf8 -B $repair $run $evidence $sid 'repair' |
        Tee-Object -FilePath (Join-Path $run 'resultado.txt')
    if ($LASTEXITCODE) { throw 'Fallo en recuperación. Conservar instantáneas y revisar el registro.' }
    $hashes = Get-FileHash -LiteralPath (Join-Path $run 'acl-antes.jsonl'),
        (Join-Path $run 'acl-despues.jsonl'), (Join-Path $run 'acl-reparacion.jsonl')
    $hashes | Export-Csv -Encoding UTF8 -LiteralPath (Join-Path $run 'sha256.csv') -NoTypeInformation
    Set-Content -LiteralPath (Join-Path $run 'verificado.txt') -Value (Get-Date -Format o) -Encoding Ascii
} catch {
    $_ | Out-String | Add-Content -LiteralPath (Join-Path $run 'error.txt') -Encoding UTF8
    throw
}
