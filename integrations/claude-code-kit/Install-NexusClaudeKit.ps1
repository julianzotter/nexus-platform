<#
.SYNOPSIS
  Activates the NEXUS Claude Code kit (CLAUDE.md, deny rules, Stop hook) in a local repo
  and merges the R1 deny rules into the user settings (~/.claude/settings.json).
.DESCRIPTION
  Dry run by default (prints planned actions). Use -Apply to write.
  R1: nothing is deleted. Every replaced file is first copied to <folder>\_ALT\<name>.<timestamp>.
.EXAMPLE
  .\Install-NexusClaudeKit.ps1 -RepoPath C:\Users\julia\NEXUS\nexus-platform
  .\Install-NexusClaudeKit.ps1 -RepoPath C:\Users\julia\NEXUS\nexus-platform -Apply
#>
param(
  [Parameter(Mandatory)] [string] $RepoPath,
  [string] $UserSettings = (Join-Path $HOME ".claude\settings.json"),
  [switch] $Apply
)
$ErrorActionPreference = "Stop"
$Kit = $PSScriptRoot
$Stamp = Get-Date -Format "yy_MM_dd_HHmmss"
$Log = [System.Collections.Generic.List[string]]::new()

function Backup-File([string] $Path) {
  if (-not (Test-Path $Path)) { return }
  $alt = Join-Path (Split-Path $Path) "_ALT"
  $dst = Join-Path $alt ("{0}.{1}" -f (Split-Path $Path -Leaf), $Stamp)
  $Log.Add("BACKUP $Path -> $dst")
  if ($Apply) { New-Item -ItemType Directory -Force $alt | Out-Null; Copy-Item $Path $dst }
}

function Copy-KitFile([string] $Rel, [string] $DstRel) {
  $src = Join-Path $Kit $Rel; $dst = Join-Path $RepoPath $DstRel
  Backup-File $dst
  $Log.Add("COPY $src -> $dst")
  if ($Apply) { New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null; Copy-Item $src $dst -Force }
}

# 1) Project kit into repo
Copy-KitFile "CLAUDE.md" "CLAUDE.md"
Copy-KitFile ".claude\settings.json" ".claude\settings.json"
Copy-KitFile ".claude\hooks\nexus_done_gate.py" ".claude\hooks\nexus_done_gate.py"

# 2) Merge R1 deny rules into user settings (union, existing entries kept)
$kitDeny = (Get-Content (Join-Path $Kit ".claude\settings.json") -Raw | ConvertFrom-Json).permissions.deny
$user = if (Test-Path $UserSettings) { Get-Content $UserSettings -Raw | ConvertFrom-Json } else { [pscustomobject]@{} }
if (-not $user.PSObject.Properties["permissions"]) { $user | Add-Member permissions ([pscustomobject]@{}) }
$old = @($user.permissions.deny | Where-Object { $_ })
$new = @($old + $kitDeny | Select-Object -Unique)
$Log.Add("USER-DENY $UserSettings : $($old.Count) -> $($new.Count) rules")
if ($Apply -and $new.Count -ne $old.Count) {
  Backup-File $UserSettings
  if ($user.permissions.PSObject.Properties["deny"]) { $user.permissions.deny = $new }
  else { $user.permissions | Add-Member deny $new }
  # UTF-8 without BOM (Windows PowerShell 5.1 -Encoding UTF8 would add a BOM)
  [IO.File]::WriteAllText($UserSettings, ($user | ConvertTo-Json -Depth 20), [Text.UTF8Encoding]::new($false))
}

# 3) Receipt (hashes of the activated files)
$mode = if ($Apply) { "APPLIED" } else { "DRY-RUN" }
$Log | ForEach-Object { Write-Output $_ }
if ($Apply) {
  foreach ($f in "CLAUDE.md", ".claude\settings.json", ".claude\hooks\nexus_done_gate.py") {
    $h = (Get-FileHash (Join-Path $RepoPath $f) -Algorithm SHA256).Hash.ToLower()
    Write-Output "SHA256 $f $h"
  }
}
Write-Output "NEXUS-CLAUDE-KIT $mode $Stamp"
