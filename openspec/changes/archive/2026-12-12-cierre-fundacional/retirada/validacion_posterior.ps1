$ErrorActionPreference = 'Stop'
$forja = 'D:\dev\forja'
$private = 'D:\dev\forja-misiones\cierre-fundacional\retirada-dwforge'
$python = 'C:\Python314\python.exe'
$codex = Join-Path $env:APPDATA 'npm\node_modules\@openai\codex\node_modules\@openai\codex-win32-x64\vendor\x86_64-pc-windows-msvc\bin\codex.exe'
$env:FORJA_HOME = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'forja'
$run = Join-Path $private ('post-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
$repo = Join-Path $run 'repo'
$null = New-Item -ItemType Directory -Path $repo
$utf8 = [Text.UTF8Encoding]::new($false)
foreach ($directory in 's','c','x') {
    $null = New-Item -ItemType Directory -Path (Join-Path $repo $directory)
}

$roots = @('D:\dev\central-agentes-lab','D:\dev\worktrees\dw-forge-integration-13',
           'D:\dev\worktrees\dw-forge-local-worker-11','D:\dev\worktrees\dw-forge-local-worker-12')
$missing = @'
import json, os, sys
absent = []
for directory in sys.argv[1:]:
    try:
        os.lstat(directory)
    except FileNotFoundError:
        absent.append(directory)
    else:
        raise SystemExit("Resource still present: " + directory)
with open("ausencia.json", "x", encoding="utf-8") as evidence:
    json.dump({"absent": absent}, evidence)
'@
[IO.File]::WriteAllText((Join-Path $repo 's\comprobar.py'), $missing, $utf8)
[IO.File]::WriteAllText((Join-Path $repo 'activa.md'),
    ("# Validacion de la retirada de DW Forge" + [Environment]::NewLine +
     "Comprobar la ausencia de las raices retiradas y validar las evidencias del ejecutor shell."), $utf8)
$review = 'Audita el resultado de AUSENCIA. Shell ya comprobo el estado del host. Tu criterio es que el array absent del JSON contenga exactamente central-agentes-lab, dw-forge-integration-13, dw-forge-local-worker-11 y dw-forge-local-worker-12 como nombres finales de las cuatro rutas.'
$output = ' Si el contenido del JSON satisface ese criterio, escribe exactamente EVIDENCIA-SHELL-VALIDADA en resultado.txt de tu directorio de trabajo.'
[IO.File]::WriteAllText((Join-Path $repo 'brief-claude.md'), ('Lee ausencia.json dentro de tu directorio. ' + $review + $output), $utf8)
[IO.File]::WriteAllText((Join-Path $repo 'brief-codex.md'), ('Lee ../s/ausencia.json desde tu directorio. ' + $review + $output), $utf8)

function Invoke-Checked([scriptblock]$Command) {
    & $Command
    if ($LASTEXITCODE) { throw "Código de salida $LASTEXITCODE" }
}
Set-Location -LiteralPath $forja
Invoke-Checked { & "$forja\bin\forja.cmd" quota status | Tee-Object -FilePath (Join-Path $run 'quota.txt') }
Invoke-Checked { git -C $repo init -q }
Invoke-Checked { git -C $repo add -- activa.md s/comprobar.py brief-claude.md brief-codex.md }
Invoke-Checked { git -C $repo -c user.name='dibrandon' -c user.email='diazbrandonalejandro@gmail.com' commit -qm 'Validate DW Forge retirement' }
$sha = Invoke-Checked { git -C $repo rev-parse HEAD }
$manifest = Join-Path $run 'manifest.json'
$tasks = Join-Path $run 'tasks.json'
$db = Join-Path $run 'mission.sqlite3'
[IO.File]::WriteAllText($manifest, (ConvertTo-Json @{
    project_root=$repo; scope_root='.'; handoff_path='activa.md'; base_sha=$sha; max_parallel=2
}), $utf8)
$plan = @(
    @{id='AUSENCIA'; block_id='RETIRADA'; base_sha=$sha; agent='shell'; executor='shell';
        config=@{cwd='s'; write_root='s'; timeout=60; argv=@($python,'-X','utf8','-B','comprobar.py')+$roots;
            outputs=@(@{path='s/ausencia.json'; kind='resultado'})}},
    @{id='CLAUDE-ENTRADA'; block_id='RETIRADA'; base_sha=$sha; agent='shell'; executor='shell'; depends_on=@('AUSENCIA');
        config=@{cwd='c'; write_root='c'; timeout=60; argv=@($python,'-c','from pathlib import Path; Path("ausencia.json").write_bytes(Path("../s/ausencia.json").read_bytes())');
            outputs=@(@{path='c/ausencia.json'; kind='resultado'})}},
    @{id='CLAUDE'; block_id='RETIRADA'; base_sha=$sha; agent='claude'; executor='claude'; depends_on=@('CLAUDE-ENTRADA');
        config=@{cwd='c'; write_root='c'; executable='auto'; model='haiku'; tools=@('Read','Write');
            brief='brief-claude.md'; timeout=180; outputs=@(@{path='c/resultado.txt'; kind='resultado'})}},
    @{id='CODEX'; block_id='RETIRADA'; base_sha=$sha; agent='codex'; executor='codex'; depends_on=@('AUSENCIA');
        config=@{cwd='x'; write_root='x'; executable=$codex; model='gpt-6.2-sol'; effort='low';
            brief='brief-codex.md'; timeout=240; outputs=@(@{path='x/resultado.txt'; kind='resultado'})}}
)
[IO.File]::WriteAllText($tasks, (ConvertTo-Json -InputObject $plan -Depth 10), $utf8)
$launcher = "$forja\bin\forja.cmd"
$id = 'comprobacion-retirada-dwforge'
Invoke-Checked { & $launcher mission --db $db init $id --manifest $manifest }
Invoke-Checked { & $launcher mission --db $db coordinator $id --set codex --from none --revision 0 --reason 'Validacion posterior autorizada' }
Invoke-Checked { & $launcher mission --db $db add $id --file $tasks }
& $launcher mission --db $db run $id --allow-claude CLAUDE --allow-codex CODEX |
    Tee-Object -FilePath (Join-Path $run 'run.txt')
$cycle = $LASTEXITCODE
Invoke-Checked { & $launcher mission --db $db status $id --json | Tee-Object -FilePath (Join-Path $run 'status.json') }
Invoke-Checked { & $launcher mission --db $db report $id --output resultado.md }
if ($cycle) { exit $cycle }
foreach ($dir in 'c','x') {
    if ((Get-Content -Raw -LiteralPath (Join-Path $repo "$dir\resultado.txt")).Trim() -ne 'EVIDENCIA-SHELL-VALIDADA') {
        throw "Evidencia inválida de $dir"
    }
}
