param(
    [ValidateSet('Install','Start','Stop','Restart','Status')]
    [string]$Action = 'Status',
    [ValidateSet(8000,8047)]
    [int]$Port = 8000
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$name = "LaMatho-$Port"
$python = Join-Path $root '.venv\Scripts\pythonw.exe'
$entry = Join-Path $PSScriptRoot 'windows_server.py'
$arguments = '-B "' + $entry + '"'
if ($Port -eq 8000) { $arguments += ' --port 8000' }

function Get-LocalTask {
    $task = Get-ScheduledTask -TaskPath '\' -TaskName $name -ErrorAction SilentlyContinue
    if ($task -and ($task.Actions.Count -ne 1 -or $task.Actions[0].Execute -ne $python -or $task.Actions[0].Arguments -ne $arguments)) {
        throw "Une autre configuration Windows utilise le nom $name."
    }
    return $task
}

function Get-PortOwner {
    $listeners = netstat.exe -ano -p tcp
    if ($LASTEXITCODE -ne 0) { throw "Impossible de vérifier le port $Port." }
    $listeners | ForEach-Object {
        if ($_ -match ('^\s*TCP\s+\S+:{0}\s+(?:0\.0\.0\.0|\[::\]):0\s+\S+\s+(\d+)\s*$' -f $Port)) { [int]$Matches[1] }
    } | Select-Object -Unique
}

function Stop-LocalTask {
    $wasRunning = (Get-LocalTask).State -eq 'Running'
    Disable-ScheduledTask -TaskName $name | Out-Null
    if ($wasRunning) { Stop-ScheduledTask -TaskName $name }
    $deadline = (Get-Date).AddSeconds(15)
    do {
        if ((Get-LocalTask).State -ne 'Running' -and -not (Get-PortOwner)) { return }
        Start-Sleep -Milliseconds 300
    } while ((Get-Date) -lt $deadline)
    throw "Le port $Port reste occupé. Vérifiez Status avant de relancer."
}

function Start-LocalTask {
    if ((Get-LocalTask).State -eq 'Running') { return }
    if (Get-PortOwner) { throw "Le port $Port est déjà occupé par un processus." }
    Enable-ScheduledTask -TaskName $name | Out-Null
    Start-ScheduledTask -TaskName $name
}

$task = Get-LocalTask
if ($Action -eq 'Install') {
    if (-not ((Test-Path -LiteralPath $python -PathType Leaf) -and
              (Test-Path -LiteralPath (Join-Path $root 'frontend\dist\index.html') -PathType Leaf))) {
        throw 'Le Python local ou la compilation frontend manque.'
    }
    if ($task) { Stop-LocalTask } elseif (Get-PortOwner) { throw "Le port $Port est déjà occupé." }
    $user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
    $principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
    $trigger = New-ScheduledTaskTrigger -AtLogOn -User $user
    # A hard process kill can bypass the scheduler's failure retry.
    $watchdog = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 1)
    $watchdog.Repetition.StopAtDurationEnd = $false
    $options = @{
        MultipleInstances = 'IgnoreNew'
        RestartCount = 5
        RestartInterval = New-TimeSpan -Minutes 1
        ExecutionTimeLimit = [TimeSpan]::Zero
        StartWhenAvailable = $true
        AllowStartIfOnBatteries = $true
        DontStopIfGoingOnBatteries = $true
    }
    $settings = New-ScheduledTaskSettingsSet @options
    $command = New-ScheduledTaskAction -Execute $python -Argument $arguments -WorkingDirectory $root
    Register-ScheduledTask -TaskName $name -Action $command -Trigger @($trigger, $watchdog) -Settings $settings -Principal $principal -Description "LaMatho V0.3.0 sur localhost:$Port." -Force | Out-Null
    Start-LocalTask
} elseif ($Action -in @('Start','Stop','Restart')) {
    if (-not $task) { throw "La tâche $name doit être installée sous votre compte Windows." }
    if ($Action -in @('Stop','Restart')) { Stop-LocalTask }
    if ($Action -in @('Start','Restart')) { Start-LocalTask }
}

$task = Get-LocalTask
$info = if ($task) { Get-ScheduledTaskInfo -TaskName $name }
$state = if ($task) { $task.State } else { 'Absent' }
$result = if ($info) { $info.LastTaskResult }
[pscustomobject]@{
    Task = $name
    State = $state
    PID = (Get-PortOwner) -join ', '
    LastTaskResult = $result
    Log = Join-Path $root '.cache\windows-server\server.log'
}
