# NEXUS independent read-only agent. No task installation or service mutation.
param([switch]$Once, [int]$IntervalSeconds = 900, [string]$ConfigPath = '')
$ErrorActionPreference = 'Stop'
$script = Join-Path $PSScriptRoot 'read_only_refresh.py'
# Host-specific config (not tracked) wins over the example; explicit -ConfigPath wins over both.
if ($ConfigPath) { $config = $ConfigPath }
elseif (Test-Path (Join-Path $PSScriptRoot 'refresh.local.json')) { $config = Join-Path $PSScriptRoot 'refresh.local.json' }
else { $config = Join-Path $PSScriptRoot 'refresh.example.json' }
if (-not (Test-Path $script)) { throw "Missing $script" }
if (-not (Test-Path $config)) { throw "Missing $config" }
$python = (Get-Command py -ErrorAction SilentlyContinue)
if ($python) { $cmd = 'py'; $prefix = @('-3') }
else {
  $python = (Get-Command python -ErrorAction Stop)
  $cmd = $python.Source; $prefix = @()
}
$argsList = @($prefix) + @($script, '--config', $config, '--interval', "$IntervalSeconds")
if ($Once) { $argsList += '--once' }
& $cmd @argsList
exit $LASTEXITCODE
