---
title: NEXUS Dual Windows Read-only Refresh Agent – Implementation Pilot
role_id: ID03
runtime: ChatGPT Private
model_id: GPT-6
timestamp: 2026-11-30T09:55:00+01:00
version: v0.1
status: IMPLEMENTATION_PILOT_CODE_COMMITTED
work_order: ID01-20261130-DUAL-WINDOWS-READONLY-AGENTS
review: NOT_TESTED
windows_installation: NOT_TESTED
registry_registration: PENDING
---
# NEXUS Windows Dual-Agent – Implementierungsstatus


## TL;DR
Auftrag ID01: Unabhängige lokale Read-only-Agenten für Laptop und Desktop mit gemeinsamer Cloud-SSOT. Erster codebasierter Pilot ist im Repository implementiert. Keine Installation auf Windows-Geräten und keine Live-E2E-Abnahme erfolgt.


## Bestand / Reuse
- Existing LocalStack: https://github.com/julianzotter/nexus-platform/blob/main/local_stack/windows/Install-NexusLocal.ps1
- Existing supervisor: https://github.com/julianzotter/nexus-platform/blob/main/local_stack/nexus_local/supervisor.py
- Existing MCP: https://github.com/julianzotter/nexus-platform/blob/main/local_stack/nexus_local/mcp_gateway.py
- Bestehenden Supervisor und MCP nicht ersetzen; Autostart-Integration erst nach Prüfung auf Doppelstarts.


## Neu angelegte Artefakte
- local_stack/inventory/read_only_refresh.py — Python stdlib, Read-only-Metadateninventur, lokale SQLite-Tabellen sources/items/runs, WAL und Busy-Timeout, pro Rechner getrennte DB.
- local_stack/inventory/Start-NexusInventory.ps1 — manueller PowerShell-Launcher; KEIN automatischer Scheduled-Task-Installer.
- local_stack/inventory/refresh.example.json — Beispiel für G:-WORK, MCP-ACCESS-TOOLS und lokales Repository.
- local_stack/inventory/README.md — Grenzen und Pilot-Anleitung.
- Repository: https://github.com/julianzotter/nexus-platform/tree/main/local_stack/inventory


## Sicherheits- und Integritätsgrenzen
- Keine Source-Dateien ändern; keine Credentials sammeln; keine Cloud-Schreibzugriffe.
- SQLite unter %LOCALAPPDATA% statt im Drive-Mount.
- Einzigartige hostbezogene Run-IDs, Transaktionen; Partial-Scan entfernt keine ungeprüften Einträge.
- Noch kein Multi-Process-Single-Instance-Lock, keine MCP-Discovery, kein OAuth-Refresh, keine Drive-Changes-API.
- Kein Windows-Autostart aktiviert, kein Dienst gestartet, keine Tests auf Benutzergeräten durchgeführt.
- Keine unabhängige Peer-Review-Bestätigung.


## Nächste True-Runs
1. P0 Windows-Live-Inventur auf beiden Geräten, vorhandene Tasks/Prozesse/Ports prüfen und Quellenpfade validieren.
2. P0 Tests mit Temp-Verzeichnissen: Erstscan, Delta, fehlender Mount, Partial-Scan, Doppelstart und DB-Lock; danach unabhängiger Peer Review.
3. P1 Einbindung in vorhandenen NEXUS-LocalStack-Supervisor und Control Panel; Autostart mit ID01-Freigabe aktivieren.


## Governance
- https://drive.google.com/file/d/10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg/view
- https://drive.google.com/file/d/1POfiQCWHDU_7iVMj_A2X3mxNvEjR5Lvn/view
- https://drive.google.com/file/d/1CdwNHr6i8lMG3k8A939kiznLMw8q7J69/view
- WORK https://drive.google.com/drive/folders/1HEcfQaf0JlsMPKXlDOz-z6yrVL72ifgP


STATUS: CODE_COMMITTED | DRIVE_REPORT_PENDING | WINDOWS_NOT_TESTED | PEER_REVIEW_PENDING