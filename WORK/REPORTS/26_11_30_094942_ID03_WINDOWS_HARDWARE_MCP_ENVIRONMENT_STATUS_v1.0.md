---
title: NEXUS Windows Desktop Hardware, MCP, Environment und Runtime – Statusbericht
role_id: ID03
runtime: ChatGPT Private / Connector-Ausführung
model_id: GPT-6
timestamp: 2026-11-30T08:49:42.124Z
timezone: Europe/Vienna
version: v1.0
status: EVIDENCE_REVIEW_COMPLETE__LIVE_WINDOWS_NOT_TESTED
work_order: ID01-20261130-WINDOWS-MCP-INVENTORY
scope: Desktop Windows PC; Hardware; Umgebungsvariablen; Windows Tasks; MCP-Prozesse; lokale SQLite
writeback: Google Drive WORK + GitHub nexus-platform
peer_review: NOT_TESTED
registration: PENDING
---
# STATUSBERICHT | NEXUS Windows Desktop & MCP-Umgebung


## TL;DR
Drive-Hardware-Rootfolder und Windows-/MCP-Implementierungsskripte in GitHub identifiziert. Tatsächliche Prozesse, Dienste, Ports, Environment-Werte und SQLite-Dateien des Desktop-PCs sind NICHT live geprüft. Keine Behauptung eines erfolgreichen lokalen MCP-Starts.


## 1. START_ACK / Zugriff
- Rolle: ID03, ChatGPT Private; Modellkennung: GPT-6.
- Google Drive: READ geprüft (AGBs, Manifest, Baseline, WORK und Hardware-Dokumente); WRITE für diesen Bericht separat zu bestätigen.
- GitHub: READ geprüft (Install-/Testskripte); WRITE für diesen Bericht separat zu bestätigen.
- Windows Desktop: NO_ACCESS / NOT_TESTED. Kein Remote-Process- oder Registry-Zugriff in diesem Lauf.
- Quellenstatus: gespeicherte Hardwaredaten und Repository-Code, nicht aktueller Live-Betriebsnachweis.


## 2. Hardware- und Pfadbefund
- Google Drive Hardware-Rootfolder: AI-SYSTEMDATEN-HARDWARE: https://drive.google.com/drive/folders/1f5Q-Hk6ONVULBCN3AuvQcQWAGwbFBqwX
- Hardware-Profil vom 19.11.2026: Intel Core i9; 32 GB RAM; NVIDIA RTX 3080, VRAM im Dokument 10 oder 12 GB (nicht aufgelöst): https://docs.google.com/document/d/1qC9ddcKvOV7c85SSiv4AaZNx5UXKKCmP/edit
- Archivierte Systeminformationen PC/Laptop: Windows 11 Home; die konkrete Zuordnung der Einzelangaben muss beim Live-Scan geprüft werden: https://drive.google.com/file/d/12xP1BDMsKCJQp_LSxjzPC_JTnEvb1V7b/view
- Dokumentierte Pfade: C:\Users\julia\Desktop; G:\Meine Ablage\_developement\LLM-LOCAL-SSOT\WORK. Beleg Desktop-Batch-Inventar: https://drive.google.com/file/d/18CLTSDGvoUE5P_exooK5Fef13uRnl6zc/view
- Alle Pfade sind gespeicherte Referenzen; derzeitige Existenz und Mountstatus: NOT_TESTED.


## 3. Dokumentierte Umgebungsvariablen
| Name | Dokumentierte Funktion | Live-Wert |
|---|---|---|
| NEXUS_WORK_ROOT | WORK-Pfad im Drive-Mount | NOT_TESTED |
| NEXUS_REPO_ROOT | lokales Repository | NOT_TESTED |
| NEXUS_MCP_WRITE | Schreibschalter; Beispielwert 0 | NOT_TESTED |
| NEXUS_GOVERNANCE_FILES_JSON | Governance-Dateizuweisungen | NOT_TESTED |
| LOCALAPPDATA | lokale Runtime-Basis | NOT_TESTED |
| APPDATA | Claude-Desktop-MCP-Client-Konfiguration | NOT_TESTED |
| OneDrive | optionaler lokaler Sync-Pfad | NOT_TESTED |


Quellen:
- https://github.com/julianzotter/nexus-platform/blob/main/mcp_bridge/install_mcp_bridge.ps1
- https://github.com/julianzotter/nexus-platform/blob/main/mcp_bridge/mcp.local.example.json


## 4. Windows Tasks, MCP-Prozesse, Endpunkte
| Gegenstand | Repository-Beleg / Soll-Konfiguration | Live |
|---|---|---|
| NEXUS-LocalStack | Scheduled Task mit Logon/Watchdog im Installer | NOT_TESTED |
| AutoSync | Scheduled Task bei Logon + täglich im Installer | NOT_TESTED |
| MCP HTTP | Testskript adressiert 127.0.0.1:8766/mcp | NOT_TESTED |
| Control Tower | Testskript adressiert 127.0.0.1:8770/healthz und /api/status | NOT_TESTED |
| Ollama | Testskript adressiert 127.0.0.1:11434/api/ps | NOT_TESTED |
| Runtime | %LOCALAPPDATA%\NEXUS\local | NOT_TESTED |
| SQLite-SSOT | keine aktuell laufende Instanz oder Dateipfad belegt | NOT_TESTED |


Quellen:
- https://github.com/julianzotter/nexus-platform/blob/main/local_stack/windows/Install-NexusLocal.ps1
- https://github.com/julianzotter/nexus-platform/blob/main/local_stack/windows/Test-NexusLocal.ps1
- https://github.com/julianzotter/nexus-platform/blob/main/orchestrator/install_autosync.ps1


## 5. Risikobewertung und nächste True-Runs
1. P0: Desktop READ-ONLY Inventur ausführen: Get-ScheduledTask, Get-CimInstance Win32_Service, Win32_Process, Get-NetTCPConnection; Werte für NEXUS_* nur ohne Secrets erfassen; Ergebnisse mit Host-ID, Timestamp, PID, Ports, Hash und Quellenpfad.
2. P0: Prüfen, ob der bestehende NEXUS-LocalStack die Control-Panel-Anforderungen bereits abdeckt; keine neue MCP-Bridge und keinen zweiten Autostart installieren, solange nicht ausgeschlossen ist, dass sie redundant wären.
3. P0: Lokale SQLite-Dateien, aktive Writer, Schema-Versionen, WAL-Status und Windows-Mounts verifizieren; anschließend unabhängiger Review und append-only Registry-/Report-Log-Nachtrag.


## 6. Governance
AGBs v007.2: https://drive.google.com/file/d/10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg/view
Manifest: https://drive.google.com/file/d/1POfiQCWHDU_7iVMj_A2X3mxNvEjR5Lvn/view
Baseline: https://drive.google.com/file/d/1CdwNHr6i8lMG3k8A939kiznLMw8q7J69/view
WORK: https://drive.google.com/drive/folders/1HEcfQaf0JlsMPKXlDOz-z6yrVL72ifgP


Keine Dateien gelöscht, keine E-Mails versandt, keine Windows-Dienste verändert. Bericht ist eine Bestands-/Quellenprüfung, keine lokale E2E-Abnahme.