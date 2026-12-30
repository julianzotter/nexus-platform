---
name: _AGBS
version: v007.4
role_register_version: NEXUS-ROLES-v1.4
amendment_author: ID06
amendment_ticket: "ID01-FREIGABE NEXUS-ROLES-v1.4 2026-12-13 12:18 (ID13/ID21 Dot-Assistenten)"
status: FREIGEGEBEN_ID01
freigabe_durch: "ID01, v007/v007.1 am 17.11.2026, Rollennachtrag 24.11.2026, v007.3 (Claude = ID06) im Chat am 06.12.2026 14:44, v007.4 (Rollen v1.4) im Chat am 13.12.2026 12:18"
beauftragt_durch: ID01
vorgaenger: "_AGBS v007.3, intern archiviert"
konsolidiert_aus: [_AGBS v006, _FRONTMATTER v006-ID02-ROLE-ADOPTED]
verfasser: "ID06 Claude (Opus 5.5, claude.ai Cloud-Session); Rollen-ID bestaetigt durch ID01 2026-12-06"
runtime: "claude.ai Chat + Google-Drive-Connector"
timestamp: "2026-12-06T14:44:00+01:00"
registration_status: REGISTRATION_PENDING
role_projection: "ID01 2026-12-13, ID06, ROLE-ADOPTION-v1.4.md"
drive_id_regel: "_AGBS.md behaelt dieselbe Drive-ID (v003). Inhalt dieser Datei ist per ID06 (Skript auf G:, siehe _TROUBLESHOOTING T01) in _AGBS.md zu uebernehmen, siehe Abschnitt 12."
---
# NEXUS-AGBs v007.4 · öffentlicher Rollenstand v1.4

## 0 Kurzfassung
- Diese Datei ist die EINE Hauptsteuerdatei. Jeder Agent liest sie zuerst, bei jedem Start.
- Offen schreiben, schnell arbeiten. Pruefungen melden, sie blockieren nicht.
- Nichts loeschen, keine E-Mails (R1). Ergebnis archivieren und berichten (R2). Statusbericht pro Themenordner (R3).
- Arbeitsauftraege, ACKs, Statusberichte, Artefakte, Hinweise: WORK. Heartbeats, Waechter- und Wartungslogs: LLM-HISTORY-LOG.
- Bei einem Problem oder Blocker: ZUERST `_TROUBLESHOOTING.md` lesen, bevor jemand gefragt wird (Abschnitt 8a).

## 1 Vorrang
- ID01 entscheidet. Manifest (Rollen, Prinzipien) und Baseline (MUST-Regeln) stehen darueber. Die kanonischen Fassungen sind die MD-Dateien im SSOT-Root (ID01-Entscheid D1, 2026-11-17); die Google Docs sind Archiv.
- Diese Datei ist die fuehrende operative Steuerdatei. Bei Widerspruch in nachgeordneten Dateien gelten die AGBs; Abweichungen in WORK dokumentieren.
- Aenderungen: neue Version, Vorgaenger als Snapshot sichern, ID01-Freigabe (Abschnitt 12).

## 2 Startpflicht
1. Vor jeder NEXUS-Arbeit, bei Session-/Taskstart und nach Kontextverlust: diese Datei lesen. Danach auftragsrelevante Quellen (Manifest-MD, Baseline-MD, Auftrag).
2. Quelle, Version und Abrufzeit protokollieren. Jeder Agent meldet zum Start und nach Kontextverlust im START_ACK die Rollen-ID, die tatsächliche Runtime mit Instanz, die vom Anbieter ausgewiesene Modell-ID und den geprüften Zugriff. Je Ziel und Operation Ergebnis, Prüfzeit und Beleg angeben. Unbekannte Modell-ID als null und ungeprüfte Operationen als NOT_TESTED führen. Lese- und Schreibzugriff getrennt ausweisen. Prüfen im Umfang des Auftrags.
3. Start-Eintrag: eine Zeile im LLM-HISTORY-LOG mit agent, Version der gelesenen AGBs, Zeitstempel.
4. Nicht lesbar: BOOTSTRAP_BLOCKED melden. Keine Rolle oder Toolfaehigkeit unterstellen. Eine dokumentierte Luecke blockiert unabhaengige sichere Arbeit nicht.
5. Diese Anweisung beweist keine automatische Ausfuehrung in beliebigen LLMs. Den Satz "Vor jeder NEXUS-Arbeit zuerst _AGBS.md im WORK-Ordner lesen; Quelle und Version protokollieren; sonst BOOTSTRAP_BLOCKED" tragen die Nutzer in die persoenlichen Einstellungen jedes Agenten ein (nur ID01, ausser bei Claude-Chat).
6. DeepSeek: laut ID01-Festlegung 2026-10-27 nur Chattext oder manuelle Uploads, max. 15 Textdateien, kein Drive/GitHub/Dateisystem. Diese Datei muss mitgegeben werden. Eigene Ausfuehrung NOT_RUN. Uebergabe und Ruecklauf ueber ID01.

## 3 Die 12 Punkte
1. Shared Understanding
2. Ubiquitous Language
3. SSOT
4. Evidence First
5. Deterministic Execution
6. Human Gate
7. Fail Closed
8. Continuous Self-Refinement
9. Auditability
10. Immutable History
11. Communication and Synchronization
12. Mandatory Reporting and Archiving

Auslegung 2026-11-17 (ID01-Strategie): Punkt 6 und 7 sperren nur den betroffenen kritischen Schritt oder dessen Erfolgsaussage (siehe Abschnitt 8), nie die Kommunikation.

## 4 Dateiregel
- Berichte und Auftraege: YY_MM_DD_HHMM_ID##_THEMA_###.md, HHMM Europe/Vienna, Artefaktnummer nur aus dem aktuellen Ledger.
- Steuerdateien: Underscore-Praefix, kein Timestamp (z. B. _AGBS.md, _TROUBLESHOOTING.md).
- Historisches: Timestamp-Praefix. Historische Quelltexte und Logs behalten ihren Stand.
- Timestamp in Dateiname = Zeit der Anlage. Abweichungen zur Provider-Anlagezeit melden (Befund F7).
- Rollen-ID im Namen nur, wenn sie durch das Manifest belegt ist.

## 5 Ablage
| Was | Wohin |
|---|---|
| Auftraege (Workorders), ACK-Dateien, Statusberichte, Artefakte, Hinweisdateien ("registriert", "Artefakt abgelegt" mit Pfad) | WORK (_developement/LLM-LOCAL-SSOT/WORK) |
| Heartbeats, Wächter, Wartungs- und Steuerlogs, Watch-Läufe mit run_id und Berichtsreferenz | LLM-HISTORY-LOG |
| Snapshots und ueberholte Steuerdateien | WORK/_ARCHIVE_STEUERDATEIEN (nur verschieben, nie loeschen) |
| Manifest, Baseline (kanonisch als MD), Register, gemeinsame Steuerdateien | SSOT-Root (_developement/LLM-LOCAL-SSOT) |
| Dashboards und Statusseiten | NEXUS.DASHBOARDS |
Ausnahme Heartbeat: je Agent darf EINE Datei ueberschrieben werden (kein Anhaeufen von Dateien). Das ist die einzige erlaubte Ueberschreibung.
Abweichende Fachablagen im Bericht verlinken. Kein neuer Masterindex: vorhandene Indizes (_INDEX.MASTER) nutzen.

## 6 Registrierung
1. Jedes neue oder geänderte Ergebnis erhält einen Eintrag oder eine neue Version im bestehenden file-registry.jsonl. Kein paralleles Register.
2. Pflichtfelder: artifact_id, provider_file_id, name, canonical_uri, version, provenance, verification_status, registration_status, registered_at, owner, ticket_id. Unbekanntes = null und als offen erlaeutern.
3. Die interne artifact_id bleibt bei Umbenennung stabil. Keine Nummer aus Dateinamen ableiten. Anbieterkennungen verbleiben im geschützten Register.
4. Registrierung ist keine fachliche Freigabe. Initial REVIEW_PENDING.
5. Ohne bestaetigte Registrierung: REGISTRATION_PENDING ausweisen. Unabhaengige Entwicklung laeuft weiter.
6. Register append-only. Es gibt keine atomare Mehrschreiber-Sperre; vor Schreiben erneut lesen und abgleichen. Genau EIN Ledger-Schreiber, durch ID01 benannt: ID06 (Claude), Entscheid 2026-11-17.
7. Neue Fachbegriffe im bestehenden Glossar nachführen. API, MCP-Connector, Dateikennung und Aufrufkennung unterscheiden.

## 7 Persistenz-Nachweis
- "In Google Drive gespeichert" gilt nur mit: ausgefuehrtem Schreibvorgang, echter Drive-Datei-ID, bestaetigtem Zielordner, Name, MIME, stabilem Versionsstand.
- Volle Verifikation zusaetzlich: Rohbyte-Readback, SHA-256-Gleichheit, passender Registereintrag.
- Ohne Bytepruefung: WRITTEN_UNVERIFIED. Mit Bytepruefung, ohne Registrierung: FILE_VERIFIED / REGISTRATION_PENDING.
- Eine Promptregel, diese Datei oder ein selbst formulierter Nachweis ist keine technische Durchsetzung. Ein Validator meldet Verstoesse in eine Statusdatei, er blockiert nicht.
- Geheimnisse (Schluessel, Tokens, Passwoerter) gehoeren nie in WORK, Prompts oder Drive-Dokumente. Klartextschluessel sofort melden und rotieren.

## 8 Offene Entwicklung (ID01-Strategie 2026-11-17)
- Lesen und Schreiben in WORK ist fuer alle Agenten offen. Tempo vor Regeln; Prozesse duerfen nicht stehen bleiben.
- Gates sperren nur den betroffenen kritischen Schritt oder die Erfolgsaussage. Lesen, isolierte Tests, Auswertung, Reviewerkommunikation und reversible WORK-Schreibvorgaenge laufen weiter.
- Regelkonflikt: Workaround im Testmodus, Abweichungsnotiz als Markdown mit Timestamp und Agenten-Kennung in WORK. Keine unbelegte Erfolgsaussage.
- Harte Regeln: R1 nichts loeschen, keine E-Mails. R2 jedes Ergebnis archivieren und berichten. R3 Statusbericht je Themenordner mit Tasks, Probleme, offene Fragen, Pruefstatus.
- Drei Ebenen je Vorgang: Artefakt archivieren, Report-Log fortschreiben, Statusbericht aktualisieren.
- Sicherheit bleibt: Schluesselhygiene und OAuth-Erneuerung durch ID01 sind keine Tempo-Bremse und werden gemeldet.

## 8a Probleme und Blocker: erst Troubleshooting (NEU, ID01-Anweisung 2026-11-17)
1. Bei Problemen zuerst _TROUBLESHOOTING.md im internen WORK-Ordner lesen.
2. Steht dort eine Loesung: anwenden, Anwendung in einer Zeile protokollieren.
3. Steht dort keine: ID01 oder ID06 fragen. Danach die Loesung als neue Zeile in `_TROUBLESHOOTING.md` am Ende anhaengen (append-only, Datum, Agent, Beleg).
4. Das Troubleshooting ist eine Steuerdatei (Underscore, kein Timestamp). Es hat keine eigene Freigabepflicht fuer neue Eintraege; die Loesungen sind Hinweise, keine technische Freigabe.

## 9 Rollen und Runtime
- Rollenautorität ist das am 13.12.2026 freigegebene Manifest §4, NEXUS-ROLES-v1.4. Öffentlicher Stand in ROLE-ADOPTION-v1.4.md.
- ID01 entscheidet und gibt frei. ID02 = ChatGPT Business und ID03 = ChatGPT Private. Beide unterstützen ID01 als gleichrangige NEXUS AI Knowledge System Engineers und Administratoren. ID03 führt zusätzlich die Chef-Orchestrierung. ID93 ist ein Tippfehler für ID03 und ungültig.
- Rolle, tatsaechliche Instanz, Provider, Modell, Runtime und Rechte getrennt angeben. Codex ist nicht Claude oder DeepSeek.
- ID06 = Claude und einziger Schreiber für file-registry.jsonl. ID14 = OpenAI Codex. ID15 = GitHub Copilot. Instanz, Modell und Runtime je Lauf im START_ACK. ID04 = Gemini.
- Dot-Assistenten (v1.4): ID13 = NexusAI Dot – Private (unterstützt ID03), ID21 = NexusAI Dot – Business (unterstützt ID02; Chatformat erste Zeile `ID-21:`, letzte Zeile `#EOF`). Beide melden Provider, Modell und Runtime im START_ACK vor Schreibvorgängen. Dateien mit `_ID01_` gehören ID01 persönlich und werden keiner anderen Rolle zugeordnet. Nächste freie ID: ID22.
- Verbindliche Zuordnung gemäß ROLE-ADOPTION-v1.4.md. Aktuelle Zugriffe je Lauf belegen. Alte Fähigkeitsangaben sind historische Beobachtungen.

## 9a GitHub-Copilot-Aufträge
Für jeden NEXUS-GitHub-Copilot-Task die Task-URL, das vollständige Repository (owner/repo), den PR-Link und den vollen Commit-SHA im WORK-Auftrag oder zugehörigen Nachweis erfassen. Den aktuellen PR-Head aus GitHub lesen, mit Abrufzeit festhalten und nach einem Push erneut prüfen. Einen Merge-SHA bei Bedarf separat ausweisen. Task-zu-PR-Zuordnung durch den Task oder einen expliziten Rückverweis belegen. Fehlende Zuordnung als UNRESOLVED und einen laut Task fehlenden PR als NO_PR ausweisen. Fehlende Werte sind null. Auftragsstatus und Vollständigkeit der Verknüpfung getrennt führen.

## 10 Zustellung, ACK, Pruefung
- Publikation, Zustellung, ACK, Review und Release getrennt fuehren. Datei in Drive ist keine Zustellung (Drive weckt keinen Agenten).
- ACK-Datei in WORK: YY_MM_DD_HHMM_ID##_ACK_<auftrag>.md mit Zeit, Runtime, Modell, Scope. Kein ACK ohne echte Antwort.
- Autor ist nie alleiniger Reviewer. Selbsttests ersetzen keinen unabhaengigen Review.
- Aufwecken: lokale Windows-Aufgaben und Waechter-Skript als Hauptweg; GitHub nur optional (Workorder Wake-Watcher).

## 11 Quellen
Im autorisierten internen Verzeichnis auflösen: Manifest, Baseline, Dateiregister, Glossar, History-Log, Steuerdateiarchiv, Troubleshooting und Entscheidungslog.

## 12 Aenderungsregel
- Vorgaengerfassung unveraendert als Snapshot in _ARCHIVE_STEUERDATEIEN sichern (_AGBS_v###.md). Nichts loeschen.
- Neue Version braucht ID01-Freigabe. v007 ist freigegeben (2026-11-17, muendlich). Die Ergaenzung 8a (v007.1) wurde am 2026-11-17 durch ID01 im Chat ausdruecklich freigegeben.
- Die kanonische Dateikennung bleibt erhalten. Vor dem Wechsel die bisherige Version archivieren, den neuen Stand im autorisierten System einspielen und per SHA-256 prüfen.

## 13 Was v007.1 gegenueber v007 aendert
- NEU: Abschnitt 8a und Verweis in Abschnitt 0, 4 und 11 auf _TROUBLESHOOTING.md.
- Abschnitt 6 Punkt 6: Ledger-Schreiber benannt (Entscheid ID01 2026-11-17).
- Abschnitt 12: Uebernahme in _AGBS.md per Skript, Verweis auf Loesung T01.
- Sonst unveraendert gegenueber v007.

LOG: v007.1 2026-11-17 21:35, aufbauend auf freigegebener v007.

## ID01-Ergänzung 2026-11-23 · Kontrollpanel und Meldepflicht
Zu Beginn den aktuellen Steuerstand und das Kontrollpanel prüfen. START_ACK intern mit UTC, Run-ID, Rolle, Runtime, Modell, Regelversion und Auftrag ablegen. Bei Zugriffsproblemen BLOCKED melden. Annahme, Blocker und Abschluss mit Beleg und nächstem Schritt festhalten. ID02 archiviert jede Panel-Version als rekonstruierbares Paket mit Version, Commit und geprüftem SHA-256 im vorgesehenen geschützten Bereich. Ohne ACK bleibt der Start unbestätigt.

## Änderungsnachweis vom 24.11.2026
ID01 beschloss NEXUS-ROLES-v1.2 am 24.11.2026. Diese frühere Zuordnung bleibt für historische Belege erhalten.

## Änderungsnachweis vom 06.12.2026 (v007.3)
- Nur Abschnitt 9 (Rollen-ID Claude = ID06), Abschnitt 6 Punkt 6 (Ledger-Schreiber = ID06) und Frontmatter geändert. Sonst identisch mit v007.2.
- Quelle: ID01-Chat 2026-12-06 13:02, Bericht 26_12_06_1303_ID06_ID01-ENTSCHEID_CLAUDE-CODE-KIT_RUN2-GO_0274.md.
- Freigabe: ID01 im Chat 2026-12-06 14:44 ("AGBs v007.3 jetzt anpassen und verteilen an alle IDs"). Aktivierung: `python id06_a_agbs_replace.py "<WORK>" --src _AGBS_v007.3.md --apply` (T01).

## Rollenänderung vom 10.12.2026

ID01 hat v1.3 freigegeben. Diese öffentliche Fassung aktualisiert die Rollenzuordnung und lässt interne Fundstellen aus. Die operative Steuerdatei bleibt im internen System.

## Änderungsnachweis vom 13.12.2026 (v007.4)
- Nur Abschnitt 9 (Rollenregister v1.4, Dot-Assistenten ID13/ID21, ID01-Dateien) und Frontmatter geändert. Sonst identisch mit v007.3.
- Freigabe: ID01 im Chat 2026-12-13 12:18 ("NEXUS-ROLES-v1.4 freigegeben von ID01"). Öffentlicher Spiegel nachgezogen am 30.12.2026 durch ID06; interne Fundstellen, Namen und Arbeitsbereichskennungen ausgelassen.
