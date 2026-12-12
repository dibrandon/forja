<#
A1 · reparación elevada de las ACE Deny residuales del SID del usuario en DW Forge (y en las
carpetas de prueba de la reparación). Simula, aplica y registra. Solo retira ACE ACCESS_DENIED
del SID indicado; no cambia propietarios ni otras ACE (a1_acl_repair.py).
#>
param(
    [string]$Evidence = 'D:\dev\forja-misiones\cierre-fundacional\a1',
    [string]$Python = 'C:\Python314\python.exe',
    [string]$UserSid = 'S-1-5-21-2463993066-486505690-2528437458-1001'
)
$ErrorActionPreference = 'Continue'
$repair = 'D:\dev\forja\openspec\changes\cierre-fundacional\a1\a1_acl_repair.py'
$log = Join-Path $Evidence 'acl-repair.log'
$roots = @('D:\dev\central-agentes-lab') + @(Get-ChildItem 'D:\dev\worktrees' -Directory -Filter 'dw-forge-*' | ForEach-Object FullName) +
         @(Get-ChildItem $env:TEMP -Directory -Filter 'forja-repair-probe*' | ForEach-Object FullName)
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
if (-not (New-Object Security.Principal.WindowsPrincipal($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) -or $identity.User.Value -ne $UserSid) {
    "ERROR: requiere elevación del usuario autorizado" | Out-File -Append -Encoding utf8 $log; exit 3
}
Remove-Item (Join-Path $Evidence 'acl-repair.done') -ErrorAction SilentlyContinue
& cmd.exe /c "`"$Python`" -X utf8 `"$repair`" $UserSid `"$log`" $($roots -join ' ') --dry-run > `"$Evidence\acl-repair-sim.txt`" 2>&1"
& cmd.exe /c "`"$Python`" -X utf8 `"$repair`" $UserSid `"$log`" $($roots -join ' ') > `"$Evidence\acl-repair-real.txt`" 2>&1"
& cmd.exe /c "`"$Python`" -X utf8 `"$repair`" $UserSid `"$log`" $($roots -join ' ') --dry-run > `"$Evidence\acl-repair-verify.txt`" 2>&1"
Set-Content -Encoding ascii (Join-Path $Evidence 'acl-repair.done') (Get-Date -Format o)
