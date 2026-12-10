# nexus_l1 UTF-8 / exit-code check for Windows (cp1252 console, redirected output).
# Usage (repo root):  powershell -ExecutionPolicy Bypass -File tools\windows\nexus_l1_utf8_check.ps1
# File is UTF-8 WITH BOM on purpose (Windows PowerShell 5.1 reads BOM-less scripts as ANSI).
# Prints PASS/FAIL per check, exit 0 only if all pass. Writes only below $env:TEMP. Deletes nothing.
$ErrorActionPreference = "Stop"
$py = if ($env:NEXUS_PY) { $env:NEXUS_PY } else { "python" }
$env:PYTHONUTF8 = "0"; Remove-Item Env:PYTHONIOENCODING -ErrorAction SilentlyContinue
$work = Join-Path $env:TEMP ("nexus_l1_utf8_" + [guid]::NewGuid().ToString("N").Substring(0, 8) + "_Prüf_γ")
New-Item -ItemType Directory -Path $work | Out-Null
$fix = "tests\fixtures\public\nexus_l1\sample_norm_synthetic.md"
$fail = 0
function Check($name, $ok, $detail) {
    if ($ok) { Write-Host "PASS $name" } else { Write-Host "FAIL $name :: $detail"; $script:fail++ }
}

$pkg = & $py -m tools.nexus_l1.cli ingest $fix --doc-id SAMPLE-EC5 --out "$work\pk" --classification internal
Check "ingest exit 0 (unicode path)" ($LASTEXITCODE -eq 0) "exit=$LASTEXITCODE"
$pkg = ($pkg | Select-Object -Last 1).Trim()

# raw byte redirection via cmd (no PowerShell re-encoding)
$raw = "$work\query_raw.json"
cmd /c "$py -m tools.nexus_l1.cli query `"$pkg`" `"Teilsicherheitsbeiwert γM`" > `"$raw`""
Check "query exit 0 under cp1252 console" ($LASTEXITCODE -eq 0) "exit=$LASTEXITCODE"
$txt = [System.Text.Encoding]::UTF8.GetString([System.IO.File]::ReadAllBytes($raw))
Check "redirected stdout is UTF-8 with gamma" ($txt.Contains([string][char]0x03B3)) "no U+03B3 in output"

$out = "$work\check_γ.json"
& $py -m tools.nexus_l1.cli check $pkg "Für Brettschichtholz darf γM = 1,25 angesetzt werden." --cite "SAMPLE-EC5#2.4(2)" --json-out $out
Check "gate positive exit 0" ($LASTEXITCODE -eq 0) "exit=$LASTEXITCODE"
$bytes = [System.IO.File]::ReadAllBytes($out)
Check "json-out has no BOM" (-not ($bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB)) "BOM found"
Check "json-out PASS" (([System.Text.Encoding]::UTF8.GetString($bytes) | ConvertFrom-Json).status -eq "PASS") "status"

& $py -m tools.nexus_l1.cli check $pkg "γM = 1,25" --json-out "$work\neg.json"
Check "gate negative exit 2" ($LASTEXITCODE -eq 2) "exit=$LASTEXITCODE"

Set-Content -Path "$work\x.docx" -Value "x"
& $py -m tools.nexus_l1.cli ingest "$work\x.docx" --doc-id X --out "$work\o" 2>$null
Check "format error exit 12" ($LASTEXITCODE -eq 12) "exit=$LASTEXITCODE"

Write-Host "work dir: $work"
if ($fail -gt 0) { Write-Host "RESULT FAIL ($fail)"; exit 1 } else { Write-Host "RESULT PASS"; exit 0 }
