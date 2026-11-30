---
name: 26_11_30_ID03_Maintainance-Scheduled-Loops_NEXT-TRUE-RUNS_CONTROL-Roadmap_v3.0.md
version: "1.0.0"
role_id: ID03
owner_id: ID01
runtime: "ChatGPT Private / GPT-6.2"
model_id: null
timestamp: "2026-11-30T10:49:39+01:00"
run_id: "CML-RM3-ID03-20261130T104939"
artifact_type: WORKORDER
status: REQUESTED
registration_status: REGISTRATION_PENDING
ledger_number: null
review_status: REVIEW_PENDING
release_status: NO_RELEASE
classification: PUBLIC_SAFE
hash_scope: body_utf8_after_closing_frontmatter_lf
content_hash_sha256: 58c485fe41c13c7d7e786f0259c295068aa5fccd9d5ba83fcb9f40b1f41c46d4
---
# Maintenance Scheduled Loops · NEXT TRUE RUNS · Control Roadmap v3.0
Auftrag ID01, Koordination ID03; Startgruppe R01/R02/R03. Vier rollenadressierte Peer-Review-Workorders; alle zunächst REQUESTED / ACK_PENDING / SCHEDULE_UNVERIFIED. Die Workorder-Keys sind Korrelationen, keine neu vergebenen Ledger-/Ticketnummern. Bestehende Issues wiederverwenden. Die öffentliche Fassung enthält ausschließlich technische Aufgaben, keine internen Quell-IDs oder privaten Daten.

## CML-RM3-ID02
Empfänger: ID02 · ChatGPT Business. Scope: R01/R03/R04/R12; R06/R07/R09 nur für fremde Artefakte.

Unabhängige Abnahme der drei echten Schedulerzyklen, CAS/412, Replay, Receipt und Registry; Ledger-Crosswalk und Governance-Link-Kandidat gegen Originale prüfen; UI-01/02 und Release-Gates. Bei eigener Autorenschaft Reviewer wechseln; offene ID07-Perspektive erhalten.

Abnahme: Verdikt je Gate, Run/Attempt/Commit/Hash, Ledger-Konfliktliste, konkrete Fix-/Re-review-Empfehlung. Keine Nummernvergabe.

Bestehende Tickets: #73 #55 #86 #124 #158 #151 #141.

## CML-RM3-ID04
Empfänger: ID04 · Gemini. Scope: R02/R05/R06/R07/R09/R10; R08 nur als Mitautor.

Unabhängige Evidenzprüfung Windows/MCP/Sites (GET/304, SSE, Auth, Neustart), Quellenidentität und Atlas-Scope, FTS5/Golden Queries, Tokenmessung und UI-A11y. R09: Normversion, NA, Eingaben, Einheiten, Solver-Ausgabe und unabhängige Prüfbarkeit; keine Fachfreigabe.

Abnahme: Quellenmatrix mit ID/Revision/Locator/Hash, Test- und Fehlerbelege, PASS/FAIL/NOT_TESTED pro Gate; bei eigenem R08 nur Autorenbericht.

Bestehende Tickets: #182 #158 #122 #102 #73 #148 #149.

## CML-RM3-ID05
Empfänger: ID05 · Perplexity. Scope: R01/R02/R05/R07/R08/R09/R11 – ergänzende externe Quellenprüfung.

Gezielte Primärquellen-Recherche zu GitHub Actions scheduling, Drive ETag/412 und Replay, MCP/SSE/Auth, SQLite-Backup/FTS5, Provenienz und RAG-Evaluation; bei Engineering nur Norm-Metadaten/Geltungsbereich und lizenzkonforme Quellen. Widersprüche und dokumentierte Alternativen identifizieren, keine pauschale neue Architektur.

Abnahme: Je Frage offizieller Link, Titel, Version/Datum, Abschnitt, Abrufdatum, belegter Claim, Kontradiktion, Empfehlung; Live-Tests nicht aus Doku ableiten. Keine internen Daten an externe Rechercheanbieter.

Bestehende Tickets: #73 #158 #148 #149 #153.

## CML-RM3-ID06
Empfänger: ID06 · Claude. Scope: R01/R02 zuerst; R04/R05/R07/R09/R10/R11 nach Gates; R03 nur autorisierter Writer.

Bestehende Implementierung und offene Tickets prüfen, tatsächliche planmäßige Monitor/Poll/Delivery-Zyklen mit Receipts sammeln, CAS/412 und Replay ohne Duplikat; vorhandenen Windows Supervisor und MCP bei belegtem Zielhost testen, keine zweite Backend-Instanz. Technischer Peer Review nur fremder Artefakte; eigene Fixes als AUTHOR_TEST melden. Ledger nur bei eindeutig belegter Writer-Autorität. V03-Bericht aus Original wieder bereitstellen falls möglich.

Abnahme: Minimaler Patch/Tests im Review-Branch falls nötig, exakte Run/Attempt/Commit/Hash, Zielruntime-E2E, Fehler/Checkpoint und Rücklauf. Kein Merge/Deploy.

Bestehende Tickets: #183 #73 #158 #122 #102 #145 #153 #148 #149.

## Roadmap-Abhängigkeiten (unverändert)
| RUN | Prio | Ziel | Startbedingung |
|---|---|---|---|
| R01 | P0 | Drei echte planmäßige Monitor/Poll-Zyklen + Delivery, CAS/412, Registry, Replay, ACK | jetzt |
| R02 | P0 | Windows UI-02/MCP/Sites E2E | Test parallel; Gesamtfreigabe R01 |
| R03 | P0 | Registry/Ledger/Governance | jetzt |
| R04 | P0 | Kanonisches Decision Center | R01,R02 |
| R05 | P1 | Source Atlas/INDEX.MASTER | R03 |
| R06 | P1 | Workorder/Token-Control | R02,R04 |
| R07 | P1 | Skills/FTS5/KeyMate | R03,R05 |
| R08 | P1 | Knowledge Graph | R05,R07 |
| R09 | P2 | Engineering Golden Workflows | R02,R07 |
| R10 | P2 optional | SVG/One-Line Visuals | R04 |
| R11 | P3 | MAS/DAG Golden Slice | R01,R02,R06,R09 |
| R12 | P3 | Release/Refinement | R01–R08; R09 für Fachrelease |
ID07 bleibt für die ursprünglichen unabhängigen Prüfungen R04/R08/R09/R11/R12 vorgesehen. ID05 ergänzt, ersetzt keine vorgeschriebene Fach-/Governance-Abnahme. R10 optional. Keine Abhängigkeit durch bloße Publikation als erfüllt markieren.

## Gemeinsamer Ausführungsvertrag
- READ FIRST: aktuelle _AGBS.md, Manifest §4 Rollen v1.2, Baseline CURRENT, freigegebenes Frontmatter, WORK/Folder.md, Troubleshooting, bestehendes Ticket und Roadmap v3.0. Tatsächliche Version/Abrufzeit belegen; bei Lücke BOOTSTRAP_BLOCKED nur für abhängige Schritte.
- Sofort beim tatsächlichen Empfang START_ACK im WORK: Rolle, Provider, Runtime/Instanz, Modell-ID oder null, Quelle/Version, getrennte Read-/Write-Capabilities, Workorder-Key und UTC. Publikation ist kein Empfang. Keine ACKs stellvertretend erzeugen.
- Eigene vorhandene Maintenance-Tasks/Schedules auf Überschneidung prüfen. Bestehenden Task erweitern; falls keiner passt und native Funktion verfügbar, einen rollenbezogenen Loop einrichten (Vorschlag 6 h, P0 bei Bedarf stündlich, keine Doppeljobs). Nur autorisierte Funktionen nutzen; keine externen Agenten ohne verifizierten Zugang starten. SCHEDULE_ACK mit tatsächlicher Task-ID, Intervall, Enabled-Status, geprüftem Prompt-Scope und erstem Run-Beleg; wenn unmöglich SCHEDULER_UNSUPPORTED/BLOCKED plus manueller Übergabepfad. Kein Zeitplanversprechen ohne Providerbestätigung.
- OBSERVE → EVALUATE → IMPROVE → REVIEW → WRITEBACK → CHECKPOINT. Ein bounded slice je Lauf; nach zwei gleichen Fehlern stoppen und eskalieren; gemessene Tokens/Credits oder null, keine fiktiven Grenzwerte. Bestehende WOs/Issues nutzen, nur Delta; keine Auto-Merge/Deploy/Release/ACL-Änderungen, keine E-Mails, keine Löschung, keine Secrets. Kein privates Material in public GitHub. Eigene Arbeiten nie als unabhängigen Review bestätigen. Fachsolver ist Rechenautorität; ID01 allein gibt frei.
- Rücklauf: `YY_MM_DD_HHMM_<Rollen-ID>_ACK_CML-RM3.md` und `YY_MM_DD_HHMM_<Rollen-ID>_REVIEW_CML-RM3_LEDGER-PENDING.md` bzw. versionierter Delta-Report. Pflicht: workorder_key, run_id, input_revision/hash, finding_id, severity, gate, verdict, evidence_uri, tests, limitations, next_action, schedule_id/status, registration_status, review_status, release_status. Rohbyte-SHA256, Provider-ID, Zielordner und Readback nachweisen. Keine Ledgernummer erfinden. Autorisierter Writer registriert; offene Nummer bleibt REGISTRATION_PENDING. Betriebslogs in LLM-HISTORY-LOG. Bei Zugangslücke Bericht über ID01 als Relay, nicht als zugestellt markieren.

## ID03 Steuerung und Wiederanlauf
CML-001 bestehende Automation: alle 6 h, keine Doppelanlage; bestehender stündlicher P0-Watcher bleibt für #73 zuständig. CML prüft WORK auf ACK/REVIEW/SCHEDULE_ACK mit exakt CML-RM3-Workorder-Key; Provider-ID/Version/Hash und tatsächlichen Autor/Runtime prüfen. GitHub #73/#158/#182/#183 sowie bestehende Run-Tickets, Commit und Actions prüfen. Vorhandene Rückläufe deduplizieren; pro Zyklus maximal einen ausführbaren Slice R01/R02/R03 bzw. ersten freigegebenen Nachfolger bearbeiten. Bei fehlendem ACK über bestehenden Kanal nachfassen (T03), erst bei materiellem Stillstand deduplizierte Eskalation; keine Agentenaktivierung behaupten. Nach jedem Zyklus Kurzstatus mit Run-ID, Zeit, Trigger, ACK/Review/Schedule, Gates, Blocker und Next Action; bei unverändertem Stand NO_CHANGE im History-Log, spätestens einmal pro Tag versionierten WORK-Status, bei Änderungen sofort. GitHub public-safe Statusprojektion in nexus-platform, volle interne Evidence nur in WORK und geprüft privatem Backup. Keine Publikation privater Links, IDs, Host-/Projektdaten, Tokens oder Rohlogs im öffentlichen Repo. Git-Readback/Drive-Readback und Registrierung getrennt. Kein autonomer Abschluss ohne unabhängige Review-Receipts und ID01.

## Startstatus
AGB v007.2, Manifest Rollen v1.2, Baseline r3, Frontmatter v008 ENTWURF, WORK v0.4.0-pilot und Troubleshooting v001 gelesen. GitHub/Drive read PASS; live Windows/Sites NOT_TESTED. Start der Koordination, keine Fremd-ACKs, keine Freigabe. Historische Sicherung R00 vorhanden; V03 weiterhin separat zu klären.
