---
title: "AnythingLLM / NEXUS: öffentlicher Architekturentwurf"
version: "0.1.1"
role_id: ID03
created_at: "2026-12-07T11:26:39+01:00"
status: REVIEW_SNAPSHOT_NOT_DEPLOYED
registration_status: REGISTRATION_PENDING
source_commit: d2544123da413d9676df77bf7c72f2ac3457eb49
target_runtime_execution: NOT_RUN
---

# Drei Ziele

| Ziel | Nutzen | Abnahme |
|---|---|---|
| MG1: gebundener Wissensstand | Aussagen auf konkrete Quellenrevisionen zurückführen; kleinen auftragsbezogenen Kontext bilden | Quellenidentität, Hash, Fundstelle und tatsächlich freigegebene Revision stimmen; Widersprüche bleiben sichtbar |
| MG2: nachgewiesene Verbindung | Bestehende Quellen-API, MCP-Werkzeuge und lokale Modelle in einem Auftrag verwenden | Tatsächliche API- und MCP-Antworten, Ergebnis-Readback und echte Empfängerquittung |
| MG3: messbare Verbesserung | Beobachtete Fehler durch kleine überprüfte Änderungen beheben | Gleiche Referenzfälle, betroffene Negativtests, unabhängiger Review und unveränderliche Laufprotokolle |

# Öffentliche Primärbefunde

Am fixierten Repositorystand existiert ein [lokaler MCP-Gateway](https://github.com/julianzotter/nexus-platform/blob/d2544123da413d9676df77bf7c72f2ac3457eb49/local_stack/nexus_local/mcp_gateway.py). Seine Codepräsenz belegt keinen erfolgreichen Zielgeräteaufruf. [AnythingLLM Desktop](https://docs.anythingllm.com/mcp-compatibility/desktop) konsumiert MCP-Tools; daraus folgt kein AnythingLLM-MCP-Server für externe Chatclients. Die [Developer API](https://docs.anythingllm.com/features/api) ist ein eigener Integrationsweg.

Im bestehenden [evaluate.py](https://github.com/julianzotter/nexus-platform/blob/d2544123da413d9676df77bf7c72f2ac3457eb49/orchestrator/nexus_orch/evaluate.py) baut `build_pack` das Promptpaket ohne Tokenbudgetprüfung; der modell- und tagesbezogene Dateiname kann bei wiederholter Auswertung überschrieben werden. [core.py](https://github.com/julianzotter/nexus-platform/blob/d2544123da413d9676df77bf7c72f2ac3457eb49/orchestrator/nexus_orch/core.py) erfasst nur einen begrenzten Auditrecord und bewertet Council-Konsens über normalisierte Textgleichheit. Daraus ergeben sich gezielte Kandidaten für spätere Codeänderungen; dieses Dokument ändert keinen Produktcode.

# Prüffähiger Ablauf

1. Quellen als Originalbytes erfassen; Provideridentität, Revision und Fundstelle binden. Verlaufshinweise bleiben von technischen Primärbelegen getrennt.
2. Read-only-Preflight nur auf dem gewählten Pilot-Host durchführen. Modelle, Limits, Listener und Capabilities an dessen `host_id` binden.
3. Bestehende Orchestratorverträge um Budgetkontrolle, eindeutige Runpfade sowie Quellen-/Konfigurations-/Outputhashes ergänzen. Unbekannte Limits blockieren ausschließlich den benötigten Modellaufruf.
4. Quellen-API und MCP-Toolaufruf getrennt prüfen; danach zu einer realen Auftragserledigung verbinden. HTTP 200, erzeugtes Tool-JSON und veröffentlichte Aufträge reichen allein nicht als Erfolg.
5. Referenzfälle ausführen; einen Fehler isolieren, eine kleine Änderung vornehmen, dieselben Tests wiederholen. Nach maximal zwei erfolglosen Reparaturen Checkpoint und konkreten Blocker erzeugen.
6. Einhost-Ergebnis nach dessen Abnahme sofort sichern. Zusätzliche Geräte anschließend separat abnehmen; ihr Ausfall blockiert weder Einhostpilot noch dessen Writeback.

Das Promptmodell umfasst sechs begrenzte Stufen: Auftrag normalisieren, Quellen binden, Kontext verdichten, nächste erlaubte Operation wählen, Ergebnis gegen feste Referenz prüfen, minimale Verbesserung vorschlagen. Deterministische Prüfungen liegen in Code. Temperature 0 ist keine Zusicherung bitgleicher Modellantworten.

# Verifikation und Grenzen

Die vorgeschlagenen Abnahmefälle umfassen Quellenidentität, tatsächliches Eingabeformat, idempotenten Import, Revisionen, bekannte und unbelegte Fragen, widersprüchliche Einheiten, MCP-Readback, getrennte Authentisierungs- und Pfadkontrollen, vertrauliches Routing, Budgetgrenzen, doppelte Zustellung, unveränderliche Berichte, falschen Modellkonsens, Checkpointbindung und gesonderte Mehrgeräteabnahme.

Fehlendes Token mit erlaubter Datei und gültiges Token mit unzulässiger Testdatei sind unabhängige Negativkontrollen. Eine vorher abgewiesene Anmeldung darf einen Defekt der Pfadprüfung nicht verdecken.

Diese öffentliche Projektion enthält nur Architekturentscheidungen und öffentliche Code-/Dokumentationsbezüge. Sie ist kein vollständiges internes Evidenzpaket, kein Test der Nutzerinstallation, kein Watcher-Nachweis und keine Produktionsfreigabe. Der nächste technische Schritt ist der tatsächliche Preflight eines verfügbaren Pilot-Hosts.
