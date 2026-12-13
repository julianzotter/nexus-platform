<#
.SYNOPSIS
    Registriert, prueft oder entfernt den Windows Scheduled Task fuer den 15-Minuten-Wartungslauf auf JUL.
.DESCRIPTION
    Erstellt den Task 'NEXUS-AI-OS-Maintenance-15m' im Windows Task Scheduler:
    - Intervall: alle 15 Minuten (unbegrenzte Wiederholung)
    - Ausfuehrung: PowerShell (non-interactive, Hidden, ExecutionPolicy Bypass)
    - Sicherheit: AllowStartIfOnBatteries, DontStopIfGoingOnBatteries, MultipleInstances = IgnoreNew
    - DryRun-Modus (-WhatIf / -DryRun) zeigt Konfiguration ohne Systemaenderung an.
#>
param(
    [ValidateSet("Install", "Status", "RunNow", "Uninstall")]
    [string]$Action = "Install",
    [string]$TaskName = "NEXUS-AI-OS-Maintenance-15m",
    [string]$TaskPath = "\NEXUS\",
    [string]$NexusRoot = "C:\NEXUS\nexus-ssot",
    [string]$PythonExe = "python",
    [string]$CloudDeltaJson = "C:\\NEXUS\\nexus-ssot\\outputs\\cloud_delta_report.json",
    [int]$IntervalMinutes = 15,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$runnerScript = Join-Path $NexusRoot "scripts\run_nexus_maintenance_15m.ps1"

if ($Action -eq "Status") {
    $task = Get-ScheduledTask -TaskName $TaskName -TaskPath $TaskPath -ErrorAction SilentlyContinue
    if (-not $task) {
        Write-Output "STATUS: NOT_INSTALLED ($TaskPath$TaskName)"
        exit 0
    }
    $info = Get-ScheduledTaskInfo -TaskName $TaskName -TaskPath $TaskPath
    [PSCustomObject]@{
        TaskName       = $task.TaskName
        TaskPath       = $task.TaskPath
        State          = $task.State
        LastRunTime    = $info.LastRunTime
        LastTaskResult = $info.LastTaskResult
        NextRunTime    = $info.NextRunTime
    } | Format-List
    exit 0
}

if ($Action -eq "Uninstall") {
    if ($DryRun) {
        Write-Output "[DRY-RUN] Would unregister $TaskPath$TaskName"
        exit 0
    }
    Unregister-ScheduledTask -TaskName $TaskName -TaskPath $TaskPath -Confirm:$false -ErrorAction SilentlyContinue
    Write-Output "UNINSTALLED: $TaskPath$TaskName"
    exit 0
}

if ($Action -eq "RunNow") {
    if ($DryRun) {
        Write-Output "[DRY-RUN] Would synchronize runner action with CloudDeltaJson=$CloudDeltaJson and trigger $TaskPath$TaskName (NO_RELEASE_GO)"
        exit 0
    }
    if (-not (Test-Path $runnerScript)) { throw "Runner script not found: $runnerScript" }
    $runArgs = "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$runnerScript`" -NexusRoot `"$NexusRoot`" -PythonExe `"$PythonExe`" -CloudDeltaJson `"$CloudDeltaJson`""
    $runAction = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $runArgs -WorkingDirectory $NexusRoot
    Set-ScheduledTask -TaskName $TaskName -TaskPath $TaskPath -Action $runAction | Out-Null
    Start-ScheduledTask -TaskName $TaskName -TaskPath $TaskPath
    Write-Output "TRIGGERED: $TaskPath$TaskName (CloudDeltaJson=$CloudDeltaJson, NO_RELEASE_GO)"
    exit 0
}

# Action == Install
$psArgs = "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$runnerScript`" -NexusRoot `"$NexusRoot`" -PythonExe `"$PythonExe`" -CloudDeltaJson `"$CloudDeltaJson`""

if ($DryRun) {
    [PSCustomObject]@{
        Mode            = "DRY_RUN"
        TaskPath        = $TaskPath
        TaskName        = $TaskName
        IntervalMinutes = $IntervalMinutes
        Execute         = "powershell.exe"
        Arguments       = $psArgs
        MultiplePolicy  = "IgnoreNew"
        CloudDeltaJson  = $CloudDeltaJson
        ReleaseGate     = "NO_RELEASE_GO"
    } | Format-List
    exit 0
}

if (-not (Test-Path $runnerScript)) {
    throw "Runner script not found: $runnerScript"
}

$taskAction = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $psArgs -WorkingDirectory $NexusRoot
$startAt = (Get-Date).AddMinutes(1)
$taskTrigger = New-ScheduledTaskTrigger -Once -At $startAt `
    -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes) `
    -RepetitionDuration (New-TimeSpan -Days 3650)

$taskSettings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 10)

$currentUser = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$taskPrincipal = New-ScheduledTaskPrincipal -UserId $currentUser -LogonType S4U -RunLevel Limited

Register-ScheduledTask `
    -TaskName $TaskName `
    -TaskPath $TaskPath `
    -Action $taskAction `
    -Trigger $taskTrigger `
    -Settings $taskSettings `
    -Principal $taskPrincipal `
    -Force | Out-Null

Write-Output "INSTALLED: $TaskPath$TaskName (every $IntervalMinutes min, User=$currentUser, Runner=$runnerScript)"
