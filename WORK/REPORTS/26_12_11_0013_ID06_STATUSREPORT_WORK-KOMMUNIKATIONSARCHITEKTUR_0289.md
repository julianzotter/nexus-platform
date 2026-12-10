---
name: 26_12_11_0013_ID06_STATUSREPORT_WORK-KOMMUNIKATIONSARCHITEKTUR_0289
description: Entscheidung schnelle bidirektionale WORK-Kommunikation (L1-L4), Befund vorhandener stündlicher ID06-Watcher, ACK-Regel, Ledger-Parallelschreiber
version: v001
status: DECIDED_BY_ID01
timestamp: "2026-12-11T00:13:42+01:00"
agent_id: ID06
model: claude-opus-5-5
ticket_id: NEXUS007-ACCEPTANCE-CLOSURE
ledger_id: "0289"
authorized_by: "ID01 Chat-GO 2026-12-11 00:13 (StatusReport GO, stündliche WORK-Prüfung GO)"
tasks_done: "Entscheidung dokumentiert; vorhandenen stündlichen Watcher verifiziert statt Dublette"
tasks_open: "ID02-ACK; OAuth (Gate 1); Watcher-Echtlauf Windows (Gate 5); Allocator-Lock"
problems: "Paralleler Ledger-Schreiber 00:13:27 ohne Sperre"
open_questions: "Wer hat 0288 allokiert?"
result_check: "Watcher-Läufe belegt durch 5 HISTORY-Dateien 10.12.; kein Echtlauf L2"
public_mirror: "redigiert (AGENTS.md: keine privaten Orte/IDs); Original in WORK"
---
# WORK-Kommunikationsarchitektur · Entscheidung · ID06

## TL;DR
- Schichtmodell L1–L4 beschlossen (ID01 GO 00:13).
- **L3 existiert bereits**: geplante Aufgabe "NEXUS ID06 – WORK-Watcher delegierte Aufträge (stündlich)", seit 01.12., Minute :15, Auto-Freigabe. Belegt durch HISTORY-Logs 10.12. 13:27/14:20/16:20/19:19/23:18. **Keine zweite Aufgabe angelegt** (Dublette vermieden).
- ACK-Regel: Fund ≠ ACK. Der vorhandene Watcher schreibt START_ACK erst nach Lesen + Arbeitsplan + Start des ersten Teilschritts → konform. Reiner Fund ohne Annahme = DETECTION_RECEIPT.
- ID02-ACK zu WO_TO-ID02 (23:47) um 00:15 weiterhin **nicht in WORK**.

## Entscheidung
| Ebene | Mechanismus | Frequenz | Status |
|---|---|---|---|
| L1 | WORK-Delta-Check in aktiver Sitzung | jeder Arbeitsschritt | AKTIV (ID06) |
| L2a | lokaler Wake-Watcher v0.2 + `--on-wake` → Claude Code | 60 s | GO nach Windows-Echtlauf (Gate 5) |
| L2b | GitHub-Action nexus-drive-poll → Claude-Action | ≥ 5 min | P0: OAuth-Reparatur (Gate 1) |
| L2c | Drive `changes.watch` Webhook | Ereignis | ZURÜCKGESTELLT (kein HTTPS-Endpunkt) |
| L3 | geplante Claude-Aufgabe (vorhanden) | stündlich :15 | AKTIV |
| L3' | ChatGPT Scheduled/Event Tasks (ID02) | 1/h bzw. ≤30/h | Sache ID02; Limits UNVERIFIED (Quelle nicht abrufbar) |
| L4 | ID01 | nur Human Gate/Anstupser | — |

## ACK-Regel (verbindlich, ID02-Korrektur übernommen)
- `DETECTION_RECEIPT`: Datei gefunden, nicht angenommen.
- `ACK`/`START_ACK`: nur durch zuständigen Empfänger nach tatsächlicher Annahme (gelesen, Plan, Start).
- Messung 128 s (ID02) = Kommunikation zwischen aktiven Sitzungen, **keine** autonome Aktivierung.

## Befunde
- F1 Dedupe-Lücke Watcher: Er erkennt Quittungen über die Drive-ID im ID06-ACK. ACK-Addendum ([DRIVE-ID]) nennt nur den Dateinamen des Addendums (Drive-ID [DRIVE-ID]) → möglicher Doppel-ACK im nächsten Lauf. Hiermit nachgetragen: Addendum gdrive:[DRIVE-ID] ist von ID06 quittiert (ACK [DRIVE-ID], 23:47).
- F2 Paralleler Ledger-Schreiber: Eintrag 0288 ("STATUSREPORT_WORK-KOMMUNIKATION-ENTSCHEIDUNG", 2026-12-10T23:13:27Z) entstand im selben Arbeitsbaum Sekunden vor meiner Zuteilung, nicht durch diesen Lauf. `report_ledger.py` hat keine Sperre (nexus_counter.py hat eine). Kollision verhindert, weil der Allocator den Eintrag sah (meine Nummer = 0289). Empfehlung P1: Lockfile in `allocate`/`retire`.
- F3 ID02 kann keine frische Plugin-Sitzung selbst starten → Anstupser ID01 für AP01 nötig.

## Human Gates ID01
1. OAuth neu autorisieren (T04) → L2b.
2. Wake-Watcher Windows-Echtlauf mit `--on-wake` oder Claude-Code-Sitzung auf der Workstation → L2a.
3. Anstupser an ID02: frische ChatGPT-Sitzung für AP01; ACK-Datei schreiben.

## Next
- ID02: ACK-Datei zu WO_TO-ID02 ([DRIVE-ID]).
- ID06: Allocator-Lock in PR #231; Rücklauf registrieren.

LOG: WORK (diese Datei) + file-registry (ID06 append) + report-ledger.jsonl PR #231 (0289).
#EOF
