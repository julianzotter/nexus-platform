param([string]$Snapshot, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$runtime = Join-Path $env:LOCALAPPDATA 'NEXUS\local'
$config = Join-Path $runtime 'nexus-local.json'
if (-not $Snapshot) {
  if (-not (Test-Path -LiteralPath $config -PathType Leaf)) { throw 'Existing Local Stack config not found; pass -Snapshot with the approved panel_state.json path.' }
  $cfg = Get-Content -LiteralPath $config -Raw | ConvertFrom-Json
  if (-not $cfg.panel.export_dir) { throw 'Existing panel export_dir is missing.' }
  $Snapshot = Join-Path ([Environment]::ExpandEnvironmentVariables($cfg.panel.export_dir)) 'panel_state.json'
}
if (-not (Test-Path -LiteralPath $Snapshot -PathType Leaf)) { throw 'Panel export not found. Start the existing Local Stack or pass the approved snapshot.' }
$token = Join-Path $runtime 'token.txt'
if (-not (Test-Path -LiteralPath $token -PathType Leaf)) { throw 'Existing MCP token file unavailable. No token copied to Drive.' }
if (Get-NetTCPConnection -LocalPort 8784 -State Listen -ErrorAction SilentlyContinue) { throw '8784 occupied; review stopped. No process terminated.' }
$python = Get-Command python -ErrorAction Stop
$argsForPython = @((Join-Path $PSScriptRoot 'bridge.py'), '--snapshot', $Snapshot, '--mcp-token-file', $token)
if ($NoBrowser) { $argsForPython += '--no-browser' }
& $python.Source @argsForPython
exit $LASTEXITCODE
