<#
A1 · intervención elevada única (orden de Dirección §5, privilegios limitados).

Solo hace lo que exige administrador y deshace todo al salir:
  1. Respaldo de ACL y denegación reversible (ACE Deny heredable para el SID del usuario) sobre
     la raíz de DW Forge y sus worktrees: DW Forge queda inaccesible a nivel de SO.
  2. Traza ETW nativa con WPR (perfiles FileIO y GeneralProfile: E/S de archivos, procesos,
     imágenes) mientras la carga de trabajo, lanzada SIN elevar por el coordinador, se ejecuta.
  3. Inventario completo de servicios, tareas programadas y claves Run en busca de DW Forge.
  4. Las tres pruebas de enlaces simbólicos, que requieren SeCreateSymbolicLinkPrivilege.
La carga de trabajo nunca se ejecuta elevada. El script espera la señal `workload.done` en el
directorio de evidencia, con un plazo máximo, y siempre detiene la traza y retira la denegación.
#>
param(
    [string]$Evidence = 'D:\dev\forja-misiones\cierre-fundacional\a1',
    [string]$Forja = 'D:\dev\forja',
    [string]$Python = 'C:\Python314\python.exe',
    [string]$UserSid = 'S-1-5-21-2463993066-486505690-2528437458-1001',
    [int]$MaxWaitMinutes = 45
)
# 'Continue': en PowerShell 5.1 el stderr de un ejecutable nativo con 'Stop' se convierte en
# excepción. Los fallos se detectan con $LASTEXITCODE y throw explícitos.
$ErrorActionPreference = 'Continue'
$targets = @('D:\dev\central-agentes-lab') + @(Get-ChildItem 'D:\dev\worktrees' -Directory -Filter 'dw-forge-*' | ForEach-Object FullName)
New-Item -ItemType Directory -Force -Path $Evidence | Out-Null
$log = Join-Path $Evidence 'admin.log'
function Write-Step([string]$message) { "$(Get-Date -Format 'yyyy-MM-ddTHH:mm:ss.fffzzz') $message" | Tee-Object -FilePath $log -Append }

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$elevated = (New-Object Security.Principal.WindowsPrincipal($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
Write-Step "inicio · usuario $($identity.Name) · SID $($identity.User.Value) · elevado $elevated"
if (-not $elevated) { Write-Step 'ERROR: requiere elevación'; exit 3 }
if ($identity.User.Value -ne $UserSid) { Write-Step 'ERROR: el SID no coincide con el usuario autorizado'; exit 3 }
Remove-Item -LiteralPath (Join-Path $Evidence 'workload.done'), (Join-Path $Evidence 'admin.ready'), (Join-Path $Evidence 'admin.finished') -ErrorAction SilentlyContinue

# Muestra aleatoria de archivos profundos, tomada antes de denegar, para el control posterior.
$sample = foreach ($target in $targets) { Get-ChildItem -LiteralPath $target -Recurse -File -Force -ErrorAction SilentlyContinue | Get-Random -Count 75 | ForEach-Object FullName }
$sample | Set-Content -Encoding utf8 (Join-Path $Evidence 'muestra-dw.txt')
Write-Step "muestra · $(@($sample).Count) archivos"
$denied = @()
$tracing = $false
try {
    # 1 · Respaldo de ACL y denegación reversible.
    foreach ($target in $targets) {
        $name = ($target -replace '[:\\]', '_')
        & icacls.exe $target /save (Join-Path $Evidence "acl-$name.txt") /c /q | Out-Null
        $denied += $target  # se registra antes para que finally lo restaure aunque falle a medias
        # 1) Deny heredable solo para archivos: los directorios siguen listables y la herencia
        #    se propaga por todo el árbol. 2) Deny no heredable sobre la raíz. Denegar primero la
        #    raíz con (OI)(CI) corta la propagación (sin permiso de listar los subdirectorios).
        $out = & icacls.exe $target /deny "*${UserSid}:(OI)(IO)(F)" 2>&1
        if ($LASTEXITCODE -ne 0) { throw "icacls /deny (archivos) falló en $target ($LASTEXITCODE): $($out | Select-Object -Last 2)" }
        Write-Step "propagación · $target · $($out | Select-Object -Last 1)"
        & icacls.exe $target /deny "*${UserSid}:(F)" | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "icacls /deny (raíz) falló en $target ($LASTEXITCODE)" }
        Write-Step "denegado · $target"
    }

    # 2 · Inventario elevado de servicios, tareas programadas y arranque automático.
    $pattern = 'central-agentes-lab|dw-forge|DW Forge|dwforge|8794'
    $services = Get-CimInstance Win32_Service | Select-Object Name, State, StartMode, PathName
    $tasks = Get-ScheduledTask | ForEach-Object {
        [pscustomobject]@{ Path = $_.TaskPath + $_.TaskName; State = "$($_.State)";
            Actions = ($_.Actions | ForEach-Object { "$($_.Execute) $($_.Arguments) $($_.WorkingDirectory)" }) -join ' | ' }
    }
    $run = foreach ($key in 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run', 'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run', "Registry::HKEY_USERS\$UserSid\Software\Microsoft\Windows\CurrentVersion\Run") {
        $item = Get-ItemProperty -Path $key -ErrorAction SilentlyContinue
        if ($item) { $item.PSObject.Properties | Where-Object Name -notlike 'PS*' | ForEach-Object { [pscustomobject]@{ Key = $key; Name = $_.Name; Value = "$($_.Value)" } } }
    }
    [pscustomobject]@{
        services_total = @($services).Count; services_matches = @($services | Where-Object { "$($_.Name) $($_.PathName)" -match $pattern })
        tasks_total = @($tasks).Count; tasks_matches = @($tasks | Where-Object { "$($_.Path) $($_.Actions)" -match $pattern })
        run_total = @($run).Count; run_matches = @($run | Where-Object { "$($_.Name) $($_.Value)" -match $pattern })
    } | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $Evidence 'inventario-elevado.json')
    Write-Step "inventario · servicios $(@($services).Count) · tareas $(@($tasks).Count) · Run $(@($run).Count)"

    # 3 · Pruebas de enlaces simbólicos (privilegio de administrador), con la denegación activa.
    Push-Location $Forja
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $symlog = Join-Path $Evidence 'symlink-tests.txt'
    & cmd.exe /c "`"$Python`" -B -X utf8 -m unittest -v tests.test_mission_db tests.test_mission_evidence > `"$symlog`" 2>&1"
    Write-Step "pruebas de enlaces · código $LASTEXITCODE"
    Pop-Location

    # 4 · Traza ETW nativa y espera de la carga sin elevar.
    & cmd.exe /c 'wpr.exe -cancel >nul 2>&1'
    & wpr.exe -start FileIO -start GeneralProfile -filemode
    if ($LASTEXITCODE -ne 0) { throw "wpr -start falló ($LASTEXITCODE)" }
    $tracing = $true
    Write-Step 'traza WPR iniciada · señal admin.ready'
    Set-Content -Encoding ascii (Join-Path $Evidence 'admin.ready') (Get-Date -Format o)
    $deadline = (Get-Date).AddMinutes($MaxWaitMinutes)
    while (-not (Test-Path (Join-Path $Evidence 'workload.done')) -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 5 }
    Write-Step ("fin de espera · señal recibida {0}" -f (Test-Path (Join-Path $Evidence 'workload.done')))
}
catch {
    Write-Step "ERROR: $($_.Exception.Message)"
}
finally {
    if ($tracing) {
        & wpr.exe -stop (Join-Path $Evidence 'a1-trace.etl') 'FORJA A1 cierre fundacional' | Out-Null
        Write-Step "traza detenida · código $LASTEXITCODE"
        & icacls.exe (Join-Path $Evidence 'a1-trace.etl') /grant "*${UserSid}:(R)" /q | Out-Null
    }
    foreach ($target in $denied) {
        & icacls.exe $target /remove:d "*$UserSid" /c /q | Out-Null
        Write-Step "denegación retirada · $target · código $LASTEXITCODE"
    }
    # icacls no puede reescribir los objetos de otro propietario: la ACE Deny también niega
    # WRITE_DAC al token elevado del mismo usuario. Se retiran objeto a objeto con privilegios.
    if ($denied) {
        & cmd.exe /c "`"$Python`" -X utf8 `"$PSScriptRoot\a1_acl_repair.py`" $UserSid `"$Evidence\acl-repair.log`" $($denied -join ' ') > `"$Evidence\acl-repair-real.txt`" 2>&1"
        Write-Step "reparación por objeto · código $LASTEXITCODE · $(Get-Content (Join-Path $Evidence 'acl-repair-real.txt') -Tail 1)"
    }
    # Comprobación de restauración: el usuario vuelve a poder listar cada raíz.
    foreach ($target in $denied) {
        $acl = (Get-Acl -LiteralPath $target).Access | Where-Object { $_.AccessControlType -eq 'Deny' }
        Write-Step "ACE Deny restantes en $target · $(@($acl).Count)"
    }
    Set-Content -Encoding ascii (Join-Path $Evidence 'admin.finished') (Get-Date -Format o)
}
