param(
    [string]$NexusRoot = "C:\NEXUS\nexus-ssot",
    [string]$PythonExe = "python",
    [string]$DbPath = "C:\NEXUS\nexus-ssot\work\nexus_ssot_shadow.sqlite",
    [string]$DiscoveryHome = "$env:LOCALAPPDATA\NEXUS\Discovery",
    [string]$MountRoot = "G:\Meine Ablage",
    [string]$PrimaryRegistry = "G:\Meine Ablage\_developement\REGISTRY\file-registry.jsonl",
    [string]$SecondaryRegistry = "G:\Meine Ablage\_developement\REGISTRY\FILE-REGISTRYX.JSONL",
    [string]$StagingDir = "C:\NEXUS\nexus-ssot\staging",
    [string]$LogDir = "C:\NEXUS\nexus-ssot\logs",
    [string]$RepoPath = "C:\Users\julia\nexus-platform",
    [string]$AnythingSearchDb = "",
    [string]$CloudDeltaJson = "C:\\NEXUS\\nexus-ssot\\outputs\\cloud_delta_report.json"
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
New-Item -ItemType Directory -Force -Path $StagingDir | Out-Null

$ts = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
$logFile = Join-Path $LogDir "maintenance_$ts.log"
$env:PYTHONPATH = $NexusRoot

"[$ts] Starting NEXUS 15-minute maintenance & discovery cycle (SHADOW_REGISTRY / NO_RELEASE_GO)" | Out-File -FilePath $logFile -Encoding utf8

# 1. Lokaler Discovery-Sidecar-Refresh (Mount vs. AnythingSearch.db mit FULL OUTER JOIN & Kollisionserkennung)
$sidecarScript = Join-Path $NexusRoot "nexus_source\discovery_sidecar.py"
if ((Test-Path $sidecarScript) -and (Test-Path $MountRoot)) {
    "[$ts] Running discovery_sidecar.py refresh..." | Out-File -FilePath $logFile -Append -Encoding utf8
    $discArgs = @("-I", "-B", "-X", "utf8", $sidecarScript, "refresh", "--home", $DiscoveryHome, "--root", $MountRoot)
    if ($AnythingSearchDb -ne "") {
        $discArgs += @("--db", $AnythingSearchDb)
    }
    & $PythonExe @discArgs 2>&1 | Out-File -FilePath $logFile -Append -Encoding utf8
}

# 2. SQLite SSOT Reconciliation + Integritaets- & SHA-256-Readback-Pruefung
$cliScript = Join-Path $NexusRoot "scripts\nexus_cli.py"
$cliArgs = @(
    "-I", "-B", "-X", "utf8", $cliScript, "maintenance",
    "--db", $DbPath,
    "--staging", $StagingDir,
    "--repo", $RepoPath
)

if (Test-Path $PrimaryRegistry) { $cliArgs += @("--primary", $PrimaryRegistry) }
if (Test-Path $SecondaryRegistry) { $cliArgs += @("--secondary", $SecondaryRegistry) }

$extraFiles = @()
if (Test-Path $PrimaryRegistry) { $extraFiles += $PrimaryRegistry }
if (Test-Path $SecondaryRegistry) { $extraFiles += $SecondaryRegistry }
$discStatus = Join-Path $DiscoveryHome "status.json"
if (Test-Path $discStatus) { $extraFiles += $discStatus }
if ($extraFiles.Count -gt 0) {
    $cliArgs += @("--files") + $extraFiles
}

"[$ts] Executing nexus_cli.py maintenance..." | Out-File -FilePath $logFile -Append -Encoding utf8
$output = & $PythonExe @cliArgs 2>&1
$exitCode = $LASTEXITCODE
$output | Out-File -FilePath $logFile -Append -Encoding utf8

if ($exitCode -ne 0) {
    throw "NEXUS maintenance failed with exit code $exitCode. See $logFile"
}

# 3. Optional Cloud-Delta -> SQLite SSOT ingest (idempotent, SHADOW only)
if (Test-Path -LiteralPath $CloudDeltaJson) {
    $deltaHash = (Get-FileHash -LiteralPath $CloudDeltaJson -Algorithm SHA256).Hash.ToLowerInvariant()
    "[$ts] Cloud delta found: $CloudDeltaJson SHA256=$deltaHash" | Out-File -FilePath $logFile -Append -Encoding utf8
    $deltaArgs = @("-I", "-B", "-X", "utf8", $cliScript, "delta-ingest",
        "--db", $DbPath, "--delta-json", $CloudDeltaJson, "--source-label", "cloud_delta_reconciler")
    if (Test-Path -LiteralPath $MountRoot) { $deltaArgs += @("--local-root", $MountRoot) }
    $deltaOutput = & $PythonExe @deltaArgs 2>&1
    $deltaExit = $LASTEXITCODE
    $deltaOutput | Out-File -FilePath $logFile -Append -Encoding utf8
    "[$ts] delta-ingest exit=$deltaExit release_gate=NO_RELEASE_GO" | Out-File -FilePath $logFile -Append -Encoding utf8
    if ($deltaExit -ne 0) { throw "delta-ingest failed ($deltaExit). See $logFile" }
} else {
    "[$ts] No Cloud Delta JSON; delta-ingest skipped (NO_RELEASE_GO)" | Out-File -FilePath $logFile -Append -Encoding utf8
}

"[$ts] Completed NEXUS 15-minute maintenance & discovery cycle successfully (NO_RELEASE_GO)." | Out-File -FilePath $logFile -Append -Encoding utf8
