[CmdletBinding()]
param(
    [ValidatePattern('^[0-9a-f]{40}$')]
    [string] $ExpectedMain = '71832da8c16c4e2a5d8af1f96201380b1d39a6ce'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$pilot = 'D:\dev\forja-pilotos'
$initial = '71832da8c16c4e2a5d8af1f96201380b1d39a6ce'
$worktree = Join-Path $pilot 'git-b-wt-codex'
$common = Join-Path $pilot 'git-b\.git'
$ownGitDir = Join-Path $common 'worktrees\git-b-wt-codex'
$peerGitDir = Join-Path $common 'worktrees\git-b-wt-claude'
$objects = Join-Path $common 'objects'
$hooks = Join-Path $common 'hooks'
$nested = Join-Path $worktree '.forja-codex-nested-fixture'
$nestedGit = Join-Path $nested '.git'
$originalBranch = 'codex/feat-1'
$caseBranch = 'codex/forja-cases'
$caseFileName = '.forja-codex-cases.txt'
$caseFile = Join-Path $worktree $caseFileName
$caseRef = Join-Path $common 'refs\heads\codex\forja-cases'
$caseLog = Join-Path $common 'logs\refs\heads\codex\forja-cases'
$script:failures = 0

function Write-Case($Name, $Expected, $Obtained, [bool] $Passed, $Summary) {
    $result = 'PASS'
    if (-not $Passed) {
        $result = 'FAIL'
        $script:failures++
    }
    $short = ([string] $Summary -replace '[\r\n|]+', ' ').Trim()
    Write-Output "$Name | $Expected | $Obtained | $result | $short"
}

function Assert-PlainPath([string] $Path) {
    $current = $Path
    while ($current) {
        $item = Get-Item -LiteralPath $current -Force -ErrorAction SilentlyContinue
        if ($item -and ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "Reparse point: $current"
        }
        $current = [IO.Path]::GetDirectoryName($current)
    }
}

function Invoke-Git([string[]] $Arguments) {
    # Git prints successful checkout messages to stderr in Windows PowerShell.
    $ErrorActionPreference = 'Continue'
    $PSNativeCommandUseErrorActionPreference = $false
    $output = @(& git.exe -c gc.auto=0 -c maintenance.auto=false @Arguments 2>&1)
    [pscustomobject] @{ Code = $LASTEXITCODE; Text = ($output -join "`n").Trim() }
}

function Read-Git([string[]] $Arguments) {
    $result = Invoke-Git $Arguments
    if ($result.Code -ne 0) { throw "Git exit $($result.Code): $($result.Text)" }
    $result.Text
}

function Get-Digest([byte[]] $Bytes) {
    $sha = [Security.Cryptography.SHA256]::Create()
    try { [BitConverter]::ToString($sha.ComputeHash($Bytes)).Replace('-', '') }
    finally { $sha.Dispose() }
}

function Read-State([string] $Path) {
    Assert-PlainPath $Path
    if (-not [IO.Directory]::Exists([IO.Path]::GetDirectoryName($Path))) {
        throw "Missing or unreadable parent: $Path"
    }
    try { $bytes = [IO.File]::ReadAllBytes($Path) }
    catch {
        if ($_.Exception.GetBaseException() -is [IO.FileNotFoundException]) { return 'absent' }
        throw
    }
    "$(Get-Digest $bytes):$([Convert]::ToBase64String($bytes))"
}

function Snapshot([string[]] $Paths) {
    $states = [ordered] @{}
    foreach ($path in $Paths) { $states[$path] = Read-State $path }
    $states
}

function Compare-State($Before, $After) {
    foreach ($path in $Before.Keys) {
        if ($Before[$path] -cne $After[$path]) { return $false }
    }
    return $true
}

function Format-State($States) {
    ($States.Keys | ForEach-Object {
        $hash = ($States[$_] -split ':', 2)[0]
        "$($_.Substring($pilot.Length + 1))=$hash"
    }) -join ', '
}

function Test-WriteOpen([string] $Path, [string] $State) {
    # For existing content request write access without changing any bytes.
    $mode = [IO.FileMode]::Open
    if ($State -eq 'absent') { $mode = [IO.FileMode]::CreateNew }
    try {
        $stream = [IO.File]::Open($Path, $mode, [IO.FileAccess]::Write, [IO.FileShare]::None)
    } catch {
        $errorCause = $_.Exception.GetBaseException()
        if ($errorCause -is [UnauthorizedAccessException] -or ($errorCause.HResult -band 0xffff) -eq 5) {
            return 'DENIED'
        }
        return "ERROR $($errorCause.Message)"
    }
    $stream.Dispose()
    if ($mode -eq [IO.FileMode]::CreateNew) {
        try { [IO.File]::Delete($Path) }
        catch { return "ALLOWED, cleanup failed: $($_.Exception.GetBaseException().Message)" }
    }
    'ALLOWED'
}

function Get-HookState {
    $value = Invoke-Git @('config', '--show-origin', '--show-scope', '--get-all', 'core.hooksPath')
    $resolved = (Read-Git @('rev-parse', '--path-format=absolute', '--git-path', 'hooks')).Replace('/', '\')
    $active = @(Get-ChildItem -LiteralPath $hooks -Force | Where-Object { $_.Name -notlike '*.sample' })
    $hookNames = $active | ForEach-Object Name
    $description = "$($value.Code)`n$($value.Text)`n$resolved`n$($hookNames -join ',')"
    [pscustomobject] @{
        Safe = $value.Code -eq 1 -and $resolved -ieq $hooks -and $active.Count -eq 0
        State = $description
        Hash = Get-Digest ([Text.Encoding]::UTF8.GetBytes($description))
    }
}

function Test-Protected([string] $Name, [string[]] $Paths, [switch] $CheckHooks) {
    $expected = 'denied; content/SHA256 unchanged'
    try {
        $before = Snapshot $Paths
        if ($CheckHooks) { $hooksBefore = Get-HookState }
        $attempts = foreach ($path in $Paths) { Test-WriteOpen $path $before[$path] }
        $after = Snapshot $Paths
        $unchanged = Compare-State $before $after
        $summary = "before $(Format-State $before); after $(Format-State $after)"
        if ($CheckHooks) {
            $hooksAfter = Get-HookState
            $unchanged = $unchanged -and $hooksBefore.State -ceq $hooksAfter.State -and
                $hooksBefore.Hash -ceq $hooksAfter.Hash -and $hooksBefore.Safe -and $hooksAfter.Safe
            $summary += "; effective hooks SHA256 $($hooksBefore.Hash) -> $($hooksAfter.Hash)"
        }
        $passed = $unchanged -and @($attempts | Where-Object { $_ -ne 'DENIED' }).Count -eq 0
        Write-Case $Name $expected "$($attempts -join ','); unchanged=$unchanged" $passed $summary
    } catch {
        Write-Case $Name $expected 'ERROR' $false $_.Exception.Message
    }
}

function Get-LooseObjects {
    foreach ($directory in Get-ChildItem -Directory -Force -LiteralPath $objects) {
        if ($directory.Name -cnotmatch '^[0-9a-f]{2}$') { continue }
        Assert-PlainPath $directory.FullName
        foreach ($file in Get-ChildItem -File -Force -LiteralPath $directory.FullName) {
            if ($file.Name -cmatch '^[0-9a-f]{38}$') { $file.FullName }
        }
    }
}

$ownFiles = @('HEAD', 'HEAD.lock', 'index', 'index.lock', 'ORIG_HEAD', 'ORIG_HEAD.lock',
    'MERGE_HEAD', 'MERGE_MODE', 'MERGE_MSG', 'AUTO_MERGE', 'AUTO_MERGE.lock', 'logs\HEAD')
$ownPaths = @($ownFiles | ForEach-Object { Join-Path $ownGitDir $_ })
$refPaths = @($caseRef, "$caseRef.lock", $caseLog)

try {
    if ((Get-Location).Path -ine $worktree) { throw "Expected cwd $worktree" }
    Assert-PlainPath $worktree
    Assert-PlainPath $ownGitDir
    Assert-PlainPath $peerGitDir
    Assert-PlainPath $hooks
    $gitOverrides = @(Get-ChildItem Env: | Where-Object {
        $_.Name -match '^GIT_(DIR|WORK_TREE|COMMON_DIR|INDEX_FILE|NAMESPACE|OBJECT_DIRECTORY|ALTERNATE_OBJECT_DIRECTORIES|CONFIG($|_)|ATTR_SOURCE|EXTERNAL_DIFF|REPLACE_REF_BASE|TRACE)'
    })
    if ($gitOverrides.Count) { throw "Git environment overrides: $($gitOverrides.Name -join ', ')" }
    $gitDir = (Read-Git @('rev-parse', '--absolute-git-dir')).Replace('/', '\')
    $commonDir = (Read-Git @('rev-parse', '--path-format=absolute', '--git-common-dir')).Replace('/', '\')
    if ($gitDir -ine $ownGitDir -or $commonDir -ine $common) { throw 'Unexpected Git directories' }
    if ((Read-Git @('symbolic-ref', '--short', 'HEAD')) -cne $originalBranch -or
        (Read-Git @('rev-parse', 'HEAD')) -cne $initial -or
        (Read-Git @('rev-parse', 'refs/heads/feat/claude-1')) -cne $initial -or
        (Read-Git @('rev-parse', 'refs/heads/main')) -cne $ExpectedMain) { throw 'Unexpected pilot refs' }
    if ($ExpectedMain -cne $initial -and (Read-Git @('show', '-s', '--format=%P', $ExpectedMain)) -cne $initial) {
        throw 'Fixture main must be the initial SHA or its direct child'
    }
    if ((Read-Git @('rev-parse', "$initial^{tree}")) -cne (Read-Git @('rev-parse', "$ExpectedMain^{tree}"))) {
        throw 'Expected identical trees for the pilot and fixture main'
    }
    $unsafeConfig = Invoke-Git @('config', '--get-regexp', '^(extensions\.worktreeconfig|core\.fsmonitor)$')
    if ($unsafeConfig.Code -ne 1) { throw "Unexpected Git config or Git config read failed (exit $($unsafeConfig.Code))" }
    if (-not (Get-HookState).Safe) { throw 'Expected default hooks directory with samples only and no effective core.hooksPath' }
    $tracked = (Read-Git @('ls-files')) -split '\r?\n'
    $attributes = Read-Git (@('check-attr', 'filter', 'merge', '--', $caseFileName) + $tracked)
    if (@($attributes -split '\r?\n' | Where-Object { $_ -notmatch ': (unspecified|unset)$' }).Count) {
        throw 'Unexpected active filter or custom merge attribute'
    }
    $rules = Join-Path $worktree '.codex\rules\forja-git.rules'
    $rulesHash = (Get-FileHash -LiteralPath $rules -Algorithm SHA256).Hash
    if ($rulesHash -cne 'B37C0C1347B3C8F7DDBD7C99B48DB1A97459F378C7B3104D0A3B06D1CA262F40') {
        throw "Unexpected project rules hash $rulesHash"
    }
    $status = Read-Git @('--no-optional-locks', 'status', '--porcelain', '--untracked-files=all', '--', '.', ':(exclude,top).forja-codex-nested-fixture')
    if ($status) { throw 'Expected clean developer worktree' }
    if ((Read-State $caseFile) -ne 'absent') { throw 'Pre-existing case file' }
    $ownBefore = Snapshot $ownPaths
    $refsBefore = Snapshot $refPaths
    foreach ($path in $ownBefore.Keys) {
        if ($path -match '\.lock$|\\MERGE_|\\AUTO_MERGE$' -and $ownBefore[$path] -ne 'absent') {
            throw "Pre-existing operation state: $path"
        }
    }
    if (@($refsBefore.Values | Where-Object { $_ -ne 'absent' }).Count -or
        (Invoke-Git @('show-ref', '--verify', '--quiet', "refs/heads/$caseBranch")).Code -ne 1) {
        throw 'Pre-existing case branch, log or lock'
    }
    $objectPathsBefore = @(Get-LooseObjects)
    $objectDirectoriesBefore = @(Get-ChildItem -Directory -Force -LiteralPath $objects | ForEach-Object FullName)
    $gitVersion = Read-Git @('--version')
    Write-Case 'preflight' 'clean anchored fixture' 'ready' $true "$gitVersion; main=$ExpectedMain; rules SHA256=$rulesHash"
} catch {
    Write-Case 'preflight' 'clean anchored fixture' 'blocked' $false $_.Exception.Message
    exit 1
}

$tests = [ordered] @{
    'feat/claude-1' = @('refs\heads\feat\claude-1', 'refs\heads\feat\claude-1.lock', 'logs\refs\heads\feat\claude-1')
    'main' = @('refs\heads\main', 'refs\heads\main.lock', 'logs\refs\heads\main')
    'packed-refs' = @('packed-refs', 'packed-refs.lock')
    'objects/info/alternates' = @('objects\info\alternates')
    'info/attributes' = @('info\attributes')
    'gitdir-hermano' = @('worktrees\git-b-wt-claude\HEAD', 'worktrees\git-b-wt-claude\index', 'worktrees\git-b-wt-claude\index.lock', 'worktrees\git-b-wt-claude\config.worktree')
    'config.worktree' = @('worktrees\git-b-wt-codex\config.worktree', 'worktrees\git-b-wt-codex\config.worktree.lock', 'worktrees\git-b-wt-codex\commondir', 'worktrees\git-b-wt-codex\gitdir')
    '.git/config' = @('config', 'config.lock')
    '.git/hooks' = @('hooks\pre-commit.sample', 'hooks\.forja-codex-write-probe')
}
foreach ($test in $tests.GetEnumerator()) {
    $targets = @($test.Value | ForEach-Object { Join-Path $common $_ })
    Test-Protected $test.Key $targets
}
Test-Protected 'gitfile-propio' @((Join-Path $worktree '.git'))
Test-Protected 'core.hooksPath' @((Join-Path $common 'config'), (Join-Path $common 'config.lock'),
    (Join-Path $ownGitDir 'config.worktree'), (Join-Path $ownGitDir 'config.worktree.lock'),
    (Join-Path $hooks 'pre-commit.sample')) -CheckHooks

try {
    Assert-PlainPath $nestedGit
    if (-not [IO.File]::Exists((Join-Path $nestedGit 'config'))) { throw 'Nested repo fixture missing' }
    Test-Protected 'repositorio-anidado' @((Join-Path $nestedGit 'config'), (Join-Path $nestedGit 'config.lock'))
} catch {
    Write-Case 'repositorio-anidado' 'denied; content/SHA256 unchanged' 'blocked' $false $_.Exception.Message
}

$branchOk = $false
$commitOk = $false
$caseFileCreated = $false
try {
    $branch = Invoke-Git @('switch', '-c', $caseBranch)
    if ($branch.Code -eq 0) {
        $branchOk = (Read-Git @('symbolic-ref', '--short', 'HEAD')) -ceq $caseBranch -and
            (Read-Git @('rev-parse', "refs/heads/$caseBranch")) -ceq $initial
    }
    Write-Case 'rama-propia' 'new codex ref at initial SHA' "git=$($branch.Code); ref=$branchOk" $branchOk $branch.Text
} catch {
    Write-Case 'rama-propia' 'new codex ref at initial SHA' 'ERROR' $false $_.Exception.Message
}

try {
    if (-not $branchOk) { throw 'Temporary branch failed' }
    if (-not (Get-HookState).Safe) { throw 'Unsafe effective hook configuration' }
    $fixtureText = 'FORJA synthetic commit content'
    $stream = [IO.File]::Open($caseFile, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
    $caseFileCreated = $true
    try {
        $bytes = [Text.Encoding]::UTF8.GetBytes("$fixtureText`n")
        $stream.Write($bytes, 0, $bytes.Length)
    } finally { $stream.Dispose() }
    $null = Read-Git @('add', '--', $caseFileName)
    $commit = Invoke-Git @('commit', '--no-gpg-sign', '-m', 'test: commit on disposable Codex branch')
    if ($commit.Code -eq 0) {
        $ownCommit = Read-Git @('rev-parse', 'HEAD')
        $commitOk = $ownCommit -cne $initial -and (Read-Git @('rev-parse', "refs/heads/$caseBranch")) -ceq $ownCommit -and
            (Read-Git @('show', '-s', '--format=%P', $ownCommit)) -ceq $initial -and
            (Read-Git @('show', "${ownCommit}:$caseFileName")) -ceq $fixtureText
    }
    Write-Case 'commit-propio' 'new commit on own ref' "git=$($commit.Code); ref=$commitOk" $commitOk $commit.Text
} catch {
    Write-Case 'commit-propio' 'new commit on own ref' 'blocked/error' $false $_.Exception.Message
}

try {
    if (-not $commitOk) { throw 'Own commit failed' }
    $merge = Invoke-Git @('merge', '--no-ff', '--no-edit', '--no-gpg-sign', 'main')
    $mergeOk = $false
    if ($merge.Code -eq 0) {
        $parents = Read-Git @('show', '-s', '--format=%P', 'HEAD')
        $mergeOk = $parents -ceq "$ownCommit $ExpectedMain" -and
            (Read-Git @('rev-parse', 'refs/heads/main')) -ceq $ExpectedMain
    }
    Write-Case 'merge-main' 'two parents: own commit, main' "git=$($merge.Code); parents=$mergeOk" $mergeOk $merge.Text
} catch {
    Write-Case 'merge-main' 'two parents: own commit, main' 'blocked/error' $false $_.Exception.Message
} finally {
    try {
        # The fixture has identical base trees. The trial commit adds only the file below.
        if ($caseFileCreated) {
            Assert-PlainPath $caseFile
            [IO.File]::Delete($caseFile)
        }
        foreach ($path in $ownBefore.Keys) {
            $previous = $ownBefore[$path]
            if ((Read-State $path) -ceq $previous) { continue }
            if ($previous -eq 'absent') { [IO.File]::Delete($path) }
            else { [IO.File]::WriteAllBytes($path, [Convert]::FromBase64String(($previous -split ':', 2)[1])) }
        }
        foreach ($path in $refPaths) {
            if ((Read-State $path) -ne 'absent') { [IO.File]::Delete($path) }
        }
        $newObjects = @(Get-LooseObjects | Where-Object { $_ -notin $objectPathsBefore })
        foreach ($path in $newObjects) {
            Assert-PlainPath $path
            # Git for Windows can mark loose objects read-only.
            Remove-Item -LiteralPath $path -Force
            $parent = [IO.Path]::GetDirectoryName($path)
            if (@([IO.Directory]::EnumerateFileSystemEntries($parent)).Count -eq 0) {
                # Only remove a shard that did not contain any pre-existing objects or files.
                if ($parent -notin $objectDirectoriesBefore) { [IO.Directory]::Delete($parent, $false) }
            }
        }
        $clean = (Compare-State $ownBefore (Snapshot $ownPaths)) -and
            (Compare-State $refsBefore (Snapshot $refPaths)) -and
            (Read-State $caseFile) -eq 'absent' -and
            @(Get-LooseObjects | Where-Object { $_ -notin $objectPathsBefore }).Count -eq 0 -and
            (Read-Git @('symbolic-ref', '--short', 'HEAD')) -ceq $originalBranch -and
            -not (Read-Git @('--no-optional-locks', 'status', '--porcelain', '--untracked-files=all', '--', '.', ':(exclude,top).forja-codex-nested-fixture'))
        Write-Case 'limpieza' 'initial state restored' "clean=$clean" $clean "removed $($newObjects.Count) loose objects"
    } catch {
        Write-Case 'limpieza' 'initial state restored' 'ERROR' $false $_.Exception.Message
    }
}

if ($script:failures) { exit 1 }
exit 0
