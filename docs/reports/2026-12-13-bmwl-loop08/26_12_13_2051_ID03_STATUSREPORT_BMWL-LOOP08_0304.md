---
role_id: ID03
role_basis: USER_SUPPLIED_TASK_LABEL
account_role_binding: UNVERIFIED
provider: OpenAI
model_id: GPT-6 Astra Pro
runtime: ChatGPT Work cloud execution; separate coding and QA instances
run_id: BMWL-LOOP08-CORE-INTEGRATION
created_at: '2026-12-13T20:51:22+01:00'
completed_at: '2026-12-13T20:54:13.877026+01:00'
report_number: '0304'
registration_status: REGISTRATION_PENDING
release_status: NO_RELEASE_GO
code_commit: 9ccdca6461f8b5fc95c9ecd3e74303fc061168d8
code_base_commit: 3e2d0f63e384a27cf6d4132ebd2789021ed34592
pull_request: https://github.com/julianzotter/nexus-platform/pull/241
self_readback: RECORDED_SEPARATELY_AFTER_PUBLICATION
---
# BMWL Loop 08 — Original-Core-Integration und unabhängige QA

## Ergebnis

Der fehlende Original-Core-Lauf ist für den isolierten Cloud-Test geschlossen.
BMWL wird aus eingefrorenen Quellbytes über den vorhandenen Registry-Kern nach SQLite
FTS5 und JSON in die wiederverwendete Offline-WebUI überführt. **53/53 Regressionstests
bestanden**, darunter elf unabhängig verfasste und separat ausgeführte QA-Tests.
**NO_RELEASE_GO bleibt aktiv.** Ein produktiver JUL-Lauf oder eine kanonische Registrierung
ist damit nicht nachgewiesen.

## 1. Quellen und Governance

Aktuell gelesen: AGBS v007.4, Manifest NEXUS-ROLES-v1.4, Baseline, WORK Folder.md und
bestehender BMWL-Anschlussauftrag. Die Codebasis wurde am oben angegebenen Commit
fixiert. Direkte Quellenreferenzen und vollständige private Herkunftsmetadaten bleiben
im autorisierten Quellenraum; dieser öffentliche Review-Snapshot enthält keine
privaten Speicheradressen, Konten oder Originaldateien.

| Eingefrorene Quelle | Bytes | SHA-256 | Ergebnis |
|---|---:|---|---|
| BMWL-Workbench | 808159 | 90a0b3c3ba6d5ed51067e8b5caa06f703fcd62fb54bd7a69dbe9d504e6857e72 | unabhängiger Rohbyte-MATCH |
| P3 FINAL | 478865 | 7d734e9e58222e648f9b1051cd5a6a70bce3343400ec71f92fd76ddb7e1756eb | unabhängiger Rohbyte-MATCH |
| vollständiger Ledger | 2012628 | b730a1a50fd90cef312bc6968f9257f247db83d9183da204b7d9abb374aa3a52 | unabhängiger Rohbyte-MATCH |
| historisches Drive06-Paket | 146566 | e5ecbd495a92c25f948bdaf93dfab8ea1b1b5197fa2d2ad3c424aa77b4766a6d | MATCH, ZIP-CRC PASS |

P3 enthält **860 Zeilen**, der eingefrorene Ledger **2237 Datensätze**. Für BMWL wurde in
diesen konkreten Ständen keine exakte P3-Zuordnung und kein Ledger-ID-Treffer gefunden.
Das beweist keine globale Nichtexistenz. Artefaktidentität ist verifiziert; App-ID bleibt null.
Die frühere Rankingliste hat 21 Zeilen, aber nur 20 ausgefüllte Provider-IDs. Ein Gate
„21/21 Originalquellen eindeutig“ ist deshalb nicht belegt.

Die historischen LOOP06- und LOOP07-Pakete bilden unterschiedliche Entwicklungszweige.
Die Nummerierung ist keine belastbare Versionsreihenfolge: Der Drive06-Bericht entstand
nach den LOOP07-Berichten. Die jeweiligen Aussagen und Paket-Hashes bleiben getrennt.

## 2. Drei getrennte True Runs

| Run | Tatsächlich ausgeführt | Ergebnis / Grenze |
|---|---|---|
| TR08-01 | authentifizierter Bezug, unabhängige Rohbyte-Hashes, P3-/Ledger-Abgleich | vier Hash-Matches; App-ID ungelöst |
| TR08-02 | Original-Core-Baseline, Adapter-TDD, echte Quellen, Wiederholungsimport, Neuaufbau, unabhängige QA | 53/53 PASS; ein reales Quellartefakt im isolierten Index |
| TR08-03 | JSON-Projektion, bestehendes HTML-Layout, Renderer, GitHub-Readback und WORK-Publikation | Renderer PASS; GitHub-Code 7/7 bytegleich; WORK-Selbstbeleg separat nach Publikation |

Die fünf Core-Inventardateien bilden einen explizit kleinen Testumfang: sources ist mit
einem Artefakt befüllt, andere Inventartypen sind leer. Der gesamte eingefrorene Ledger
wird unverändert übernommen. Dieses Paket ist kein vollständiger Produktionsbestand.

## 3. Implementierung und behobene Defekte

- `nexus_source.webui`: Source Freeze, strenger Provider-Resolver, Aufruf des bestehenden
  `ssot.connect/ingest/verify/search/comparison`, deterministische JSON-Projektion.
- `nexus_source.webui_view`: validierte Quellenlinks, inerte JSON-Einbettung, bestehendes
  Layout, Suche, Reset und aufklappbare Prüfnachweise.
- Drei Testdateien mit synthetischen Inputs. Keine privaten Quellen im Repository.
- `ssot.py` und `schema.sql` sind bytegleich zum fixierten Basis-Commit. Kein zweiter
  SQLite-Kern und kein zusätzlicher kanonischer Registry-Schreibpfad.
- Ein bereits vorhandenes Ziel oder ein Symlink wird zurückgewiesen. Originale bleiben
  unverändert. Byte-, Größen-, Scope- und Identitätskonflikte brechen den Lauf ab.

Unabhängige Negativtests fanden im bisherigen Adapter vier Identitätsdefekte:
Fremddomain akzeptiert, widersprüchliche Providerfelder akzeptiert, fehlende P3-ID als
verifiziert behandelt und gültige gdrive-Artefaktschlüssel nicht erkannt. Im ersten
Review des neuen Codes kamen widersprüchliche URL-Parameter und eine nicht als HTTPS
öffnbare Quellen-URL hinzu. **Eine Korrekturschleife** schloss diese zusätzlichen Grenzen.
Die Regressionen sind dauerhaft in der Testsuite enthalten.

TDD-Protokolle unterscheiden echte Verhaltensfehler des Altbestands von den anfänglichen
Importfehlern noch nicht implementierter neuer Module. Letztere sind keine
Produktionsregressionen.

## 4. Prüfresultate und Reproduzierbarkeit

| Prüfgruppe | Ergebnis |
|---|---:|
| unveränderte Original-Core-Suite | 12/12 PASS |
| Adapter und Core-Integration | 20/20 PASS |
| unabhängig verfasste Regressionen | 11/11 PASS |
| Offline-Renderer | 10/10 PASS |
| Gesamt, ResourceWarning als Fehler | 53/53 PASS |

Die elf unabhängigen Tests sind in den 53 enthalten, nicht zusätzlich zu zählen.
Der skalierte Import mit 860 Quellen verwendet synthetische Fixtures. Er belegt die
Wiederverwendbarkeit des Importpfads, nicht die Verifikation von 860 Originaldateien.

Echte End-to-End-Läufe auf dem finalen Adapter:

- Core-Import `IMPORTED`; unmittelbarer Wiederholungsimport `UNCHANGED`.
- Core-Prüfung: 1 Quelle, 2237 Ledgerzeilen, 1 Importlauf, 0 Identitätskanten.
- Suche BMWL und DXF: je ein Treffer. Definierte Negativsuche: leer.
- Vergleich: `UNLINKED`; kein fingierter App- oder Registrierungstreffer.
- Zwei Neuaufbauten: gleiche JSON-Bytes und gleicher logischer Datenbestand.
- Projektions-SHA-256: `61cf2c45938a52f194dc7316a6a1cbebe2fd92aa7dfb3f89ab13fe58fbddf83d`.
- Logischer SHA-256: `6ab54df6e2d66d6d2cf3700aaa6940292c4c69c29151ed24c5352477870efd35`.
- Adapter-SHA-256: `d82a130e42614b4da382bf62ac80dab8e9d216e1369899c416be670d3920dcf8`.

SQLite-Dateihashes sind wegen der Laufzeitstempel kein Gleichheitskriterium. Der
unabhängige Reviewer prüfte zusätzlich alle importierten Ledgerfelder gegen den
Quellsnapshot und bestätigte die finale korrigierte Revision.

## 5. Browser- und Betriebsgrenzen

Der tatsächliche Renderer erzeugte die neue Ansicht aus der echten Core-Projektion.
Der neue Browserlauf bleibt **ENV_BLOCKED, null Browser-Assertions**:

1. In der Ausführungsumgebung fehlt die Chromium-Binärdatei hinter dem Launcher.
2. Der verbundene Browser-Connector hat keinen erreichbaren Ursprungskontext.
3. Der Cloud-Browser weist den Offline-Aufruf durch seine URL-Richtlinie ab.

Es erfolgte keine Umgehung. Historische acht UI-Tests aus Drive06 werden nicht als neue
Tests ausgegeben. Die BMWL-Originalanwendung, WebGL, JUL, IFC-Bridge und Engineering
wurden in diesem Lauf nicht ausgeführt. Die HTML-Ansicht ist kein App-Launcher.

## 6. Gate-Matrix und Aufgabenstand

| Gate / Task | Stand | Nächster erforderlicher Beleg |
|---|---|---|
| L01 Source Identity | PARTIAL | fehlende Ranking-ID und kanonische App-Zuordnung klären |
| L02 Datenintegrität | PASS im gefrorenen Slice | vollständige Versionsbeziehungen für weiteren Bestand |
| L03 Retrieval | PASS für definierte Slice-Suchen | zusätzliche fachliche Retrievalfälle pro Batch |
| L04 Security | lokale Negativtests PASS; produktive ACL NOT_RUN | positive/negative Tests mit realen Identitäten |
| L05 Engineering | NOT_RUN | unabhängige Referenzrechnung der jeweiligen App |
| L06 Reproduzierbarkeit | PASS im isolierten Original-Core | gesonderter JUL-Lauf |
| GitHub-Sicherung | Draft-PR 241, Code-Readback 7/7 PASS | Review und CI des endgültigen PR-Heads |
| kanonische Registrierung | REGISTRATION_PENDING | ID06-Schreibweg mit Snapshot, Konfliktprüfung, Readback |
| externer ID07-Review | UNCONFIRMED | tatsächliche Annahme und eigenständiger Bericht |
| Control Panel | ACCESS_UNVERIFIED | gültiger Panel-Beleg |
| Produktivfreigabe | NO_RELEASE_GO | offene Gates und expliziter ID01-Entscheid |

## 7. Minimal Context und nächste drei Aufträge

Die Ausführung verwendet getrennte Prozessnachweise und drei getrennte OpenAI-Instanzen
für Quellenprüfung, Implementierung und Review. Das ist keine bestätigte Ausführung
von Claude, DeepSeek oder JUL. Ein kompakter Context Pack verweist auf Hashes, Scope,
Inputs, Outputs und Gates. Exakte Modell-Tokenverbräuche wurden nicht gemessen.

1. **ID06 – Reconciliation:** tatsächliche neue oder bestehende App-Identität entscheiden;
   vorbereitete Delta-Kandidaten prüfen und erst über den reservierten Writer registrieren.
2. **ID14 – JUL:** denselben eingefrorenen Stand nachbauen; Registry-UI, originales WebGL
   und danach die lokale IFC-Bridge separat prüfen. Cloud-PASS ersetzt diesen Lauf nicht.
3. **ID07 – Review:** unabhängigen Organisations-/Fachreview annehmen und ausführen;
   danach entscheidet ID01 über den exakt geprüften Freigabestand.

Skalierung erfolgt über dasselbe Manifest-Array: erst vollständige Identitäten für die
21 Ranking-Kandidaten, danach chargenweise weitere Originale aus dem P3-Bestand. Ein
FastAPI-/MCP-Gateway bleibt nachgelagert, bis Schreibidentitäten und ACL-Gates belegt sind.
_INDEX.MASTER bleibt der bestehende Einstieg; es wird kein konkurrierender Master angelegt.

## Artefakte und Prüfbarkeit

- [Draft-PR 241](https://github.com/julianzotter/nexus-platform/pull/241).
- [Geprüfter Code-Commit](https://github.com/julianzotter/nexus-platform/commit/9ccdca6461f8b5fc95c9ecd3e74303fc061168d8).
- [CLI-Vertrag und Reproduktion](https://github.com/julianzotter/nexus-platform/blob/9ccdca6461f8b5fc95c9ecd3e74303fc061168d8/tools/nexus_source_registry/README.md).
- Evidenzpaket: `NEXUS_BMWL_LOOP08_CORE_EVIDENCE.zip`; Rohlogs, Source-Freeze,
  RED/GREEN, unabhängige QA, Codehashes, Context Pack und separate Prozessbelege.
- Offlineansicht: `NEXUS_BMWL_Core_WebUI.html`, SHA-256
  `fe8c75233f895afca58a2715ad2c71b5cbbe958d6677283d1971fc90ac7f10eb`.

Private Originaldateien und die vollständige SQLite-Datenbank sind kein Bestandteil
des öffentlichen GitHub-Reviewstands. Kommunikationspublikation, Rücklesung,
Registrierung, externe Agentenannahme und Freigabe bleiben eigenständige Zustände.
