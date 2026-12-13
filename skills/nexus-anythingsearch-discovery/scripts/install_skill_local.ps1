[CmdletBinding()]
param(
  [string]$SkillRoot = "$env:USERPROFILE\.codex\skills\nexus-anythingsearch-discovery"
)
$ErrorActionPreference = "Stop"
$PackageRoot = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $PackageRoot "SKILL.md"))) { throw "SKILL.md missing: $PackageRoot" }
if (Test-Path $SkillRoot) {
  throw "Target exists. Back it up and compare before replacement: $SkillRoot"
}
New-Item -ItemType Directory -Force -Path $SkillRoot | Out-Null
Copy-Item -Path (Join-Path $PackageRoot "*") -Destination $SkillRoot -Recurse -Force
$required = @("SKILL.md","nexus_source\discovery_sidecar.py","scripts\discovery.py","scripts\reconcile_cloud.py","tests\test_discovery.py","schemas\discovery-report.schema.json","scripts\verify_recovered_7_originals.py","tests\test_verify_recovered_7.py")
$missing = @($required | Where-Object { -not (Test-Path (Join-Path $SkillRoot $_)) })
if ($missing.Count -gt 0) { throw "Install incomplete: $($missing -join ', ')" }
Write-Output "INSTALL_COPIED: $SkillRoot"
Write-Output "NEXT: run preflight and tests; no scheduler was installed."
