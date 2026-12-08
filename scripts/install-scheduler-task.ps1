$ErrorActionPreference = 'Stop'

$taskName = 'WVSU MIS Laravel Scheduler'
$projectPath = Split-Path -Parent $PSScriptRoot
$runnerPath = Join-Path $PSScriptRoot 'run-scheduler.ps1'
$resultPath = Join-Path $projectPath 'storage\logs\scheduler-install.log'

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principalCheck = [Security.Principal.WindowsPrincipal]::new($identity)
if (-not $principalCheck.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Run this script from an elevated PowerShell session.'
}

$action = New-ScheduledTaskAction `
    -Execute 'powershell.exe' `
    -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$runnerPath`""
$trigger = New-ScheduledTaskTrigger `
    -Once `
    -At (Get-Date).AddMinutes(1) `
    -RepetitionInterval (New-TimeSpan -Minutes 1) `
    -RepetitionDuration (New-TimeSpan -Days 3650)
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew
$taskPrincipal = New-ScheduledTaskPrincipal `
    -UserId 'SYSTEM' `
    -LogonType ServiceAccount `
    -RunLevel Highest

Register-ScheduledTask `
    -TaskName $taskName `
    -Action $action `
    -Trigger $trigger `
    -Principal $taskPrincipal `
    -Settings $settings `
    -Force | Out-Null

$task = Get-ScheduledTask -TaskName $taskName
$info = $task | Get-ScheduledTaskInfo
@(
    "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] installed=$taskName"
    "state=$($task.State)"
    "start_when_available=$($task.Settings.StartWhenAvailable)"
    "allow_battery=$(-not $task.Settings.DisallowStartIfOnBatteries)"
    "stop_on_battery=$($task.Settings.StopIfGoingOnBatteries)"
    "next_run=$($info.NextRunTime.ToString('yyyy-MM-dd HH:mm:ss'))"
    "action=$($task.Actions.Execute) $($task.Actions.Arguments)"
) | Set-Content -LiteralPath $resultPath

Start-ScheduledTask -TaskName $taskName
