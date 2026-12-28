---
role_id: ID03
account: private
runtime: "OpenAI Codex Work /root; Google Drive and GitHub connectors; isolated Linux/Python; no Windows mount"
provider: OpenAI
model_id: null
version: 1.0.0
captured_at: "2026-12-14T08:46:19+01:00"
status: REVIEW_REQUIRED
registration_status: REGISTRATION_PENDING
ledger_number: null
role_override: ID01_TASK_INSTRUCTION_2026-12-10
runtime: "OpenAI Codex Work /root; connectors and isolated Linux Python; no Windows access"
model_id: null
captured_at: "2026-12-21T08:22:41+01:00"
status: REVIEW_REQUIRED
registration_status: REGISTRATION_PENDING
ledger_number: null
---
# NEXUS Wissensinventar und Data-Refresh

Stand 28.10.2026. Abgeleitete Review-Sicht; keine neue kanonische Master-Registry.

## Einstiegspunkte

- [Masterlisten](https://drive.google.com/drive/folders/1oWX4JbZlJkUZJWwgSA_KxuFJRemvZoxK)
- [Index, Listen und Trees](https://drive.google.com/drive/folders/1zf1aNaIFo0dJ8wQpDnJzWnvgVt2ASx66)
- [AnythingSearch](https://drive.google.com/drive/folders/1YgSdE8x2nelUcHQ_FhPAraoKPmlB-7AM)
- [März-Statusbericht](https://drive.google.com/file/d/1Ac-z2h9Q0vMakV13_V5SBrb2oLO6y1gh/view)
- [April-Roadmap Rev.2](https://docs.google.com/document/d/1HH1B927AIhTuES8W_w_AHCKaSddrYqfM/edit)
- Vorhandene Repo-Verträge: `registry/file-registry.jsonl`, `schemas/dashboard-snapshot.schema.json`, `tools/export_dashboard.py`, `archive/prototypes/data-dashboard/README.md`.

## Rhythmus und Status

Ein wöchentlicher ChatGPT-Quellencheck wurde für Montagmorgen (Europe/Berlin, ab 02.11.2026) eingerichtet. Er recherchiert Delta-Berichte und Wegweiser; ein erfolgreicher Quellencheck beweist keinen laufenden SQLite-Hostzugriff. Der bestehende GitHub-Drive-Poller bleibt getrennt; sein dokumentierter Credential-Blocker wurde hier nicht behoben.

## Konsistente lokale SQLite-Auswertung

Die zwei vom Nutzer genannten AnythingSearch-Snapshots unterscheiden sich in Datum und Größe. Den gewünschten lokalen aktuellen Snapshot ausdrücklich auswählen; `anythingllm.db` nicht verwenden. DB nur über SQLite-Backup lesen. Matching WAL muss auf dem Host bei der Quelle verfügbar sein. Kein Kopieren einer laufenden DB ohne konsistente Sicherung.

```powershell
python anythingsearch_refresh.py --db 'C:\Users\julia\AppData\Local\AnythingSearch_2000\AnythingSearch.db' --out '.\refresh-output'
```

Das Skript liefert `files.csv` und `refresh.json`. Es prüft quick_check und das erwartete Files/Folders-Schema, bewahrt Zeitwerte unkonvertiert und kennzeichnet fehlende Parents. Bei Fehlern wird ein zuvor exportiertes CSV entfernt, damit es nicht als frisch erscheint. Ein geänderter Schemaaufbau führt zu FAILED. Quelldatenbank wird nicht verändert. Dateinamen/Pfade sind Metadaten; fachliche Richtigkeit wird nicht geprüft.

Test: temporäre SQLite-WAL-Datenbank, bestätigter Dateidatensatz, erfolgreicher Export und unveränderte Quelldatei. Kein Test gegen die reale Nutzer-DB möglich.

## Abnahme je Refresh

1. Quell-ID, Snapshotdatum, Schema und Hashscope speichern.
2. Cloud-Suche vollständig paginieren; pro Root Scope und Fehler festhalten.
3. Vergleich nur gleicher Scopes; neue/fehlende IDs als Kandidaten markieren.
4. Ausgabe validieren, Ziel zurücklesen; Laufstatus und Fehler erhalten.
5. Normen, Parser und Solver nur mit eigenem Inhalts-/Testnachweis höher einstufen.

Keine geplante Ausführung als erfolgreiche Durchführung melden. Kein Produktionsrollout, keine ACL-Änderung und kein automatischer Import von Normvolltexten.


## Delta-Erhebung 02.11.2026

- [Delta-Bericht](../docs/infrastructure-status/2026-11-02/DELTA_STATUS.md) und [Erhebung/Prüfdaten](../docs/infrastructure-status/2026-11-02/DELTA_EVIDENCE.json).
- [WORK-Fassung](https://drive.google.com/file/d/1-DJtsqscVfxVQGrs6c6i-z3BpE3o9OZc/view).
- AnythingSearch.zip ist nun erreichbar: [Archiv vom 04.10.2026](https://drive.google.com/file/d/1eVQeaxKW0gBmxyYbTN6bkCMCx5flkADR/view). quick_check ok, 2.470.605 Files-Zeilen; keine heutige Vollständigkeits- oder WAL-Garantie. Frühere NOT_ACCESSIBLE-Angabe gilt nicht mehr für dieses historische Archiv.
- Aktueller Refresh bleibt INCOMPLETE: technische manuelle Erfolge ersetzen keine erfolgreichen geplanten Zyklen mit innerem Status und Checkpoint.
- Neue Studio-v5.5-HTML enthält fest codierte Eurocode-PASS-Ausgabe; UI-Prototyp, kein Solvernachweis.
- Artefaktregistrierung BLOCKED: bestehendes Drive-Register wird beim Abruf abgeschnitten; keine Mutation aus unvollständiger Quelle. Dieser Zusatz ist eine Review-Sicht und kein kanonischer Registereintrag.


## Delta-Erhebung 09.11.2026

- [Delta-Bericht](../docs/infrastructure-status/2026-11-09/DELTA_STATUS.md) · [Prüfdaten](../docs/infrastructure-status/2026-11-09/DELTA_EVIDENCE.json) · [WORK-Fassung](https://drive.google.com/file/d/1xKPKjwq_NjzYznPfg80YaxvkLA86ZjwS/view) mit bestätigtem Rohbyte-Readback. Registrierung für diesen Rücklauf PENDING.
- Zwölf zusätzliche Dokumenttreffer im vergleichbaren Drive-Suchfenster, darunter neue Tree-Listen und Google AI-Stack v1.1. Alle 29 bisherigen Treffer weiterhin sichtbar.
- [Google AI-Stack v1.1](../docs/dashboards/google-ai-stack-serie/index.html) stimmt im gelesenen HTML-Text mit der Drive-Fassung überein. [Projektstand v1.0.3 in Drive](https://drive.google.com/drive/folders/1TamB-peHA9784LOHbBQ1MjztUDd3efdG) ist separat erfasst.
- Kein neuerer konsistenter AnythingSearch-Snapshot gefunden. Die Prüfwerte zum [Archiv vom 04.10.2026](https://drive.google.com/file/d/1eVQeaxKW0gBmxyYbTN6bkCMCx5flkADR/view) bleiben als historische Messung vom 02.11. verlinkt.
- Aktueller Refresh INCOMPLETE. Drive-Poller und WORK-Preflight melden HTTP 400, Monitor meldet INCOMPLETE. Drei CI-Tests schlagen fehl. Die Belege stehen im Delta-Bericht.
- Das [Artefaktregister](https://drive.google.com/file/d/15m8T5cWbogIup9snzFwiB1g9HqNCoGow/view) war diesmal vollständig lesbar und führt den Bericht vom 02.11. als REGISTERED.


## Delta-Erhebung 16.11.2026

- [Delta-Bericht](../docs/infrastructure-status/2026-11-16/DELTA_STATUS.md) und [Erhebungsbelege](../docs/infrastructure-status/2026-11-16/DELTA_EVIDENCE.json).
- [WORK-Fassung](https://drive.google.com/file/d/1VeuE3XVJFTWfrNvFNHHPN3r5oi26Aa9E/view), vollständig zurückgelesen: 16.343 Bytes, SHA-256 `cf7ce6f59deb0d9aacc1eabd29385940075b0108727e581dda2ea4383d111251`.
- 66 Dokumenttreffer im vergleichbaren Filter, davon 25 zusätzliche IDs gegenüber 09.11.; alle bisherigen 41 IDs weiter sichtbar. KB-/AI-Ordnernamensuche 167 Treffer. Keine globale Vollständigkeitsbehauptung.
- Neu gesichtet: Basic-Knowledge-Tree, FT-Träger-Dashboard, GWP-HTML mit zwei separaten JS-Datenteilen, Timber-Blueprint und GPT-Migrationspilot. Inhaltssichtung und Dokumentaussagen sind im Bericht getrennt.
- Refresh-Status: Runner vom 16.11. scheitern bei `oauth.token_refresh` mit `HTTP_400`; Poller und WORK-Delivery nicht betriebsfähig belegt. Neuer konsistenter AnythingSearch-Snapshot nicht gefunden; kein SQLite-Zugriff in diesem Lauf.
- Registrierung `REGISTRATION_PENDING / EXCLUSIVE_WRITER_UNVERIFIED`, Ledgernummer unzugeteilt. Kanonische Register und Berechtigungen blieben unverändert.


## Delta-Erhebung 23.11.2026

- [Delta-Bericht](../docs/infrastructure-status/2026-11-23/DELTA_STATUS.md), [Erhebungsbelege](../docs/infrastructure-status/2026-11-23/DELTA_EVIDENCE.json) und [Report-Log](../docs/infrastructure-status/2026-11-23/RUNLOG.md).
- [WORK-Fassung](https://drive.google.com/file/d/1uYvL3CTu5FQUgmfEVHG_riKmkcTDofgF/view): 18614 Bytes, SHA-256 `e3aadf26ec50a756fd2356706c86751c23327317ca4f6fefc07fa0a1e4192ca0`, vollständiger Rohbytevergleich bestätigt.
- Vergleichbarer Dokumentfilter: 100 Treffer, 34 zusätzliche IDs, alle vorherigen 66 weiterhin sichtbar. Masterlisten: 86 direkte Dokumente. Breite Ordnersuche: 548 Kandidaten unter geändertem Scope, kein Vergleich mit den früheren 167.
- Neue Quellen: Entwicklungs-Tree Ind01, NEXUS-SSoT-Bericht, Knowledge-System-Implementierungsplan und FT-Träger-Dashboard v1.1. Dokumentaussagen, Metadaten und ausgeführte Tests bleiben getrennt.
- Refresh: `OAUTH_HTTP_400_INVALID_GRANT`; CI am geprüften Head scheitert an fehlendem `dlubal`; Monitor INCOMPLETE. Kein aktueller konsistenter AnythingSearch-Snapshot und kein SQLite-Zugriff dieses Laufs.
- Aktuelle WORK-Regel: [Folder.md](https://drive.google.com/file/d/1nDjF78dq3l8PGpXsauzBz1bzHescDSwv/view); frühere Folder-ID ist archiviert. AGB-Rohinhalt v007.1 bestätigt. Registrierung beim benannten Writer offen; kanonische Register und Berechtigungen unverändert.


## Delta-Erhebung 30.11.2026

- [Bereinigter Review-Bericht](../docs/infrastructure-status/2026-11-30/DELTA_STATUS.md) und [öffentliche Laufbelege](../docs/infrastructure-status/2026-11-30/DELTA_EVIDENCE.json). Der vollständige Quellenbericht und die Detail-IDs liegen im bestehenden autorisierten WORK.
- Vergleichbarer Dokumentfilter: 154 Kandidaten, 54 zusätzliche IDs, 0 fehlende Vor-IDs; Masterlisten 86. Breiter Ordnerfilter: 553. Keine Globalinventur.
- CI, Monitor und WORK-Delivery am geprüften Commit erfolgreich. Poll mit Checkpoint erfolgreich. Frühere OAuth-/dlubal-Fehler nicht als aktuell fortschreiben; ACK, Review, Human Acceptance und aktueller konsistenter AnythingSearch-Snapshot bleiben offen.
- USECASES-Tree ist ein fehlerhafter 50-Byte-Export. Source Atlas und Mount-Scanner benötigen Abgleich. Historische Prototyppfade wurden teilweise archiviert: [UI-Surface-Vertrag](../registry/ui-surfaces.json) und [Panel-Einstieg](../apps/control-panel/README.md) nutzen.
- Rollenstand v1.2: dieser Lauf ID03. Kein kanonisches Register verändert, kein Deployment; neue Reportregistrierung pending.


## Delta-Erhebung 07.12.2026

- [Bereinigter Review-Bericht](../docs/infrastructure-status/2026-12-07/DELTA_STATUS.md) und [Laufbelege](../docs/infrastructure-status/2026-12-07/DELTA_EVIDENCE.json). Voller Quellenbericht und Detail-IDs bleiben im autorisierten WORK.
- Gleicher Dokumentfilter: 216 Kandidaten, 62 zusätzliche IDs, 0 fehlende Vor-IDs; Masterlisten 86; breiter Ordnerfilter 609. Keine Globalinventur.
- Aktuelle CI/Poll/Monitor/Delivery erfolgreich belegt; Consumer-ACK/Review/Abnahme getrennt offen. DB-Snapshot weiter BLOCKED_NOT_FOUND_IN_SCOPE; kein SQLite-Zugriff.
- Neue kleine Dokumentationsliste ist kein Gesamtindex. Surfaces-Bericht ist partiell paginiert; Gemini-HTML/CDN und Reviewbehauptung benötigen Versions-/Hashabgleich. [Panel-Roadmap](../apps/control-panel/wrappers/ROADMAP_REVIEW_v3.2.0.md) wiederverwenden.
- AGB-Inhalt v007.3 gelesen, ID03 als tatsächliche Rolle; Registrierung bei ID06 offen. Kanonische Register, Berechtigungen und produktive Dienste unverändert.


## Delta-Erhebung 14.12.2026

- [Review-Snapshot](../docs/infrastructure-status/2026-12-14/DELTA_STATUS.md) und [aggregierte Bestandsdaten](../docs/infrastructure-status/2026-12-14/DELTA_EVIDENCE.json). Fachliche Detailquellen intern; technische Scheduler-/Watch-Belege ausschließlich im vorgesehenen History-Ziel.
- Gleicher Dokumentfilter: 420 Kandidaten, +204 IDs, 0 fehlende Vor-IDs, 9 Metadatenänderungen. Masterlisten 86; KB-/AI-Ordnerfilter 651 (+42). Keine globale Vollinventur.
- Git-Tree: alle 15 weggefallenen Pfade haben einen Gegenpfad mit anderer Groß-/Kleinschreibung und identischem Blob. Vorherigen Review #222 als gemergt bestätigt.
- Aktueller konsistenter AnythingSearch-Snapshot BLOCKED_NOT_VERIFIED. Kein SQLite- oder Windows-Zugriff. Shadow Registry, statisches HTML und echte Host-/Produktivnachweise getrennt halten.
- Vorhandene `skills/nexus-anythingsearch-discovery/`, `local_stack/inventory/` und Panel-Verträge wiederverwenden. Kanonische Register bleiben unangetastet. Registrierung ausschließlich durch ID06; Nummernblock bis zur echten Zuteilung weggelassen.
## Delta-Erhebung 21.12.2026

- [Review-Snapshot](../docs/infrastructure-status/2026-12-21/DELTA_STATUS.md) und [Aggregatdaten](../docs/infrastructure-status/2026-12-21/DELTA_EVIDENCE.json): 454 Dokumente (+34 IDs), 657 Ordnerkandidaten (+6), 86 direkte Mastereinträge unverändert; keine fehlenden Vor-IDs im Vergleichsfilter.
- Refresh INCOMPLETE: OAuth-Störung bei Poll/Delivery; Monitor-Erfolg ersetzt Zustellbeleg nicht. Aktueller konsistenter AnythingSearch-Snapshot BLOCKED_NOT_VERIFIED.
- Voriger Review #246 weiterhin offen. Neue Projektion ersetzt keine Masterregister. Private Detailquellen intern, technische Laufbelege ausschließlich im vorgesehenen History-Ziel.


## Delta-Erhebung 28.12.2026

- [Review-Snapshot](../docs/infrastructure-status/2026-12-28/DELTA_STATUS.md) und [Aggregatdaten](../docs/infrastructure-status/2026-12-28/DELTA_EVIDENCE.json): 637 Dokumente (+183 IDs, eine Metadatenänderung), 680 Ordnerkandidaten (+23), 86 direkte Mastereinträge unverändert. Keine fehlenden Vor-IDs im Vergleichsscope.
- Review #255 gemergt; neue Stack-/Registry-WebUI-/MCP-Dateien in main vorhanden. Konzepte, Code, Tests und Produktivbetrieb getrennt halten.
- Refresh INCOMPLETE: OAuth-Störung bei Poll/Delivery; aktueller konsistenter AnythingSearch-Snapshot BLOCKED_NOT_VERIFIED. Private Detailquellen intern, technische Laufbelege ausschließlich im vorgesehenen History-Ziel. Keine kanonischen Register ersetzt.
