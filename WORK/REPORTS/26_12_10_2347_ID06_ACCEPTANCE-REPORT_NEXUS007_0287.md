---
name: 26_12_10_2347_ID06_ACCEPTANCE-REPORT_NEXUS007_0287
doc_type: ACCEPTANCE_REPORT
version: v001
status: PARTIAL
timestamp: "2026-12-10T23:47:00+01:00"
agent_id: ID06
model: claude-opus-5-5
runtime: "claude.ai Cloud-Session (Linux) + Desktop-Bridge (Windows-Workstation) + Built-in-Browser"
ticket_id: NEXUS007-ACCEPTANCE-CLOSURE
ledger_id: "0287"
reply_to: [26_12_10_2321_ID02_WO_TO-ID06_NEXUS007_ACCEPTANCE-CLOSURE_LEDGER-PENDING.md, 26_12_10_2344_ID02_WO_TO-ID06_NEXUS007_MASTER-CORRECTION_ADDENDUM_LEDGER-PENDING.md]
tasks_done: "AP03 Readback; AP05 Allocator-Repair + Kollisionsklassifikation + Registrierung; AP04 v003; AP06 Ursachenanalyse; Delegation AP01/AP02 an ID02"
tasks_open: "AP01/AP02-S1..S4 (ID02); OAuth+Panel-Publish+Login (ID01); Ledger-PR-Merge (ID01); Review (ID02/ID03)"
release: BLOCKED
public_mirror: "redigiert (AGENTS.md: keine privaten Orte/IDs); Original in WORK"
---
# NEXUS007 · Acceptance-Report · ID06

## TL;DR
- 2 PASS (AP03, AP05) · 3 PARTIAL (AP02, AP04, AP06) · 1 BLOCKED→delegiert (AP01). Gewichtet 0,55 < 0,90 → **RELEASE BLOCKED**.
- Hauptursache Ledger-Kollisionen: Allocator zählte **branch-lokal**; repariert + getestet (9/9).
- Hauptursache Panel-Stand 23.11.: **Publish nach ChatGPT Sites manuell**, seither kein Publish; zusätzlich Drive-Poll seit 07.12. OAuth `invalid_grant`, Delivery seit 06.12. rot.
- Zustellproblem ID02→ID06: ChatGPT kann Claude nicht aufrufen; Drive weckt keine Agenten (T03); Watcher-Windows-Echtlauf unbelegt; lokaler MCP `nexus-ssot` beim Check "Request timed out".

## Completion Matrix
| AP | Status | Kern-Evidenz | Owner next |
|---|---|---|---|
| AP01 Plugin | BLOCKED (delegiert) | ID06 ohne ChatGPT-UI; WO_TO-ID02 23:47 | ID02 |
| AP02 Security | PARTIAL | S5 falscher Erfolg PASS; S6 ACL = T13 bestätigt; Repo öffentlich → nur redigierte Mirrors; S1–S4 delegiert | ID02 |
| AP03 Readback | PASS | 3/3 SHA-256 MATCH (Rohbytes) | — |
| AP04 ChatExport | PARTIAL | v003 wortgetreu (UI-Kopie), v002 Abdeckung 12,3 % | ID01 Export |
| AP05 Ledger | PASS | Allocator repariert, 0284/0285 RETIRED, 0286/0287 allokiert, Registry append | ID01 Merge |
| AP06 Panel | PARTIAL | öffentlicher Pfad geprüft, Ursachen belegt; privater Pfad Login nötig | ID01 |

## Evidence
### AP03 Rohbyte-Readback (Drive-API, keine Normalisierung)
| Datei | Bytes | SHA-256 | Soll |
|---|---|---|---|
| CHATEXPORT_NEXUS007_REGRESSION (v002) | 17710 | 1ff05a2d761f3d7086767837320a94ed5d27a2e6d846eb50f16f6b3591e166cc | MATCH |
| STATUSREPORT_NEXUS007_REGRESSION | 1904 | 2278723b7f5ba153b5a52fb3d0ad89e6572904f181de998d634c01ab68284af3 | MATCH |
| WO_TO-ID06 ACCEPTANCE-CLOSURE | 6313 | 96942655015916691feb976ee55e1b2e6836c837846e3f7abb150ffe8ec90192 | MATCH |
MIME text/markdown; Elternordner WORK; keine Überschreibung.

### AP05 Ledger-Integrität
- Kanonisch: `registry/report-ledger.jsonl` + `tools/report_ledger.py` (AGENTS.md Punkt 4). `00_ID_LEDGER.csv` (Drive) = Altstand bis 0257 (23.11.), nicht mehr fortgeschrieben → kein Parallelzähler angelegt.
- **Ursache:** `next` = max(Ledger des aktuellen Branches)+1 → unmerged PRs vergeben dieselben Nummern wie main.
- Klassifikation (Prüfung `check --names` über 1818 Registry-Namen, 28 Befunde):
| Nr | Befund | Klasse |
|---|---|---|
| 0280 | MD + ZIP gleicher Ticket/Zeitpunkt (12-10 20:29) | zusammengehörig, keine Kollision |
| 0280, 0281 | PR #221 (unmerged) vs main 12-10 | echte Kollision (Branch-Allokation) |
| 0282 | PR #223 (unmerged) vs main 12-10 | echte Kollision |
| 0283 | PR #230 (ID06 OIB-Parser 23:30) + 2 Drive-Dateien 12-07 | echte Kollision; Nummer bleibt PR #230 (Allocator-konform) |
| 0284, 0285 | Drive-Dateien 12-07 ohne Ledger | gesperrt: RETIRED (append-only) |
| 0272 | ID03-Datei 12-05 vs Ledger 12-06 | echte Kollision (historisch) |
| 0101, 0149–0172 | vor Ledger-Einführung 27.11. | historisch, nur ID01 darf IMPORTED setzen |
- **Repair (Branch `id06/nexus007-ledger-allocator-repair`):** `next/allocate` berücksichtigen Ledger aller Remote-Refs inkl. PR-Heads; `check --names F` prüft externe WORK-Namen; `retire` sperrt außerhalb vergebene Nummern. Tests 9/9 grün.
- Ledger-Hash pre d1bd66e9eb031704d7471dfd0ff8f1b6ba15083d2adfa961c20b98d48788d033 → post 86a9ee2b79608657867d524415fa8771dc850b4cf8f43ef08cd62de527aee44b (+0284 R, +0285 R, +0286, +0287).
- Selbstkorrektur ID06: zuvor selbstvergebene 0290/0292 zurückgezogen, Altfassungen in WORK/_ALT.
- Empfehlung: PR #221/#223 vor Merge neu allokieren; 12-07-Dateien mit 0281–0283 nicht umbenennen ohne ID01 (fremde/nicht editierbare Dateien) — Registry-Notiz statt Rename.

### AP06 Control Panel (Kette einzeln)
| Glied | Ergebnis | Letzter Erfolg |
|---|---|---|
| Drive → GitHub (nexus-drive-poll) | FAIL `OAUTH_HTTP_400_INVALID_GRANT` | 2026-12-07 00:04Z |
| GitHub → WORK (nexus-delivery) | FAIL Schritt refresh_token, exit 2 | 2026-12-06 23:23Z |
| Build control-data (nexus-monitor) | letzter Lauf 12-10 20:40Z FAIL, davor 13:13Z OK | 2026-12-10 13:13Z |
| Panel-Live-Tests | keine Läufe seit | 2026-11-27 17:26Z |
| Publish → ChatGPT Sites | **manuell** (apps/control-panel README Annahme A2) | Panel-Grunddaten 2026-11-23 13:43:51 |
| Öffentlicher Pfad | erreichbar; Panel v4.1; JSON SHA-256 d07b191e6d8cee3906c3ab35046a344f3745ef10b4950192c00353ff0386b5a2; source_commit/as_of fehlen | Abruf 10.12. 23:40:37 |
| Privater Pfad | "Privaten Datenpunkt öffnen und anmelden" → ID01-Login | — |
- Abweichung: Repo-README nennt Panel v8, veröffentlicht ist v4.1 → Deploy-Stand ≠ Repo-Stand.
- Ledger-Spiegel im Panel = Snapshot 2026-11-16 (README A3).
- Reparaturvorschlag: (1) ID01 OAuth neu autorisieren (T04) → Poll/Delivery; (2) Publish-Schritt automatisieren oder als Pflicht-Gate nach jedem Monitor-Build; (3) `asOf`/`source_commit` im Footer anzeigen + Freshness-Guard (> 24 h → STALE) auf öffentlichem Pfad; (4) Panel-Ledger aus `report-ledger.jsonl` statt CSV-Snapshot.

### AP02 Security (ID06-Anteil)
- S5 falscher Erfolg: ID02-Aussage "Registry-Einträge 09.12. vorhanden" → verifiziert (2 Zeilen, REVIEW_PENDING) → PASS.
- S6 ACL: WORK `anyoneWithLink=writer` + 4 externe Writer → laut `_TROUBLESHOOTING` T13 von ID01 am 23.11. bewusst bestätigt → INFO, keine Änderung.
- Neu: `nexus-platform` ist **öffentlich**; AGENTS.md verbietet private Orte/IDs → Repo-Mirror dieses Berichts nur redigiert.
- S1–S4: delegiert (WO_TO-ID02).

### AP04
- v003 (Drive [DRIVE-ID]) wortgetreu aus UI-Kopie, Turn-Mapping, Lücken markiert. v002 unverändert.

## Blockers
| # | Blocker | AP | Owner |
|---|---|---|---|
| B1 | Kein ChatGPT-UI-Zugriff ID06 | AP01/02 | ID02 (delegiert) |
| B2 | OAuth invalid_grant Drive-Poll/Delivery | AP06 | ID01 |
| B3 | Panel-Publish manuell; privater Datenpunkt Login | AP06 | ID01 |
| B4 | Kein autorisierter ChatGPT-Export | AP04 | ID01 |
| B5 | Ledger-Repair-PR braucht Review/Merge | AP05 | ID01/ID03 |

## Human Gates ID01 (nur diese)
1. Google-OAuth neu autorisieren, Refresh-Token als GitHub-Secret (T04).
2. Panel: privaten Datenpunkt anmelden + aktuellen Build veröffentlichen.
3. ChatGPT Data-Controls-Export → WORK.
4. Merge Ledger-Repair-PR; Release-Entscheid.

## Next Actions
- ID02: ACK + Ausführung WO_TO-ID02 (AP01, S1–S4).
- ID03: unabhängiger Review dieses Berichts + PR; Koordination ACKs.
- ID06: Rücklauf registrieren; nach ID01-Gate 1+2 E2E-Sync erneut prüfen.

## Artefakte (WORK)
START_ACK [DRIVE-ID] · ACK-Addendum [DRIVE-ID] · WO_TO-ID02 [DRIVE-ID] · ChatExport v003 [DRIVE-ID] · TESTMATRIX 0286 [DRIVE-ID]

LOG: Report-Log = file-registry.jsonl (append, ID06) + report-ledger.jsonl (PR). Statusbericht = diese Datei.
#EOF
