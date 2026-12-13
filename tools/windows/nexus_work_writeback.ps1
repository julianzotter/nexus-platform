#Requires -Version 5.1
[CmdletBinding()]
param(
    [string]$RoleId = "ID04",
    [string]$Topic = "POWERSHELL-WORK-WRITEBACK",
    [string]$WorkRoot = "G:\Meine Ablage\_developement\LLM-LOCAL-SSOT\WORK",
    [string]$PluginSrc = "C:\Users\julia\nexus-platform\plugins\nexus-anythingsearch-discovery",
    [string]$PluginDriveDst = "G:\Meine Ablage\_developement\MCP-ACCESS-TOOLS\nexus-anythingsearch-discovery"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $WorkRoot -PathType Container)) {
    throw "WORK-Verzeichnis nicht gefunden oder nicht gemountet: $WorkRoot"
}

$nowLocal = Get-Date
$nowUtc = $nowLocal.ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
$stamp = $nowLocal.ToString("yy_MM_dd_HHmm")
$reportName = "${stamp}_${RoleId}_${Topic}_LEDGER-PENDING.md"
$reportPath = Join-Path -Path $WorkRoot -ChildPath $reportName

$pluginCopyInfo = "NOT_COPIED"
$pluginHashInfo = "N/A"
if (Test-Path -LiteralPath $PluginSrc -PathType Container) {
    New-Item -ItemType Directory -Force -Path $PluginDriveDst | Out-Null
    Copy-Item -Path (Join-Path $PluginSrc "*") -Destination $PluginDriveDst -Recurse -Force
    $mcpSrc = Join-Path $PluginSrc "mcp_server.py"
    $mcpDst = Join-Path $PluginDriveDst "mcp_server.py"
    if ((Test-Path -LiteralPath $mcpSrc) -and (Test-Path -LiteralPath $mcpDst)) {
        $hSrc = (Get-FileHash -Algorithm SHA256 -LiteralPath $mcpSrc).Hash
        $hDst = (Get-FileHash -Algorithm SHA256 -LiteralPath $mcpDst).Hash
        if ($hSrc -eq $hDst) {
            $pluginCopyInfo = "VERIFIED_BYTE_EQUAL"
            $pluginHashInfo = $hDst
        } else {
            $pluginCopyInfo = "HASH_MISMATCH"
        }
    }
}

$body = @"
---
type: STATUSREPORT
role_id: $RoleId
timestamp_utc: "$nowUtc"
agbs_version_read: v007.4
role_register_version: NEXUS-ROLES-v1.4
registration_status: REGISTRATION_PENDING
release_gate: NO_RELEASE_GO
---

# NEXUS Statusbericht – Lokaler PowerShell-Writeback auf G:\WORK

- **Zeitpunkt (lokal):** $($nowLocal.ToString("yyyy-MM-dd HH:mm:ss zzz"))
- **Zielordner:** $WorkRoot
- **Plugin-Spiegelung (`mcp_server.py`):** $pluginCopyInfo
- **SHA-256 (`mcp_server.py`):** $pluginHashInfo
- **Governance:** Keine Löschungen, keine E-Mails, keine Freigabe ohne ID01 (`NO_RELEASE_GO`).
"@

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($reportPath, $body, $utf8NoBom)

# Rohbyte-Readback & SHA-256-Prüfung
$readBackBytes = [System.IO.File]::ReadAllBytes($reportPath)
$sha256Managed = [System.BitConverter]::ToString(
    ([System.Security.Cryptography.SHA256]::Create()).ComputeHash($readBackBytes)
).Replace("-", "")

[PSCustomObject]@{
    ReportFile       = $reportPath
    BytesWritten     = $readBackBytes.Length
    ReadbackSHA256   = $sha256Managed
    PluginSyncStatus = $pluginCopyInfo
    PluginSHA256     = $pluginHashInfo
    ReleaseGate      = "NO_RELEASE_GO"
} | Format-List