$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)

function Find-Markers($Fields) {
    $rules = [ordered]@{
        'central-agentes-lab' = '(?<![\w-])central[-_]agentes[-_]lab(?![\w-])'
        'DW Forge' = '(?<![\w-])dw[-_ ]?forge(?!\w)'
        'forge' = '(?<![A-Za-z0-9])forge(?![A-Za-z0-9])'
        '.runtime' = '(?<![\w.])\.runtime(?![\w-])'
    }
    foreach ($field in $Fields.Keys) {
        foreach ($label in $rules.Keys) {
            if ([string]$Fields[$field] -match $rules[$label]) {
                [ordered]@{ field = $field; marker = $label }
            }
        }
    }
}

$result = [ordered]@{}
try {
    $items = @(Get-ScheduledTask -ErrorAction Stop)
    if ($items.Count -eq 0) { throw 'Inventario de tareas vacío' }
    $matches = @(foreach ($task in $items) {
        $fields = @{
            Name = $task.TaskName
            Path = $task.TaskPath
            Execute = $task.Actions.Execute -join ' '
            Arguments = $task.Actions.Arguments -join ' '
            WorkingDirectory = $task.Actions.WorkingDirectory -join ' '
        }
        $hits = @(Find-Markers $fields)
        if ($hits.Count) {
            [ordered]@{ name = $task.TaskPath + $task.TaskName; state = [string]$task.State; hits = $hits }
        }
    })
    $result.tasks = [ordered]@{ ok = $true; inspected = $items.Count; matches = $matches }
} catch {
    $result.tasks = [ordered]@{ ok = $false; error = $_.Exception.GetType().Name }
}
try {
    $items = @(Get-CimInstance -ClassName Win32_Service -Property Name,DisplayName,PathName,State,StartMode)
    if ($items.Count -eq 0) { throw 'Inventario de servicios vacío' }
    $matches = @(foreach ($service in $items) {
        $hits = @(Find-Markers @{
            Name = $service.Name
            DisplayName = $service.DisplayName
            PathName = $service.PathName
        })
        if ($hits.Count) {
            [ordered]@{
                name = $service.Name; state = $service.State; start_mode = $service.StartMode; hits = $hits
            }
        }
    })
    $result.services = [ordered]@{ ok = $true; inspected = $items.Count; matches = $matches }
} catch {
    $result.services = [ordered]@{ ok = $false; error = $_.Exception.GetType().Name }
}
$result | ConvertTo-Json -Depth 8 -Compress
