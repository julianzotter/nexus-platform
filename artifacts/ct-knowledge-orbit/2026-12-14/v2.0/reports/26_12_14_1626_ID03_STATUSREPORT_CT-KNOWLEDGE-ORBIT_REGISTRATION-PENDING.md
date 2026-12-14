---
title: NEXUS c’t Knowledge Orbit v2.0 – Ergebnis und Prüfgrenzen
version: 2.0.0
agent_id: ID03
runtime: ChatGPT Work cloud executor
model_family: GPT-6
model_id: null
created_at: '2026-12-14T16:26:00+01:00'
run_id: CT-KNOWLEDGE-ORBIT-20261214
ticket_id: null
registration_status: REGISTRATION_PENDING_ID06
status: DELIVERED_WITH_BROWSER_QA_OPEN
classification: PUBLIC_SAFE_STATUS_PROJECTION
---
# Ergebnis
Interaktiver eigenständiger HTML-Wrapper für den vorhandenen c’t-/NEXUS-Quellenbestand erstellt: 3D-Perspektiv-Orbit, UND-/Phrasen-/Ausschlusssuche, Themen-/Prioritäts-/Heft-/Werkzeug-/Usecase-Filter, Source Inspector, Original-IDs, Softlinks, lokale Leseliste und CSV-/JSON-/Graph-Export. Keine externen Laufzeitbibliotheken.

| Bestand | Nachweisbarer Umfang |
|---|---:|
| Indexeinträge | 1.462 |
| NEXUS-Fokus | 401 |
| Vorher kuratiert | 81 |
| Redaktionell P0 | 13 |
| Heftzugänge 2026 | 26 |
| Beobachtete eindeutige ct.de-Codes | 553 |

Drei vorhandene Orbit-/Atlas-Artefakte wurden bytegeprüft gelesen; Navigationsideen wiederverwendet, Zufallsbeispiele und unbewiesene Backend-Statusanzeigen ausgeschlossen. Fünf Datengrundlagen geladen; 16 zusätzliche Quellen/Wegweiser verlinkt. Historische Register sind Einstiegspunkte, nicht vollständig geladen. Zwei doppelte Katalogidentitäten mit Seitenkonflikten dokumentiert; zwölf Altindex-Kandidaten separat erhalten.

# Artefakte und Archivierung
- Private HTML-, ZIP-, JSON-, CSV-, README-, QA- und Prüfsummendateien im autorisierten bestehenden Quellenbereich abgelegt; alle sieben durch erneuten Byteabruf und SHA-256 abgeglichen.
- Private HTML: 26_12_14_ID03_NEXUS_CT_KNOWLEDGE_ORBIT_v2.0.html; SHA-256 6436379ee5fc7359faee9097b56b8e317e4433f05d47e4fc65b1c4470712fe94.
- GitHub: [öffentliche Review-/Backup-Fassung](https://github.com/julianzotter/nexus-platform/tree/770477c3fc4cafeb662de842f6e70b6af80369f2/artifacts/ct-knowledge-orbit/2026-12-14/v2.0), Commit 770477c3fc4cafeb662de842f6e70b6af80369f2, Branch id03/ct-knowledge-orbit-20261214-v2; 16 Dateien bytegleich zurückgelesen.
- Public-HTML SHA-256 69a996b562f09e44eea3ac16f2a6a0a4f04ffd845b6a9ba623c65f17e79c7260. Das ZIP enthält HTML, CSV, Gzip-JSON, Quellcode, Rebuild-Skript und QA.
- [Öffentliche Statusprojektion](https://github.com/julianzotter/nexus-platform/tree/770477c3fc4cafeb662de842f6e70b6af80369f2/artifacts/ct-knowledge-orbit/2026-12-14/v2.0/STATUSREPORT_PUBLIC.md) und [QA-Bericht](https://github.com/julianzotter/nexus-platform/tree/770477c3fc4cafeb662de842f6e70b6af80369f2/artifacts/ct-knowledge-orbit/2026-12-14/v2.0/QA_REPORT.md).
- Private Speicheradressen/Provider-IDs werden wegen der breiten Sichtbarkeit dieses Kommunikationsordners hier nicht wiederholt. Vollständige interne Referenzen stehen im privaten ARCHIVE_RECEIPT und im HTML-Source-Inspector.
- Verwendete bestehende Skills: ct-magazine-archiv-ssot (Identitäten/Evidenz/Index), nexus-source-reuse (Originalartefakte), Google Drive (Originalbytes/Readback), Sites (ausschließlich lokaler Workflow). Kein neuer Skill oder Plugin angelegt.

# Prüfungen
94/94 unabhängige Quellen-/Daten-/Such-/Export-/DOM-Double-Prüfungen PASS; zusätzlich 30/30 Orbit-Geometrie-/Interaktionstests PASS. Original-IDs als Strings erhalten; alle 67 Legacy-Artikel-IDs durchsuchbar. Gzip-Rebuild und ZIP-Readback byteidentisch. Öffentliche Fassung auf bekannte private IDs, Drive-/Docs-URLs und lokale Pfade geprüft.

NICHT GETESTET: echte Browser-/Pixel-/Mobil-/Canvasdarstellung; aktuelle URL-/Redirect-Erreichbarkeit; Abo-/Loginzugriff. Verwaltete Preview meldete „preview relay unavailable“. Kein alternativer Browserdienst gestartet. Kein gestarteter LLM, MCP-Server, Agent, RAG-/Vektordatenbank oder Engineering-Solver. P0 und Themenkanten sind redaktionell/abgeleitet, keine Freigabe.

# Governance / offen
_AGBS v007.4, Manifest v1.4, Baseline, WORK/Folder.md und Repo-Einstieg gelesen. Eigenständige aktuelle Root-FRONTMATTER-Fassung nicht kanonisch aufgelöst; Proposal nicht zur Autorität erhoben. Kontrollpanel-Livestatus NOT_TESTED. Rollen, Ledger, Originalquellen, Berechtigungen und produktive Konfiguration unverändert. Kein PR, Main-Merge oder Site-Deployment. REGISTRATION-PENDING: ID06; technische Produktivfreigabe nicht beantragt.

Incidental GitHub-Fehler: update_ref lieferte Internal error. Der überprüfte Commit wurde über create_branch erreichbar gemacht; keine Force-Aktualisierung. Der frühere leere Arbeitsbranch id03/ct-knowledge-orbit-20261214-1614 bleibt unverändert am Ausgangscommit. Ein vor dem finalen Hashcheck unvollständig transportiertes ZIP-Blob wurde nicht in den Commit aufgenommen; der referenzierte ZIP-Blob ist vollständig und bytegeprüft.

# Nächster sachlicher Prüfschritt
Lokale HTML-Datei durch ID01 im eigenen Browser öffnen und Navigation/Lesbarkeit/Downloads prüfen; bei Auffälligkeiten gezielten Befund zurückgeben. Externe Links bei Verwendung einzeln prüfen. Registry-Eintrag ausschließlich durch ID06.
#EOF
