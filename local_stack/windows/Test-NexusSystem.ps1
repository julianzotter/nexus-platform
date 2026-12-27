<#
.SYNOPSIS
  NEXUS Systemcheck (nur lesend): System, GPU, Ollama, AnythingLLM, MCP-Gateway, Control Tower,
  Drive G:/OneDrive/Runtime, Werkzeuge, Aufgabe NEXUS-LocalStack. Kern: nexus_syscheck.py (stdlib).
.PARAMETER Device       Geraete-ID fuer das Register (DEV-JUL, DEV-LEGION-LT). Default: aus Hostname.
.PARAMETER DriveRoot    Drive-for-desktop-Wurzel. Default: G:\Meine Ablage\_developement
.PARAMETER DeepLocal    Zusaetzlich Test-NexusLocal.ps1 -SkipLlm (MCP T5/T6, Auth, Origin).
.PARAMETER PublishToDrive  Report-Kopie nach USECASES\OLLAMA_AnythingLLM\syscheck\ (einziger Schreibschritt).
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\Test-NexusSystem.ps1 -Device DEV-LEGION-LT
#>
param([string]$Device = "", [string]$DriveRoot = "G:\Meine Ablage\_developement",
      [switch]$DeepLocal, [switch]$PublishToDrive)
$ErrorActionPreference = "Continue"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = $null
foreach ($c in @("py", "python", "python3")) { if (Get-Command $c -ErrorAction SilentlyContinue) { $py = $c; break } }
if (-not $py) { Write-Host "[FAIL] Python nicht gefunden (winget install Python.Python.3.13)"; exit 2 }
$pyArgs = @()
if ($py -eq "py") { $pyArgs += "-3" }
$pyArgs += @((Join-Path $here "nexus_syscheck.py"), "--drive-root", $DriveRoot)
if ($Device) { $pyArgs += @("--device", $Device) }
& $py @pyArgs
$rc = $LASTEXITCODE
$rep = Join-Path $env:LOCALAPPDATA "NEXUS\local\reports"
$last = Get-ChildItem (Join-Path $rep "syscheck_*.json") -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1
if ($DeepLocal -and (Test-Path (Join-Path $here "Test-NexusLocal.ps1"))) {
  Write-Host "`n--- Tiefentest Local Stack (Test-NexusLocal.ps1 -SkipLlm) ---"
  & powershell -ExecutionPolicy Bypass -File (Join-Path $here "Test-NexusLocal.ps1") -SkipLlm
}
if ($last) {
  $md = [IO.Path]::ChangeExtension($last.FullName, ".md")
  if (Test-Path $md) { Get-Content $md -Raw | Set-Clipboard; Write-Host "Zusammenfassung in Zwischenablage: $md" }
  if ($PublishToDrive) {
    $dst = Join-Path $DriveRoot "USECASES\OLLAMA_AnythingLLM\syscheck"
    New-Item -ItemType Directory -Force $dst | Out-Null
    foreach ($f in @($last.FullName, $md, "$($last.FullName).sha256")) { if (Test-Path $f) { Copy-Item $f $dst } }
    $h1 = (Get-FileHash $last.FullName -Algorithm SHA256).Hash
    $h2 = (Get-FileHash (Join-Path $dst $last.Name) -Algorithm SHA256).Hash
    Write-Host ("Drive-Kopie {0}: {1}" -f $dst, $(if ($h1 -eq $h2) { "READBACK_OK sha256 $h1" } else { "HASH_MISMATCH" }))
  }
}
exit $rc
