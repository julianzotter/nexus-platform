# Behaviour test for local_stack/windows/NexusGates.ps1: model choice and acceptance T7/T8 must not pass without proof.
$ErrorActionPreference = "Stop"
$win = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot "../../local_stack/windows"))
foreach ($f in "NexusGates.ps1", "Setup-NexusModels.ps1", "Test-NexusLocal.ps1", "Test-NexusSystem.ps1") {
  $tokens = $null; $errs = $null
  [System.Management.Automation.Language.Parser]::ParseFile((Join-Path $win $f), [ref]$tokens, [ref]$errs) | Out-Null
  if (@($errs).Count) { throw "PowerShell parse failure: $f" }
}
. (Join-Path $win "NexusGates.ps1")
$script:n = 0
function Assert-Like([string]$Actual, [string]$Pattern, [string]$Label) {
  $script:n++; if ($Actual -notlike $Pattern) { throw "FAILED: $Label - got '$Actual', expected '$Pattern'" }
}

# --- Modellwahl: Messwerte vom 25.11.2026 (local_stack/MEASUREMENTS.md) ---
$std = "nexus-q35-9b-16k"; $big = "nexus-q35-9b-32k"; $small = "nexus-q35-4b-32k"; $order = @($std, $small)
function Row($Model, $Reserve, $Tps = 80, $Gpu = 100, $Status = "OK") {
  foreach ($p in "kalt", "warm") {
    [pscustomobject]@{ model = $Model; phase = $p; status = $Status; tokens_per_s = $Tps; gpu_pct = $Gpu; vram_reserve_mib = $Reserve }
  }
}
function Pick($Rows, $Min = 500) { "$((Select-NexusDefaultModel $Rows $order $Min).model)" }
Assert-Like (Pick (@(Row $std 707) + @(Row $big 638 44) + @(Row $small 3523 118))) $std "32k never wins by context size"
Assert-Like (Pick (@(Row $std 707) + @(Row $big 638 44) + @(Row $small 3523 118)) 1024) $small "reserve below limit falls back to 4b"
Assert-Like (Pick (@(Row $std 499) + @(Row $big 9000))) "" "no eligible candidate selects nothing, not 32k"
Assert-Like (Pick @(Row $std $null)) "" "unknown reserve is not eligible"
Assert-Like (Pick @(Row $std 707 14.9)) "" "too slow"
Assert-Like (Pick @(Row $std 707 80 99)) "" "CPU offload"
Assert-Like (Pick @(Row $std 707 80 100 "FAIL timeout")) "" "failed measurement"
Assert-Like (Pick @(Row $std 500)) $std "limit itself is allowed"
$mixed = @(Row $std 707); $mixed[0].vram_reserve_mib = 100
Assert-Like (Pick $mixed) "" "cold phase must meet the reserve as well"
Assert-Like (Pick @()) "" "no measurements"
Assert-Like "$(Get-NexusVramReserveMiB '9533, 10240')" "707" "reserve from nvidia-smi"
Assert-Like "$($null -eq (Get-NexusVramReserveMiB '[N/A], 10240'))" "True" "unreadable reserve is null"

# --- T7 ---
function M($Name, $Digest = "d1", $Vram = 100) { [pscustomobject]@{ name = $Name; digest = $Digest; size = 100; size_vram = $Vram; context_length = 16384 } }
$good = [pscustomobject]@{ model = $std; content = "OK" }
$tags = @((M "${std}:latest"), (M "other:latest" "d2"))
$v = Get-NexusLlmVerdict $good $std @((M "nomic-embed-text:latest" "e" 0), (M "${std}:latest")) $tags
Assert-Like $v.model "PASS*d1*" "expected model found behind another loaded model"
Assert-Like $v.answer "PASS" "answer"; Assert-Like $v.gpu "PASS" "gpu of the expected model, not of the first entry"
$v = Get-NexusLlmVerdict $good $std @(M "other:latest" "d2") $tags
Assert-Like $v.model "FAIL*nicht geladen*other*" "wrong model loaded"; Assert-Like $v.gpu "FAIL*" "no gpu proof from wrong model"
Assert-Like (Get-NexusLlmVerdict $good $std @(M "${std}-old:latest") $tags).model "FAIL*" "name prefix is no match"
Assert-Like (Get-NexusLlmVerdict ([pscustomobject]@{ model = "other"; content = "OK" }) $std @(M $std) $tags).model "FAIL*other*" "gateway answered with another model"
Assert-Like (Get-NexusLlmVerdict $good $std @(M $std "zz") $tags).model "FAIL*Digest*" "digest mismatch"
Assert-Like (Get-NexusLlmVerdict $good $std @(M $std $null) $tags).model "FAIL*Digest*" "digest missing"
Assert-Like (Get-NexusLlmVerdict $good $std @() @()).model "FAIL*" "nothing loaded"
Assert-Like (Get-NexusLlmVerdict $good $std @(M $std "d1" 99) $tags).gpu "FAIL*99*" "partial offload"
foreach ($bad in "", "Nicht OK", "ok", "OK, gerne", $null) {
  Assert-Like (Get-NexusLlmVerdict ([pscustomobject]@{ model = $std; content = $bad }) $std @(M $std) $tags).answer "FAIL*" "answer '$bad'"
}

# --- T8 ---
$exp = @("work_to_onedrive", "onedrive_inbox_to_work")
function New-Rule($Name, $Blocked = $null, [switch]$NoRun) { [pscustomobject]@{ name = $Name; last = $(if ($NoRun) { $null } else { [pscustomobject]@{ blocked = $Blocked } }) } }
Assert-Like (Get-NexusBridgeVerdict @((New-Rule $exp[0]), (New-Rule $exp[1])) $exp) "PASS*" "both rules ran"
Assert-Like (Get-NexusBridgeVerdict @() $exp) "NOT_CONFIGURED*" "empty rule list"
Assert-Like (Get-NexusBridgeVerdict $null $exp) "NOT_CONFIGURED*" "no rule list"
Assert-Like (Get-NexusBridgeVerdict @(New-Rule $exp[0]) $exp) "FAIL*fehlt*inbox*" "one rule missing"
Assert-Like (Get-NexusBridgeVerdict @((New-Rule $exp[0]), (New-Rule $exp[1] "SOURCE_NOT_MOUNTED")) $exp) "FAIL*SOURCE_NOT_MOUNTED*" "blocked rule"
Assert-Like (Get-NexusBridgeVerdict @((New-Rule $exp[0]), (New-Rule $exp[1] -NoRun)) $exp) "NOT_RUN*" "rule never ran"
"PASS: $script:n checks"
