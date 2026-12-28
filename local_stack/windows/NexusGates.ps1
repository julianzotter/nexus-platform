# NEXUS Local Stack - Entscheidungsregeln fuer Modellwahl und Abnahme (T7, T8).
# Nur reine Funktionen ohne Netz-, Datei- oder Systemzugriff; geladen per Dot-Sourcing.
# Tests: tests\windows\test_local_stack_gates.ps1

function Get-NexusModelTag([string]$Name) {
  # Ollama meldet "name:latest", wenn beim Anlegen kein Tag angegeben wurde.
  if ($Name -and $Name -notmatch ":") { "${Name}:latest" } else { $Name }
}

function Find-NexusModel($Models, [string]$Name) {
  $tag = Get-NexusModelTag $Name
  @($Models | Where-Object { $_ -and (Get-NexusModelTag $_.name) -eq $tag }) | Select-Object -First 1
}

function Get-NexusVramReserveMiB([string]$SmiLine) {
  # Eingabe: "used, total" aus nvidia-smi (MiB, erste GPU). Unlesbar = $null, nie 0 oder ein Schaetzwert.
  if ($SmiLine -match "^\s*(\d+)\s*,\s*(\d+)") { [int]$Matches[2] - [int]$Matches[1] } else { $null }
}

function Get-NexusModelRejection($Rows, [string]$Name, [int]$MinReserveMiB, [double]$MinTokensPerS) {
  # Leerer Rueckgabewert = geeignet. Alle Messphasen (kalt und warm) muessen die Grenzen einhalten.
  $mine = @($Rows | Where-Object { $_ -and $_.model -eq $Name })
  if ($mine.Count -eq 0) { return "nicht gemessen" }
  foreach ($r in $mine) {
    if ($r.status -ne "OK") { return "Messung $($r.phase): $($r.status)" }
    if ($null -eq $r.gpu_pct -or $r.gpu_pct -lt 100) { return "GPU $($r.gpu_pct) % ($($r.phase))" }
    if ($null -eq $r.vram_reserve_mib) { return "VRAM-Reserve unbekannt ($($r.phase))" }
    if ($r.vram_reserve_mib -lt $MinReserveMiB) { return "VRAM-Reserve $($r.vram_reserve_mib) < $MinReserveMiB MiB ($($r.phase))" }
  }
  $warm = @($mine | Where-Object { $_.phase -eq "warm" }) | Select-Object -First 1
  if (-not $warm) { return "Warmmessung fehlt" }
  if ($null -eq $warm.tokens_per_s -or $warm.tokens_per_s -lt $MinTokensPerS) { return "$($warm.tokens_per_s) tok/s < $MinTokensPerS" }
  return ""
}

function Select-NexusDefaultModel($Rows, [string[]]$Candidates, [int]$MinReserveMiB, [double]$MinTokensPerS = 15) {
  # Reihenfolge der Kandidaten entscheidet, nicht die Kontextgroesse. Kein Kandidat geeignet -> model = $null.
  $rejected = @()
  foreach ($name in $Candidates) {
    $why = Get-NexusModelRejection $Rows $name $MinReserveMiB $MinTokensPerS
    if (-not $why) { return [pscustomobject]@{ model = $name; rejected = $rejected } }
    $rejected += "${name}: $why"
  }
  [pscustomobject]@{ model = $null; rejected = $rejected }
}

function Get-NexusLlmVerdict($Result, [string]$Expected, $Loaded, $Installed, [string]$ExpectedText = "OK") {
  # Result = structuredContent von local_llm, Loaded = /api/ps, Installed = /api/tags.
  $ps = Find-NexusModel $Loaded $Expected
  $tag = Find-NexusModel $Installed $Expected
  $v = [ordered]@{}
  $v.model = if ((Get-NexusModelTag $Result.model) -ne (Get-NexusModelTag $Expected)) { "FAIL (Antwort von '$($Result.model)', erwartet '$Expected')" }
             elseif (-not $ps) { "FAIL ('$Expected' nicht geladen; geladen: $((@($Loaded) | ForEach-Object { $_.name }) -join ', '))" }
             elseif (-not $ps.digest -or -not $tag.digest) { "FAIL (Digest fehlt)" }
             elseif ($ps.digest -ne $tag.digest) { "FAIL (Digest geladen $($ps.digest) <> installiert $($tag.digest))" }
             else { "PASS ($($ps.name), ctx $($ps.context_length), digest $($ps.digest))" }
  $answer = "$($Result.content)".Trim()
  $v.answer = if ($answer.TrimEnd(".") -ceq $ExpectedText) { "PASS" } else { "FAIL (Antwort '$($answer.Substring(0, [math]::Min(80, $answer.Length)))', erwartet '$ExpectedText')" }
  $gpu = if ($ps -and $ps.size) { [math]::Floor(100 * $ps.size_vram / $ps.size) } else { $null }
  $v.gpu = if ($null -eq $gpu) { "FAIL (nicht messbar)" } elseif ($gpu -ge 100) { "PASS" } else { "FAIL (GPU $gpu %)" }
  $v
}

function Get-NexusBridgeVerdict($Rules, [string[]]$Expected) {
  $have = @($Rules | Where-Object { $_ })
  if ($have.Count -eq 0) { return "NOT_CONFIGURED (keine Regeln; erwartet: $($Expected -join ', '))" }
  $missing = @($Expected | Where-Object { @($have | ForEach-Object { $_.name }) -notcontains $_ })
  if ($missing.Count) { return "FAIL (Regel fehlt: $($missing -join ', '))" }
  $text = ($have | ForEach-Object { "$($_.name)=$(if (-not $_.last) { 'kein Lauf' } elseif ($_.last.blocked) { $_.last.blocked } else { 'OK' })" }) -join ", "
  if (@($have | Where-Object { $_.last -and $_.last.blocked }).Count) { return "FAIL ($text)" }
  if (@($have | Where-Object { -not $_.last }).Count) { return "NOT_RUN ($text)" }
  "PASS ($text)"
}
