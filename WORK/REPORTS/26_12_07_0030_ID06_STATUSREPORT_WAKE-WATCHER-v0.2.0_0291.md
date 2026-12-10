---
name: 26_12_07_0030_ID06_STATUSREPORT_WAKE-WATCHER-v0.2.0_0281
description: "ID06 Status: offene Punkte aus Analyse 0280 (01.12.) abgearbeitet – Weck-Waechter v0.2.0 auf work_ack_status umgestellt, Deployment vorbereitet, Ledger 0280/0281"
version: 1.0.0
status: ENTWURF
timestamp: "2026-12-07T00:30+01:00"
tasks_done: [IST-Stand WORK seit 01.12., Watcher v0.2.0 + 6 Tests, Draft-PR nexus-light#3, Install-Paket Drive SCRIPTS, v0.1.0 nach _ALT, Ledger 0280/0281]
tasks_open: [Windows-Echtlauf install.cmd (ID01), unabhaengiges Review PR#3, on-wake-Befehl fuer ID07, Merge nur durch ID01]
problems: ["ID07 seit 01.12. ohne Datei in WORK", "Geraete-Shell bindet G: nicht ein", "zwei _ALT-Ordner in WORK", "lokaler MCP nexus-ssot failed (timeout)"]
open_questions: ["E1 GO install.cmd?", "E2 on-wake fuer ID07: Harness oder API?", "E3 welcher _ALT ist kanonisch?", "E4 Reviewer fuer PR#3?"]
result_check: "pytest 578 passed / 2 skipped (nexus-light @620bbed); Launcher-Probe Linux PASS; Drive-Groessen-Readback PASS; Windows NICHT getestet"
ts_utc: "2026-12-06T23:30Z"
agent_id: ID06
executor: "claude-opus-5-5, claude.ai Cloud-Session, Drive-Connector, GitHub (nexus-platform, nexus-light)"
wo_id: "Chat-Auftrag ID01 2026-12-01 (Analyse 0280) + 2026-12-07 00:18 (Abarbeitung)"
agbs_gelesen: "v007.3 governance/current/_AGBS.md @d2544123 (§10); WORK/Folder.md gdrive:1nDjF78dq3l8PGpXsauzBz1bzHescDSwv"
ledger_nr: "0281"
persistence: WRITTEN_UNVERIFIED
---
# ID06 · Weck-Waechter v0.2.0 + Abarbeitung Analyse 0280

## TL;DR
- Der Weck-Waechter v0.1.0 vom 01.12. ist ersetzt. Er hatte eine eigene Konvention (`to:`-Frontmatter) und schrieb selbst „ACK“, was gegen _AGBS §10 verstößt.
- v0.2.0 nutzt nur `tools/work_ack_status.py` (ID06, 05.12.) und schreibt nie ACK, sondern nur ein Weck-Protokoll. Im Leerlauf liest er keinen Dateiinhalt und ruft kein LLM.
- Code: Draft-PR https://github.com/julianzotter/nexus-light/pull/3. Installation: Drive `SCRIPTS/NEXUS-WAKE-WATCHER`. Der Windows-Echtlauf fehlt (ID01).

## Delta zum 01.12. (laut Analyse 0280)
| Punkt | 01.12. | 07.12. | Beleg |
|---|---|---|---|
| ID07-Antwort in WORK | offen | keine Datei mit ID07/DEEPSEEK im Titel seit 01.12. | Drive-Suche 2026-12-06T23:19Z |
| Stündlicher Watcher | – | vorhanden: Claude-Zeitplan trig_01SBMTzsapHDnukRbFtdPQsT (01.12., :15) | gdrive:1N5zfLPabPDWgbqJL-IWmD7xWwjWnk2hS |
| ACK-Prüfung | – | vorhanden: work_ack_status.py, sha256 3861827e… (identisch mit Bericht 05.12.) | gdrive:1bsnBxDqPQ-nZ8NYAOtMdmQLtWt8_THE6 |
| Lokaler Minuten-Waechter | v0.1.0, eigene Konvention | v0.2.0, Reuse work_ack_status | nexus-light#3 |
| Ledger-ID Analyse | LEDGER-PENDING | 0280 | registry/report-ledger.jsonl |

## Artefakte
| Artefakt | Ort | SHA-256 |
|---|---|---|
| tools/work_wake_watcher.py v0.2.0 | nexus-light#3 @620bbede | 098b3b8551391f915103688115aaefe34c7e4fe8a264b09bb3a63b64f3b062b2 |
| tests/test_work_wake_watcher.py (6 Tests) | nexus-light#3 | 9fd22a7bb71912e8e4b8308019afa1f471978f98a7abc1292c41b7072b7d01e6 |
| NEXUS-WAKE-WATCHER_install.cmd | Drive SCRIPTS/NEXUS-WAKE-WATCHER, gdrive:1sGj92AQlTIC7evdMg7l7HjxfToOYyHDs | 4a38da9af3d41054f5ce7b0290bc6f9fc4aeae9a1ab93610a702d185dfede0df |
| NEXUS-WAKE-WATCHER_run.pyw | gdrive:1bOGd-64JLdWgewFWr2XLL2sxQ9T2lAfR | a78f43ff35822d1bde44e646e85401636fc858793241a8617fe55185538067a5 |
| Analyse 01.12. (Spiegel 0280) | WORK/REPORTS (Repo), Drive gdrive:1pnn0tiHU_WOSKNMTWRWn2XHAfwR08PTu | bc9252a9efac523d6ab460ebf3cc0bcc51e5f3d5356b7aba2e9da6b13cf48d39 |
| v0.1.0 (ersetzt) | verschoben nach WORK/_ALT (gdrive:1elLVjjYJLzZwNOSOBdisfYtaV2olPbxo) | 4462292082bb50b60e1d9846383ad100d471a8a34afbef3a9508e8dc1b8adf75 |

## Funktion v0.2.0
1. Jede Minute nur die Metadaten der direkten Kinder von WORK lesen (`mtime_ns:size`). Ohne Änderung: IDLE, kein Inhalt, kein LLM.
2. Bei Änderung: `work_ack_status.evaluate` liefert die Aufträge `TO-ID##` mit Status MISSING oder OVERDUE.
3. Neue, unquittierte Aufträge (optional mit Filter `--recipient ID07`) ergeben je ein WAKE-Ereignis. Es wird per Append nach `LLM-HISTORY-LOG/wake_log.jsonl` geschrieben, optional mit `--on-wake`-Befehl (ohne Shell).
4. Der Erstlauf ist eine Baseline: Der bestehende Rückstau wird nicht geweckt.
5. Ein ACK schreibt nur der Empfänger selbst (_AGBS §10).

## Tests (diese Revision)
- nexus-light @620bbede: `pytest -q tests` 578 bestanden, 2 übersprungen; davon neu 6 (Weck-Waechter), dazu 9 (work_ack_status) unverändert grün.
- CLI-Probe: BASELINE → SCAN wake_events=1 → IDLE; ungültiger Pfad ergibt Exit 2.
- Launcher-Probe unter Linux (run.pyw mit Umgebungsvariablen): BASELINE → IDLE → SCAN 1; der WORK-Inhalt bleibt unverändert.
- Drive-Readback: Größe install.cmd 1161 B und run.pyw 1009 B, gleich den lokalen Dateien.
- Nicht getestet: Windows (schtasks, pyw, G:-Stream).

## Probleme
- #P1 --> ID07 stumm --> Zustellung prüfen, ACK
- #P2 --> keine G:-Shell --> ID01 führt install aus
- #P3 --> 2× _ALT --> ID01 wählt einen
- #P4 --> MCP nexus-ssot --> Timeout prüfen
- #P5 --> parallele ID06 --> Single-Writer klären

## Entscheidungen ID01
- E1: `SCRIPTS\NEXUS-WAKE-WATCHER\NEXUS-WAKE-WATCHER_install.cmd` am Windows-PC ausführen. Erwartet werden BASELINE, dann IDLE und eine angelegte Aufgabe NEXUS-WAKE-WATCHER. Das Ergebnis in `C:\NEXUS\wake_runs.log` ist der Durchführungsnachweis.
- E2: `--on-wake` für ID07 festlegen: DeepSeek-Harness-Start (Befehl unbekannt) oder API-Skript (OpenAI-kompatibel, `https://api.deepseek.com`).
- E3: Welcher `_ALT`-Ordner in WORK ist kanonisch (1elLVjj…, 27.11., oder 1ghy34f…, 30.11.)?
- E4: Reviewer für nexus-light#3 (Autor ≠ Reviewer); Merge nur durch ID01.

## LOG
- 2026-12-06T23:18Z | ID06 | get_device_info: Host jul (win32) erreichbar, keine Ordner verbunden, nexus-ssot failed
- 2026-12-06T23:19Z | ID06 | WORK-Delta seit 01.12. gelesen; Folder.md, _AGBS v007.3 §10, AGENTS.md gelesen
- 2026-12-06T23:22Z | ID06 | nexus-light#3 Draft, Tests grün
- 2026-12-06T23:24Z | ID06 | Drive: SCRIPTS/NEXUS-WAKE-WATCHER angelegt (2 Dateien); v0.1.0 nach WORK/_ALT verschoben (Move, nichts gelöscht)
- 2026-12-06T23:30Z | ID06 | Ledger 0280/0281 zugeteilt (report_ledger.py allocate), Bericht in WORK
