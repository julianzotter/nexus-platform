# Behaviour test for integrations/claude-code-kit/Install-NexusClaudeKit.ps1 (dry run, apply, idempotence, R1 backups).
$ErrorActionPreference = "Stop"
$kit = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot "..\..\integrations\claude-code-kit"))
$script = Join-Path $kit "Install-NexusClaudeKit.ps1"
$tokens = $null; $parseErrors = $null
[System.Management.Automation.Language.Parser]::ParseFile($script, [ref]$tokens, [ref]$parseErrors) | Out-Null
if (@($parseErrors).Count -ne 0) { throw "PowerShell parse failure: Install-NexusClaudeKit.ps1" }

$root = Join-Path ([IO.Path]::GetTempPath()) ("nexus-kit-test-" + [guid]::NewGuid())
$repo = Join-Path $root "repo"; $userDir = Join-Path $root "user"
New-Item -ItemType Directory -Force $repo, $userDir | Out-Null
$userSettings = Join-Path $userDir "settings.json"
'{"model":"opus","permissions":{"deny":["Bash(rm:*)","Bash(custom:*)"]}}' | Set-Content $userSettings -Encoding UTF8
"old" | Set-Content (Join-Path $repo "CLAUDE.md")

function Assert-True($cond, [string]$label) { if (-not $cond) { throw "FAILED: $label" } }
function Invoke-Kit([switch]$Apply) {
    if ($Apply) { & $script -RepoPath $repo -UserSettings $userSettings -Apply } else { & $script -RepoPath $repo -UserSettings $userSettings }
}
try {
    $dry = Invoke-Kit
    Assert-True ($dry -match "DRY-RUN") "dry run marker"
    Assert-True (-not (Test-Path (Join-Path $repo ".claude"))) "dry run writes nothing"
    Assert-True ((Get-Content (Join-Path $repo "CLAUDE.md") -Raw).Trim() -eq "old") "dry run keeps CLAUDE.md"

    $out = Invoke-Kit -Apply
    Assert-True ($out -match "APPLIED") "apply marker"
    foreach ($f in "CLAUDE.md", ".claude/settings.json", ".claude/hooks/nexus_done_gate.py") {
        $a = (Get-FileHash (Join-Path $repo $f)).Hash; $b = (Get-FileHash (Join-Path $kit $f)).Hash
        Assert-True ($a -eq $b) "copied bytes $f"
    }
    Assert-True (@(Get-ChildItem (Join-Path $repo "_ALT") -Filter "CLAUDE.md.*").Count -eq 1) "R1 backup of old CLAUDE.md"
    $u = Get-Content $userSettings -Raw | ConvertFrom-Json
    $kitDeny = (Get-Content (Join-Path $kit ".claude/settings.json") -Raw | ConvertFrom-Json).permissions.deny
    Assert-True ($u.model -eq "opus") "other user keys kept"
    Assert-True ($u.permissions.deny -contains "Bash(custom:*)") "existing deny kept"
    Assert-True (@($u.permissions.deny).Count -eq ($kitDeny.Count + 1)) "union without duplicates"
    Assert-True (@(Get-ChildItem (Join-Path $userDir "_ALT")).Count -eq 1) "R1 backup of user settings"
    $bytes = [IO.File]::ReadAllBytes($userSettings)
    Assert-True (-not ($bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB)) "user settings without BOM"

    $again = Invoke-Kit -Apply
    $u2 = Get-Content $userSettings -Raw | ConvertFrom-Json
    Assert-True (@($u2.permissions.deny).Count -eq @($u.permissions.deny).Count) "idempotent deny merge"
    Write-Output "test_install_claude_kit: OK"
} finally {
    Remove-Item -Recurse -Force $root -ErrorAction SilentlyContinue
}
