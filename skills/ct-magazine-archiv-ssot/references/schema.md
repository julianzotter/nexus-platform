# Normalisierter c't-Indexvertrag 1.0

Dieses Austauschschema ergänzt, ersetzt aber keine Originaldatei. Rohdaten separat erhalten. CSV als UTF-8 (BOM zulässig), Komma, Headerzeile; JSONL als ein Objekt pro Zeile. Null/Leerstring = unbekannt, niemals ein erfundener Platzhalter. Keine Listen in einer URL-Zelle.

## Identität und Quellenmanifest

`--sources` enthält je verwendeter Quellversion genau ein Objekt mit folgenden Pflichtfeldern:

| Feld | Regel |
|---|---|
| `source_id` | Nichtleerer stabiler String für genau diese Quellversion; beispielsweise `src:archive:v1`. |
| `source_kind` | `pdf`, `md`, `xlsx`, `csv`, `jsonl`, `fuse`, `html`, `photo` oder `web`. |
| `source_sha256` | 64 Hexzeichen des Originals bzw. des gespeicherten Webbelegs; aus Bytes berechnen, nicht aus Modelltext. |
| `source_locator` | Tatsächlich aufgelöste Datei-/Providerreferenz; nicht bloß ein angenommener Laufwerkspfad. |

Optionale Manifestfelder wie Dateigröße, Originalname und Versionskennung erhalten. Doppelte `source_id` sind auch bei gleichem Hash fehlerhaft. Bei neuen Bytes eine neue Quellversion/ID anlegen; Beziehungen zur Vorgängerversion extern dokumentieren. Gleiche Hashes verschiedener legitimer Speicherorte nicht automatisch verwerfen.

## Gemeinsame Indexfelder

| Feld | Regel |
|---|---|
| `schema_version` | Exakt `1.0`. |
| `record_id` | Eindeutiger stabiler String innerhalb des Exports. |
| `record_type` | Einer der unten definierten fünf Typen. |
| `source_id`, `source_kind`, `source_sha256` | Müssen zu einem bekannten Manifestobjekt passen. |
| `source_locator` | Konkrete Nachweisstelle, z.B. Blatt/Zelle, MD-Abschnitt/Zeilen, PDF-Seite oder gespeicherter Webbefund. |
| `evidence_status` | `EXTRACTED`, `OCR_REVIEWED`, `LIVE_CHECKED`, `DERIVED` oder `UNVERIFIED`; gilt relativ zur angegebenen Quelle. |
| `priority` | `P0`, `P1`, `P2`, `P3` oder `UNRANKED`. |
| `priority_basis`, `priority_reason` | Bei P0-P3 exakt `EDITORIAL` und konkrete Begründung; keine Confidence-Angabe. |
| `url_status` | `NONE`, `OBSERVED`, `CANDIDATE` oder `VERIFIED`, abhängig vom Typ. |

Bei einem aus einem alten Index extrahierten Eintrag bedeutet `EXTRACTED` nur: dort vorhanden. Es beweist weder den Artikelvolltext noch die heutige URL-Erreichbarkeit. `LIVE_CHECKED` ausschließlich im separaten, belegten `redirect_verified`-Datensatz verwenden. Beobachtete Soft-/Externlinks verlangen `EXTRACTED` oder `OCR_REVIEWED`; bloß hergeleitete Codes nicht als Beobachtung ausgeben.

## Typen und Linkgrenzen

| `record_type` | Inhalt / Pflichtzusätze |
|---|---|
| `article` | `title` erforderlich; optional eine in der Quelle beobachtete `url` mit `url_status=OBSERVED` und `evidence_status=EXTRACTED` oder `OCR_REVIEWED`, sonst `url_status=NONE`. `DERIVED`/`UNVERIFIED` bei Artikeln mit URL nicht zulassen; ohne URL bleibt `DERIVED` zulässig. Nicht bekannte Titel in einer separaten Prüfliste belassen. |
| `article_url_candidate` | Konstruierte `url`, `url_status=CANDIDATE`, `evidence_status=DERIVED`, `article_record_id` auf einen Artikel im selben Export. |
| `softlink_observed` | In einer Quelle beobachtete `url`, `url_status=OBSERVED`, `softlink_code`; Artikelbezug optional, solange Zuordnung offen. |
| `redirect_verified` | Beobachtete Ziel-`url`, `url_status=VERIFIED`, `evidence_status=LIVE_CHECKED`; `redirect_from`, `softlink_code`, `checked_at`, `http_status`, `verification_evidence` erforderlich. |
| `external_reference` | In einer Quelle beobachtete externe `url` mit `OBSERVED`; z.B. Tool, Repo, historischer PDF-Download. Kein Artikelvolltextstatus daraus ableiten. |

Für Kurzlinks und `redirect_from` exakt `https://ct.de/` plus vier unveränderte ASCII-Buchstaben/Ziffern verwenden. Keine Query, kein Fragment, kein Port, keine Zugangsdaten. `cd.de`, `www.ct.de`, ähnliche Domains und Utility-Pfade wie `/abo` sind keine Softlinks dieses Vertrags. Sie nicht automatisch korrigieren. URLs anderer Typen müssen absolute HTTP(S)-URLs ohne Zugangsdaten oder Leer-/Steuerzeichen sein.

`redirect_verified` bedeutet: Start und Endziel wurden mit Beleg beobachtet. `http_status` ist der finale 2xx-Status; `checked_at` ist ISO-8601 mit Zeitzone. `verification_evidence` verweist auf den gespeicherten Prüfbeleg. Der Validator kontrolliert nur die Angaben, führt aber keinen HTTP-Request aus. Eine Homepage, Consentseite oder Loginseite ist trotz 200 kein bestätigter Artikelbezug; Zielidentität zusätzlich redaktionell prüfen. Eine gesperrte/fehlgeschlagene Zielauflösung im Prüfprotokoll statt als verifiziert erfassen.

## Optionale bibliografische Felder

- `year`, `issue`: positive Ganzzahlen, nur bei Quellenbeleg.
- `printed_page`: positive gedruckte Seite oder inklusiver Bereich wie `160-165`; keine Gleichsetzung mit PDF-Seitenindex.
- `pdf_page`: positive 1-basierte Ganzzahl; für `source_kind=pdf` erforderlich.
- `article_id`, `html_id`: ausschließlich Strings aus Ziffern, nie numerische Spreadsheet-Werte/Fließkommazahlen.
- `article_record_id`: falls gesetzt, Verweis auf einen `article` im selben Export; leere Zuordnung heißt ungeklärt, nicht „kein Zusammenhang“.
- `subtitle`, `author`, `keywords`, `nexus_usecase`, `original_priority`, `notes`: optionale Textfelder. Priorität und NEXUS-Usecase als redaktionelle Interpretation kennzeichnen.

Ein Ursprung kann mehrere Artikel, ein Artikel mehrere Links und ein Kurzlink mehrere Artikelvorkommen haben. `record_id` unterscheidet die Nachweisdatensätze; `html_id` ist eine zusätzliche Originalkennung. Keine Eins-zu-eins-Beziehung aus Heft+Seite erzwingen.

## Prüfung und Ausgabe

`python scripts/validate_index.py --index INDEX.jsonl --sources SOURCES.csv`

Der Validator liest beide Dateien, prüft Manifestbezüge, doppelte IDs, Seitentypen, URL-Syntax, Kurzlinkdomain und Evidenz-/Statuskombinationen. Er meldet tatsächliche Datensatzanzahlen und Fehler, ändert keine Eingabe und ruft kein Netzwerk auf. Er ist kein Parser für PDF/XLSX/fuse, kein Lizenzprüfer und kein Beweis der redaktionellen Richtigkeit. Quellenhashes werden mit dem Manifest verglichen; eine Prüfung gegen Originalbytes muss vorab erfolgen.

Vor Veröffentlichung private Quellenpfade, Konten, vertrauliche Notizen und lizenzierte Volltexte entfernen. Die freigegebene öffentliche Ableitung mit eigener Quell-/Versionsidentität führen; ein privates Manifest nicht blind mitkopieren.
