# NEXUS Source Registry

Python 3.12+ mit SQLite FTS5. Keine Python-Pakete erforderlich. Unter Windows im Verzeichnis dieses Moduls arbeiten. Das CLI verwendet relative Pfade zum aktuellen Ordner. Der CMD-Wrapper wechselt selbst ins Modulverzeichnis.

## Modell und Grenzen

Die lokale SQLite-Datenbank führt den Metadatenstand dieser Anwendung. Drive hält die Originaldokumente. Das vorhandene JSONL bleibt externes Ereignisregister. Die Anwendung schreibt dort nie. GitHub versioniert den Programmcode über neue Branches und Entwürfe. Der Betrieb ist für ein einzelnes vertrauenswürdiges Windows-Profil ausgelegt. Eine Mandantentrennung für Webzugriffe ist noch nicht implementiert.

| Tabelle oder View | Bedeutung |
|---|---|
| runs | Zeitpunkt UTC, SHA-256 der Eingaben und Länge des vollständigen Registerpräfixes |
| objects, history | Aktueller Datensatz je Typ und stabiler ID sowie Vorversionen mit Prüfsumme über kanonisch serialisierte Felder |
| ledger | Alle JSONL-Ereignisse mit Zeilennummer, Datei-ID, Revision und deklariertem Hashumfang |
| edges | Nachweise für ID-Treffer und gesonderte Kandidaten aus Byte-Hashes |
| facets, knowledge_links | Bezüge zwischen Objekten über Drive-ID, URL, Pfadkandidaten oder gemeinsame Fachbegriffe |
| sources, related, search_index | Quellenansicht, Quellbeziehungen und neu erzeugbarer FTS5-Index |

Originalbytes separat aufbewahren. Feldhash, gemeldeter Dokumenthash und Datenbankhash haben unterschiedliche Bezugsgrößen. Wiederholte ID-Ereignisse bleiben erhalten. ID_HASH_SEEN gilt auch für eine historische Revision. CHECK_REVISION verlangt eine Versionsprüfung. HASH_ONLY, Pfad und Thema begründen keine Identitätsgleichheit. UNLINKED bezeichnet eine fehlende Zuordnung im geprüften Stand. Ein fehlender Treffer beweist keinen Datenverlust.

## Aufbau und Nutzung

Zuerst die ausführbaren Tests mit synthetischen Daten starten. Die private Eingabeablage muss für einen Erstimport separat bereitstehen. Für eine vorhandene private Sicherung die Dateien im gleichen Verzeichnislayout wiederherstellen und mit verify prüfen.

~~~powershell
.\registry.cmd test
python -B -m nexus_source.ssot --db private/ssot.sqlite ingest private/input private/input/file-registry.jsonl
.\registry.cmd verify
python -B -m nexus_source.ssot --db private/ssot.sqlite search FEM
python -B -m nexus_source.ssot --db private/ssot.sqlite compare
~~~

Eingaben sind UTF-8. sources.csv enthält source_id, title, priority, url und optional filename, path, domain, reported_keyvalues, hash_reported, hash_scope. directories.csv enthält record_id, name, path. gpts.csv verwendet Semikolon mit Bereich, GPT-ID und GPT-Name. modules.json enthält die Arrays modules und cards mit id und title. benchmark.csv enthält case_id und case_title. Alle Zusatzfelder bleiben im JSON erhalten. Die Testdatei zeigt ein minimales Beispiel. Vor einem erneuten Import den aktuellen Registerstand verwenden. Ein historischer Export kann die Prüfung des bisherigen Präfixes nicht bestehen.

~~~sql
SELECT * FROM knowledge_links WHERE ident='Q001' LIMIT 20;
SELECT * FROM edges WHERE ident='Q001';
SELECT kind,count(*) FROM objects GROUP BY kind;
~~~

## Automatische Wartung

Die lokale private/sync.json enthält ledger (absoluter Pfad zur JSONL im Drive-Mount), dest (bereits angelegter privater Drive-Ordner) und marker (eindeutige Zielkennung). Diese Kennung muss in der Zieldatei registry-target.txt stehen. Vor Aktivierung die privaten Ordnerrechte in Drive prüfen. Die Kennung schützt vor Pfadverwechslung. Sie prüft keine späteren ACL-Änderungen. Bei Freigabeänderungen die Aufgabe sofort pausieren.

~~~powershell
.\schedule.ps1 -Mode Plan
.\registry.cmd sync
.\schedule.ps1 -Mode Install
.\schedule.ps1 -Mode Status
.\schedule.ps1 -Mode Pause
.\schedule.ps1 -Mode Resume
~~~

Alle 15 Minuten im angemeldeten Benutzerprofil mit Drive Desktop. Die Aufgabe prüft Eingaben, Registerpräfix, Fremdschlüssel, Datensätze, FTS und Snapshot. Bei unveränderten Daten bleibt die Revision stabil. Bei Änderungen importiert sie atomar und erstellt per SQLite Backup API einen Snapshot. Nur abgeschlossene Kopien gelangen mit SHA-256 im Dateinamen in den Zielordner. Die aktive DB bleibt lokal. Fehler führen zu einem Exitcode ungleich null. Beim nächsten Lauf wird die Sicherung erneut geprüft. Bei einer Registerumschreibung oder fehlenden Datensätzen den alten Stand erhalten und manuell klären. Keine automatischen Löschungen. Wachstum des Archivs und freien Platz regelmäßig überwachen.

private/heartbeat.json meldet den lokalen Lauf. MOUNT_VERIFIED bestätigt die Rücklesung im Dateisystem. Separat die Cloud-Prüfsumme und den Download über die API prüfen. Zur Wiederherstellung Aufgabe pausieren, Snapshot und vertrauenswürdigen SHA-256 vergleichen, in einen frischen privaten Ordner kopieren, verify und Suchprobe ausführen, Eingaben abgleichen und anschließend die Aufgabe wieder aktivieren.

## Upload und Pull Request

Für die optionale Drive-API ein kurzlebiges OAuth-Zugriffstoken als NEXUS_DRIVE_ACCESS_TOKEN nur im Prozess bereitstellen. Ziel ist ein eigener, ungeteilter Ordner. Für kleine Dateien bis 5 MB nutzt das CLI Multipart-Upload und liest die Bytes zurück. Der reguläre Windows-Sync benötigt kein API-Token.

~~~powershell
python -B -m nexus_source.publish drive FOLDER_ID private/snapshots/DATEI.sqlite
python -B -m nexus_source.publish --execute drive FOLDER_ID private/snapshots/DATEI.sqlite
python -B -m nexus_source.publish github OWNER/REPO nexus-registry-review-01
.\registry.cmd pr OWNER/REPO nexus-registry-review-01
~~~

Der letzte Befehl führt die Tests aus und veröffentlicht mit angemeldeter GitHub CLI auf github.com. Den Zielnamen ersetzen und nur ein eigenes geprüftes Repository verwenden. Zuerst die Ausgabe des Probelaufs mit den zulässigen Codepfaden kontrollieren. Die Liste enthält keine Eingabedateien oder Datenbanken. Vor jedem Push den Inhalt des Codes auf vertrauliche Angaben prüfen. Der Workflow erstellt auf Basis von main einen neuen Commit und eine neue Branch-Referenz, prüft alle Dateien am Commit und öffnet einen Draft-PR. Kein Force-Push, Merge oder automatischer Release. Bei einem Abbruch nach Ref-Erstellung den vorhandenen Branch prüfen und einen fehlenden Entwurf gezielt mit gh pr create --draft ergänzen.

## Einordnung in die bestehende Checkliste

WO-NEXUS-SOURCE-DISCOVERY-001 nutzt die Schritte 4 und 5. Quellen mit ID, Herkunft und Prüftiefe erfassen. WO-NEXUS-SSOT-RECONCILIATION-001 prüft die Schritte 4, 8 und 15 über compare und verify. WO-NEXUS-VERTICAL-SLICE-001 führt die Schritte 9, 10, 13 und 17 an einer verifizierten Handbuchrevision zusammen.

~~~powershell
python -B -m nexus_source.slice private/ssot.sqlite private/input/file-registry.jsonl private/input/Q029.md DRIVE_FILE_ID SHA256 private/run-001
~~~

Der Befehl öffnet SQLite lesend, gleicht alle Registerzeilen einschließlich der ursprünglichen JSON-Felder ab und trennt die Abschnitte N01 bis N16 nach Byteposition. N16 reicht bis zum Dateiende und kann weiteren Text enthalten. Er führt eine FTS5-Suche im Arbeitsspeicher aus und berechnet ausschließlich den statischen Referenzfall N04 aus den Angaben vor der Referenzantwort. Der Test bricht bei anderer Geometrie, geänderten Lasten oder falschen Einheiten ab. Die drei Ergebnisdateien werden nur in einem neuen Ordner angelegt. Eine Freigabe erfordert eigenständiges Review und die Entscheidung von ID01.

Referenzen zu [Drive Uploads](https://developers.google.com/workspace/drive/api/guides/manage-uploads), [Drive Downloads](https://developers.google.com/workspace/drive/api/guides/manage-downloads), [Git Trees](https://docs.github.com/en/rest/git/trees) und [Git References](https://docs.github.com/en/rest/git/refs).

## Isolierter WebUI-Import mit dem vorhandenen Kern

`nexus_source.webui` verbindet verifizierte Quellbytes und einen bestehenden P3-Inventarstand
mit genau diesem Registry-Kern. Der Adapter verwendet `ssot.connect`, `ingest`, `verify`,
`search` und `comparison`; Schema und produktiver Importpfad bleiben bestehen. Der neue
Ausgabeordner muss noch fehlen. Eine bestehende Datenbank kann nicht als Ziel gewählt werden.

Das Manifest enthält ausschließlich explizit eingefrorene Quellen. Jede Quelle braucht
Provider-ID, Original-URL, vollständigen SHA-256 und Bytegröße. P3 und der vollständige
Ledger-Snapshot werden ebenfalls vor dem Import gegen erwartete Hashes und Größen geprüft.
Der P3-Parser liest das Datenarray als JSON und führt kein HTML oder JavaScript aus.
Relative Pfade beziehen sich auf das Manifest. Erwartete Hashes müssen aus einem separat
verifizierten Bezug stammen; ein selbst berechneter Hash allein authentifiziert keine Quelle.

Manifeststruktur (Platzhalter durch verifizierte Werte ersetzen):

~~~json
{
  "schema_version": 1,
  "scope": "ISOLATED_WEBUI_SLICE",
  "release": "NO_RELEASE_GO",
  "sources": [{
    "provider": "gdrive",
    "provider_file_id": "VERIFIED_FILE_ID",
    "path": "original.html",
    "title": "Workbench",
    "source_url": "https://drive.google.com/file/d/VERIFIED_FILE_ID/view",
    "sha256": "REPLACE_WITH_COMPLETE_VERIFIED_SHA256",
    "size_bytes": 0,
    "reported_keyvalues": "DXF GLB; source-reported capabilities"
  }],
  "p3": {"path": "p3.html", "sha256": "REPLACE_WITH_VERIFIED_SHA256", "size_bytes": 0},
  "ledger": {"path": "file-registry.jsonl", "sha256": "REPLACE_WITH_VERIFIED_SHA256", "size_bytes": 0}
}
~~~

~~~powershell
python -B -W error::ResourceWarning -m unittest discover -s tests -v
python -B -m nexus_source.webui private/manifest.json private/new-run
python -B -m nexus_source.ssot --db private/new-run/core.sqlite verify
python -B -m nexus_source.ssot --db private/new-run/core.sqlite search DXF
python -B -m nexus_source.webui_view private/new-run/projection.json private/new-run/view.html
~~~

Der neue Testindex enthält alle fünf vom Kern verlangten Inventardateien. Nur die expliziten
Quellen sind befüllt; andere Inventartypen sind im definierten Testumfang leer. Das ist kein
vollständiger Produktionsbestand. Niemals diese Eingaben gegen eine produktive Datenbank
importieren. Die kopierte JSONL bleibt vollständig und wird nicht erweitert.

Der Import wird unmittelbar wiederholt und muss `UNCHANGED` liefern. Zwei neue Ausgabeordner
mit identischen Eingaben erzeugen dieselbe JSON-Projektion und denselben logischen Hash über
Objekte, Historie, Ledger, Beziehungen, Facetten und FTS. SQLite-Dateihashes dürfen wegen
separater Laufzeitstempel abweichen. Ein fehlgeschlagener Lauf kann einen unvollständigen
neuen Ordner hinterlassen; Erfolg verlangt die abschließende `evidence.json`. Fehlversuche
bleiben als Evidenz erhalten, ein Wiederholungsversuch verwendet einen neuen Ordner.

Exakte Providerreferenz, P3-Zeilenkennung, kanonische App-ID und fachliche Abnahme sind
getrennte Zustände. Auch bei `P3_EXACT_REFERENCE` bleibt `canonical_app_id` null. Widersprüchliche
Providerfelder, mehrdeutige URLs oder mehrere passende P3-Zeilen werden zurückgewiesen.
Gleichnamigkeit und Hashähnlichkeit bewirken keine App-Registrierung.

Die Offlineansicht verwendet die bestehende Golden-Slice-Darstellung mit aufklappbaren
Nachweisen. Sie enthält nur die explizite Projektion und startet die Quellanwendung nicht.
Suche und Reset funktionieren ohne Netzwerk; der Original-Link öffnet den Provider erst
auf Benutzeraktion. `NO_RELEASE_GO` bleibt sichtbar. Ein UI-Test prüft keine 3D-Funktion,
keine Windows-Laufzeit und keinen Engineering-Nachweis.

Der Ausgabeordner und seine SQLite-Datei enthalten private Ledgerdaten. Nur gezielt
bereinigte Projektionen und Nachweise dürfen in offene Kommunikationsordner gelangen.
Die Tests verwenden synthetische Quellen, einschließlich eines 860-Quellen-Imports. Dieser
Skalierungstest belegt keine Identitätsauflösung oder Byteprüfung von 860 Originalartefakten.
Für spätere Batches wird lediglich das `sources`-Array erweitert; unaufgelöste Originale
benötigen weiterhin separate Identitäts- und Freigabeentscheidungen.
