<#
A1 · DW Forge inaccesible a nivel de SO, SIN elevación (orden §5, mecanismo reversible y aislado).

El usuario es propietario de las carpetas de DW Forge y puede añadir y retirar una ACE Deny
heredable para su propio SID. Mientras está activa, se ejecuta la carga completa de FORJA
(a1_workload.sh: suite, Quota Monitor con Claude y Codex y una misión real con shell, claude y
codex). La denegación se retira siempre en `finally` y se comprueba que no quedan ACE Deny.
La traza ETW nativa y las pruebas de enlaces simbólicos siguen requiriendo a1_admin.ps1.
#>
param(
    [string]$Evidence = 'D:\dev\forja-misiones\cierre-fundacional\a1',
    [string]$Bash = 'C:\Program Files\Git\bin\bash.exe'
)
$ErrorActionPreference = 'Stop'
$sid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$targets = @('D:\dev\central-agentes-lab') + @(Get-ChildItem 'D:\dev\worktrees' -Directory -Filter 'dw-forge-*' | ForEach-Object FullName)
New-Item -ItemType Directory -Force -Path $Evidence | Out-Null
$log = Join-Path $Evidence 'deny-user.log'
function Write-Step([string]$message) { "$(Get-Date -Format 'yyyy-MM-ddTHH:mm:ss.fffzzz') $message" | Tee-Object -FilePath $log -Append }

Write-Step "inicio · SID $sid · objetivos $($targets.Count)"
# Muestra aleatoria de archivos profundos, tomada antes de denegar, para el control posterior.
$sample = foreach ($target in $targets) { Get-ChildItem -LiteralPath $target -Recurse -File -Force -ErrorAction SilentlyContinue | Get-Random -Count 75 | ForEach-Object FullName }
$sample | Set-Content -Encoding utf8 (Join-Path $Evidence 'muestra-dw.txt')
Write-Step "muestra · $(@($sample).Count) archivos"
$denied = @()
try {
    foreach ($target in $targets) {
        $name = ($target -replace '[:\\]', '_')
        & icacls.exe $target /save (Join-Path $Evidence "acl-$name.txt") /c /q | Out-Null
        $denied += $target  # se registra antes para que finally lo restaure aunque falle a medias
        # 1) Deny heredable solo para archivos: los directorios siguen listables y la herencia
        #    se propaga por todo el árbol. 2) Deny no heredable sobre la raíz. Denegar primero la
        #    raíz con (OI)(CI) corta la propagación (sin permiso de listar los subdirectorios).
        $out = & icacls.exe $target /deny "*${sid}:(OI)(IO)(F)" 2>&1
        if ($LASTEXITCODE -ne 0) { throw "icacls /deny (archivos) falló en $target ($LASTEXITCODE): $($out | Select-Object -Last 2)" }
        Write-Step "propagación · $target · $($out | Select-Object -Last 1)"
        & icacls.exe $target /deny "*${sid}:(F)" | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "icacls /deny (raíz) falló en $target ($LASTEXITCODE)" }
        Write-Step "denegado · $target"
    }
    Set-Content -Encoding ascii (Join-Path $Evidence 'admin.ready') (Get-Date -Format o)
    $env:A1_MODE = 'user'
    & $Bash 'D:/dev/forja/openspec/changes/cierre-fundacional/a1/a1_workload.sh'
    Write-Step "carga · código $LASTEXITCODE"
}
catch { Write-Step "ERROR: $($_.Exception.Message)" }
finally {
    foreach ($target in $denied) {
        & icacls.exe $target /remove:d "*$sid" /c /q | Out-Null
        Write-Step "denegación retirada · $target · código $LASTEXITCODE"
    }
    foreach ($target in $denied) {
        $deny = @((Get-Acl -LiteralPath $target).Access | Where-Object { $_.AccessControlType -eq 'Deny' }).Count
        $readable = Test-Path -LiteralPath (Join-Path $target '.git')
        Write-Step "verificación · $target · ACE Deny $deny · accesible $readable"
    }
    Remove-Item -LiteralPath (Join-Path $Evidence 'admin.ready') -ErrorAction SilentlyContinue
}
