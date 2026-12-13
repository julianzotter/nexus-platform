[CmdletBinding()]
param([ValidateSet('Plan','Install','Status','Pause','Resume')][string]$Mode = 'Plan')
$ErrorActionPreference = 'Stop'
$name = 'NEXUS-Registry-Drive-15m'
$python = (Get-Command python.exe -CommandType Application | Select-Object -First 1).Source
$arguments = '-B -E -s -m nexus_source.maintenance private/sync.json'
if ($Mode -eq 'Plan') {
  [pscustomobject]@{Name=$name; Program=$python; Arguments=$arguments; Directory=$PSScriptRoot; IntervalMinutes=15}
  return
}
$existing = Get-ScheduledTask -TaskName $name -TaskPath '\' -ErrorAction SilentlyContinue
if ($Mode -eq 'Install') {
  if ($existing) { throw 'Task exists. Refusing replacement.' }
  if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'private/sync.json'))) { throw 'Missing configuration' }
  Push-Location $PSScriptRoot
  try {
    & $python -B -E -s -m unittest discover -s tests
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
    & $python -B -E -s -m nexus_source.maintenance private/sync.json
    if ($LASTEXITCODE -ne 0) { throw 'Foreground sync failed' }
  } finally { Pop-Location }
  $action = New-ScheduledTaskAction -Execute $python -Argument $arguments -WorkingDirectory $PSScriptRoot
  $trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 15)
  $principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
  $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
  Register-ScheduledTask -TaskName $name -TaskPath '\' -Action $action -Trigger $trigger -Settings $settings -Principal $principal | Select-Object TaskName,State
  return
}
if (-not $existing) { throw 'Task absent' }
if ($existing.Actions.WorkingDirectory -ne $PSScriptRoot -or $existing.Actions.Arguments -ne $arguments) { throw 'Task belongs to another installation' }
if ($Mode -eq 'Pause') { Disable-ScheduledTask -InputObject $existing | Out-Null }
if ($Mode -eq 'Resume') { Enable-ScheduledTask -InputObject $existing | Out-Null }
Get-ScheduledTaskInfo -TaskName $name -TaskPath '\' | Select-Object LastRunTime,LastTaskResult,NextRunTime
