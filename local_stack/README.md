# NEXUS Local Stack v0.1.0 (Review-Kandidat, ID05)

Lokale, automatisch startende NEXUS-Laufzeit auf der ID01-Workstation, damit token-intensive
Arbeit lokal statt in Cloud-LLMs läuft. Nur Python-Standardbibliothek zur Laufzeit; `pytest` nur für Tests.

Status: **Implementiert und auf Linux getestet. Auf Windows nicht gelaufen (NOT_RUN). Keine Produktionsfreigabe.**
Freigabe erst nach Windows-Abnahme (`Test-NexusLocal.ps1`), unabhängigem Review und ID01-Entscheid (AGENTS.md Punkt 8).

## Architektur

```
Anmeldung Windows ──► Aufgabe "NEXUS-LocalStack" (AtLogOn +1 min, Watchdog alle 15 min, RestartCount 5)
                        └─► pythonw -m nexus_local.supervisor   (Einzelinstanz-Sperre, Job Object)
                              ├─ control_tower  127.0.0.1:8770   TASK-MANAGER-Dashboard
                              ├─ mcp_gateway    127.0.0.1:8766/mcp  MCP 2026-07-28 + Legacy 2025-11-25
                              ├─ ollama         127.0.0.1:11434  nur Überwachung (wird nie gestoppt)
                              ├─ bridges        OneDrive ⇄ Google Drive (G:) – einwegige Regeln, Journal
                              ├─ git_mirror     EXPORT-APPROVED ─► GitHub review/* (standardmäßig AUS)
                              ├─ gpt_to_skill   GPT-Export ─► SKILL.md (lokales Staging)
                              └─ reporter       Heartbeat LLM-HISTORY-LOG + Statusbericht WORK
```

## Wo laufen die Watcher?

Ausschließlich auf der Workstation. Nur dort sind Drive for desktop (G:), OneDrive und Git gleichzeitig eingebunden.

| Was | Ort | Warum |
|---|---|---|
| Programmcode (unveränderlich je Version) | `%LOCALAPPDATA%\NEXUS\local\app\<commit>\` | Kein laufender Code in Cloud-/Git-Arbeitskopie |
| Konfiguration | `%LOCALAPPDATA%\NEXUS\local\nexus-local.json` | wird vom Installer nie überschrieben |
| Zustand (SQLite, Journal, Sperre) | `%LOCALAPPDATA%\NEXUS\local\state\` | nie in synchronisierten Ordnern |
| Logs (Tagesdateien, nie gelöscht) | `%LOCALAPPDATA%\NEXUS\local\logs\` | |
| Token (nur Benutzer-ACL) | `%LOCALAPPDATA%\NEXUS\local\token.txt` | nie in WORK/Repo |
| Brücken-Eingang OneDrive | `%OneDrive%\NEXUS\INBOX\` ─► `WORK\_INBOX_ONEDRIVE\` | nur neue Dateien |
| Spiegel WORK ─► OneDrive | `%OneDrive%\NEXUS\WORK-MIRROR\` | neu + geändert, Vorversion in `.nexus_versions` |
| Git-Freigabeordner | `%OneDrive%\NEXUS\EXPORT-APPROVED\` | nur was ID01 hier ablegt, geht nach GitHub |
| GPT-Exporte / Skill-Staging | `%LOCALAPPDATA%\NEXUS\local\gpt-exports\`, `...\skills-staging\` | privat, außerhalb aller Syncs |

Die Cloud-Synchronisierung selbst übernehmen Drive for desktop und der OneDrive-Client. Die Brücken
lesen, kopieren und schreiben nur lokal. Sie löschen nie und überschreiben nie fremde Änderungen.

## Installation (Workstation, normale PowerShell, kein Admin)

```powershell
git clone https://github.com/julianzotter/nexus-platform.git $env:USERPROFILE\nexus-platform   # falls noch nicht vorhanden
cd $env:USERPROFILE\nexus-platform; git fetch origin; git checkout feat/local-stack-id05
powershell -ExecutionPolicy Bypass -File .\local_stack\windows\Install-NexusLocal.ps1
```

Der Installer legt Ordner, Token und die Aufgabe an. Er richtet die Modelle ein (fragt nach dem Ollama-Neustart),
startet den Stack, führt den Abnahmetest aus und öffnet den Control Tower.

Danach Brücken scharf schalten (ID01-Entscheidung): in `nexus-local.json` `"bridge_dry_run": false`,
dann im Control Tower `bridges` → *Neu*.

| Befehl | Zweck |
|---|---|
| `Start-NexusLocal.cmd` | Start über die Aufgabenplanung + Dashboard öffnen |
| `Stop-NexusLocal.cmd` | geordneter Stopp; bleibt gestoppt bis zum nächsten Start |
| `Test-NexusLocal.ps1` | Abnahme T1–T9 (PASS / FAIL / NOT_RUN / NOT_CONFIGURED). T7 prüft Modell und Digest, Antworttext und GPU getrennt; T8 verlangt die erwarteten Brückenregeln |
| `Setup-NexusModels.ps1 [-NoPull]` | Ollama-Umgebung, Varianten, Messung, Standardmodell |
| `Install-NexusLocal.ps1 -Uninstall` | Aufgabe abmelden (nichts wird gelöscht) |

## Lokales Modell (RTX 3080, 10 GB)

| Variante | Basis | Kontext | Rolle |
|---|---|---|---|
| `nexus-q35-9b-16k` | `qwen3.5:9b` (6,6 GB, Tools, Thinking, Vision) | 16K | Standard |
| `nexus-q35-9b-32k` | `qwen3.5:9b` | 32K | wenn Messung 100 % GPU zeigt |
| `nexus-q35-4b-32k` | `qwen3.5:4b` | 32K | schnell / Fallback |

Die KV-Cache-Kosten sind klein (32 KiB/Token f16, nur 8 von 32 Schichten mit voller Attention).
Die 32K-Stufe gilt trotzdem erst als gesetzt, wenn `Setup-NexusModels.ps1` auf dem Rechner 100 % GPU und
mindestens 15 Tokens/s gemessen hat.

Automatische Modellwahl (`windows/NexusGates.ps1`): feste Reihenfolge `-DefaultModel` (`nexus-q35-9b-16k`), dann `-FallbackModel`
(`nexus-q35-4b-32k`). Ein Kandidat braucht kalt und warm 100 % GPU und mindestens `-MinReserveMiB` freie VRAM-Reserve sowie warm
15 Tokens/s. Vorgabe ist 500 MiB (bestehende Sperrgrenze, siehe `MEASUREMENTS.md`). Ein fehlender Messwert gilt als nicht bestanden.
32K wird nie automatisch Standard, nur mit `-DefaultModel nexus-q35-9b-32k`.

DeepSeek Harness: Base URL `http://127.0.0.1:11434/v1`, Model-ID = Standardmodell, neue Session.

## MCP-Anbindung (lokale Clients)

```json
{ "mcpServers": { "nexus-local": { "type": "http", "url": "http://127.0.0.1:8766/mcp",
  "headers": { "Authorization": "Bearer <Inhalt von token.txt>" } } } }
```

Tools v1: `nexus_status`, `work_list`, `work_read`, `work_search`, `naming_check`, `gate_status`, `repo_read`, `local_llm` (nur lesen, plus lokales Modell). `naming_check`/`gate_status` stammen aus dem archivierten `tools/nexus-tower` (2026-11-26, siehe `archive/tools/nexus-tower/ARCHIVED.md`).
`web_search` erscheint nur, wenn `search.enabled=true` und ein lokales SearXNG konfiguriert ist.
Cloud-Chats (Perplexity, ChatGPT, Claude.ai) erreichen `127.0.0.1` nicht. Ein Tunnel ist bewusst nicht
eingerichtet und braucht eine eigene ID01-Entscheidung.

## Control Panel lokal (live) · `panel_sync`

Task `panel_sync` (alle 20 s) sammelt vier Quellen, bildet eine Ampel und schreibt als **einziger Schreiber** einen gehashten Snapshot.

| Quelle | Inhalt | Zugang | ohne Zugang |
|---|---|---|---|
| control | `control-data` des Panels (Work Orders, Projekte), Ablaufzeit 24 h | Repo-Klon (`paths.repo`) oder `panel.control_data` | Grau |
| github | offene PRs + CI, letzter Workflow-Lauf je Workflow auf `main`, Grund aus dem Job-Log | `GITHUB_TOKEN` / `gh auth token` / `github_token.txt` (Repo öffentlich: geht auch ohne, 60 Abrufe/h) | Rot bei HTTP-Fehler |
| datapoint | Work-Order-Index v2 (`/api/v1/work-orders`, ETag/304) | Lesetoken `NEXUS_SITES_READ_TOKEN` oder `sites_read_token.txt` | Grau |
| ledger | `reports/` und `WORK/REPORTS/` im Repo-Klon (Dateinamen, kein Drive-Registry-Nachweis) | Repo-Klon | Grau |

- Anzeige live: `http://127.0.0.1:8770/panel` (Token wie Control Tower). Push per Server-Sent Events bei Inhaltsänderung, sonst Polling 20 s mit ETag.
- Standalone im Drive: `panel.export_dir` (z. B. `G:\...\USECASES\CONTROL-PANEL`) erhält `NEXUS-CONTROL-PANEL.html`, `panel.js`, `panel.css`, `panel_snapshot.js`, `panel_state.json` + `.sha256`. Die Datei per Doppelklick öffnen: zeigt den letzten Snapshot, lädt alle 30 s neu, Knopf „Live öffnen“.
- Geschrieben wird nur bei geändertem Inhalts-Hash (keine Drive-Last). Änderungen: `logs\panel_changes.ndjson` (append-only).
- MCP-Tool `panel_state` (nur lesen) liefert Ampel, Quellenstatus und Blocker mit Zuständigkeit und Lösung.
- Grau = keine Evidenz. Gesamtampel = schlechtester Wert. Statusprojektion, keine Freigabe.

## GPTs ─► Skills

Je GPT ein Ordner in `gpt-exports\<name>\` mit `gpt.json` (Schema `nexus-skills-factory/schemas/gpt-capture.schema.json`),
`instructions.md` und optional `knowledge\*`. Der Task erzeugt `skills-staging\<slug>\SKILL.md`, `references\` und
`source-manifest.json` mit dem Status `MIGRATED_UNTESTED`. Aktiviert oder veröffentlicht wird nichts automatisch.
Actions und Auth werden nicht übernommen.

## Nachweiszustände

`LOCAL_WRITTEN_READBACK_OK` (lokal geschrieben + SHA-256 gelesen) ≠ `DRIVE_SYNC_UNVERIFIED` (Cloud-Upload ungeprüft)
≠ `REGISTRATION_PENDING` ≠ Review ≠ ID01-Freigabe. Das Dashboard ist eine Statusprojektion, kein Nachweis.

## Bewusst nicht in v0.1

Echte Bidirektionalität auf demselben Ordner, Schreib-Tools über MCP, Web-Fetch, Tunnel nach außen,
automatisches `git push` von WORK und automatische Skill-Aktivierung. Begründung: Review G01–G06.

## Systemcheck (nur lesend, jedes Gerät)

`Test-NexusSystem.cmd [DEV-ID]` (Doppelklick) oder `Test-NexusSystem.ps1 -Device DEV-LEGION-LT [-DeepLocal] [-PublishToDrive]`.
Kern ist `nexus_syscheck.py` (nur Standardbibliothek).

- S01–S11: System, Ollama-Umgebung (Soll/Ist), GPU, Ollama-Modelle und CPU-Offload, Ports, AnythingLLM, MCP-Gateway
  (401 ohne Token), Control Tower, Drive/OneDrive/Runtime, Werkzeuge, Aufgabe `NEXUS-LocalStack`.
- S12–S14 (Referenzstand): Digest, Quantisierung, Template- und Lizenz-Hash je Modell; Versionen von Open WebUI, LM Studio,
  AnythingLLM und Docker; Konfigurations-Hash, Brückenregeln, installierter App-Commit und Repo-Commit.
- Secrets erscheinen nur als `SET`/`NOT_SET`. Report: `%LOCALAPPDATA%\NEXUS\local\reports\syscheck_*.json|.md|.sha256`.

`Setup-NexusModels.ps1 -NoPull` ist kein Inventarbefehl, weil es Umgebung, Varianten und Konfiguration ändert.

## Hardware-Abnahme

Einmalig `local_stack/windows/Test-NexusHardware.ps1` ausfuehren; Ergebnisse in `local_stack/MEASUREMENTS.md`.
