# NEXUS c’t Knowledge Hub

Lokale Archivsuche mit SQLite FTS5, einem HTML5-Dashboard als Web Component mit Shadow DOM, einem bedienbaren 3D-Themennavigator und einer lesenden MCP-Schnittstelle. Web-API und MCP verwenden denselben Python-Suchkern.

## Start unter Windows 11

Im entpackten Projektordner eine PowerShell öffnen. Python 3.12 muss installiert sein.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m ctarchive.api --db data/ct.sqlite --archive-root input
```

Danach `http://127.0.0.1:8787` im Browser öffnen. Die mitgelieferte Pilotdatenbank ist sofort nutzbar. Im öffentlichen Codepaket sind keine Magazindaten enthalten; dort zuerst eigene Dateien importieren.

Unter Linux/macOS entsprechen die Befehle `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt` und `.venv/bin/python -m ctarchive.api --db data/ct.sqlite --archive-root input`.

Das Programm bindet nur an die Loopback-Adresse. Es startet keine öffentlich erreichbare Freigabe und lädt keine Magazintexte automatisch aus dem Internet. Python-Abhängigkeiten werden bei der Installation aus dem Paketregister bezogen; der laufende Archivdienst benötigt keinen externen Dienst.

## Daten aufnehmen

Der Importer wird bewusst separat gestartet. Suchabfragen öffnen SQLite nur lesend; bei fehlender oder inkompatibler Datenbank wird ein Fehler gemeldet, keine neue leere Datenbank vorgetäuscht.

```powershell
.\.venv\Scripts\python.exe -m ctarchive.import_cli --db data/ct.sqlite --archive-root input import-csv private/CT_2026_INDEX.csv
.\.venv\Scripts\python.exe -m ctarchive.import_cli --db data/ct.sqlite --archive-root input import-pdf private/pilot_manifest.json
.\.venv\Scripts\python.exe -m ctarchive.import_cli --db data/ct.sqlite --archive-root input verify
```

Der CSV-Importer erkennt den Trenner und erhält die ursprünglichen Katalogzeilen. `record_id` ist die interne Identität. Lange Verlags-IDs werden separat als Zeichenketten gespeichert, auch wenn sie in der Quelle mehrfach vorkommen. Leere Quelltitel bleiben leer und werden als Datenqualitätsbefund ausgewiesen. Heftnummer und gedruckte Seitenzahlen werden nicht automatisch als PDF-Seiten ausgelegt.

Ein PDF-Manifest enthält `schema_version: 1`, einen relativen `source_file` unter dem freigegebenen Archivordner und eine Liste `articles`. Jeder Eintrag benötigt eine stabile `article_id` und einen expliziten, einschließlich beider Grenzen geltenden Bereich `pdf_start`/`pdf_end`, beginnend bei 1. Neue Einträge benötigen außerdem einen Titel; vorhandene IDs behalten ihre Katalogmetadaten. `record_type: "pdf_page"` bezeichnet einen Seitendatensatz, `record_type: "article"` einen tatsächlich zugeordneten Artikel. Gedruckte Seitenlabels werden optional in `pages_printed` und `printed_pages` getrennt dokumentiert.

Der Import prüft Pfade, berechnet SHA-256, hält Quellen und FTS5 atomar zusammen und ist bei identischen Eingaben idempotent. Ein späterer CSV-Import erhält den bereits zugeordneten PDF-Text. FTS5-Suchtext wird nach dem Import mit der Inhaltstabelle abgeglichen. Der Dateidienst prüft vor der Auslieferung erneut den SHA-256 der PDF.

Bei Bild-PDFs wird `needs_ocr` gesetzt; OCR ist in dieser Version nicht implementiert. Die Zustände `pdf_text`, `partial_text` und `no_text` beziehen sich auf die technische Textextraktion. Eine vollständig korrekte Lesereihenfolge, Tabellenrekonstruktion oder Artikelsegmentierung wird dadurch nicht behauptet. Ganze Hefte können zunächst seitenweise erfasst und einzelne Artikel anschließend durch ein geprüftes Manifest verbunden werden.

## Dashboard und Orbit

Das Dashboard bietet Metadaten-/Textsuche, Jahr-/Heft-/Rubrikfilter, den übernommenen NEXUS-Fokus, exakte Themenfilter, Pagination, Details, Quellenlinks, PDF-Seitensprünge, eine lokale Merkliste und CSV-Export der sichtbaren Trefferseite. JavaScript liegt in ES-Modulen, DOM und CSS der Oberfläche im Shadow DOM. Importierte Texte werden über DOM-Methoden ausgegeben, nicht als ausführbarer HTML-Code eingesetzt.

Der Orbit ist eine deterministische 3D-Projektion auf Canvas. Er lässt sich drehen und zoomen; Themen sind zusätzlich über eine zugängliche Liste auswählbar. Seine Kanten stehen für ausdrücklich benannte redaktionelle Suchregeln. Eine Zuordnung nennt das untersuchte Metadatenfeld und das gefundene Wort. Ein AEC-Anwendungsvorschlag ist als Vorschlag gekennzeichnet und kein Nachweis aus dem Magazin.

Die grafische Darstellung begrenzt die Zahl der Artikelknoten. Themenfilter durchsuchen den gesamten erfassten Suchbestand, bevor die Ergebnisliste paginiert wird. Die ursprüngliche NEXUS-Auswahl und die neue Themenklassifikation sind verschiedene Filter.

Ein zusätzlich erzeugter Einzeldatei-HTML-Snapshot funktioniert ohne Python. Er enthält verlinkte Metadaten und den Graph, keine Magazin-Volltexte. Er meldet ausdrücklich „Katalog-Snapshot“ und keine aktive MCP-Verbindung. Für die Volltextsuche und lokale PDF-Verweise wird der laufende Archivdienst gebraucht.

## API

| Route | Zweck |
|---|---|
| `GET /api/health` | API-/DB-Lesestatus; kein MCP-Verbindungsnachweis |
| `GET /api/stats` | Quellen, Heft-, Katalog-, Seiten- und Textabdeckung |
| `GET /api/issues` | Erfasste Hefte und Bestandszahlen |
| `GET /api/search` | `q`, `year`, `issue`, `section`, `coverage`, `nexus_only`, `domain`, `limit`, `offset` |
| `GET /api/article/{id}` | Metadaten und begrenzter Text; maximal 12.000 Zeichen |
| `GET /api/article/{id}/references` | Getrennte Druck-/PDF-Seiten, Quellenhash, Verweise |
| `GET /api/article/{id}/file` | Ausschließlich die registrierte, unveränderte lokale PDF |
| `GET /api/graph` | Themen- und Artikelausschnitt mit Ableitungsregeln |
| `GET /api/graph/{id}` | Kontext eines einzelnen Katalogeintrags |
| `GET /api/mcp/status` | Tatsächliche SDK-Werkzeugregistrierung, kein Client-Monitoring |

Suchbegriffe werden als normale Wörter behandelt, nicht als frei ausführbare SQL- oder FTS5-Ausdrücke. Grenzwerte und Seitenlimits werden serverseitig geprüft. Es gibt keine Import-/Schreibroute und keine frei übergebbaren Dateipfade in der HTTP-API.

## MCP zuletzt anschließen

Mit dem offiziellen Python-SDK `mcp==1.29.0` wurde diese Version geprüft. Dieses SDK enthält `mcp.server.fastmcp.FastMCP`. Das unabhängige Paket `fastmcp` ist eine andere Distribution und wird hier nicht zusätzlich benötigt.

STDIO starten:

```powershell
.\.venv\Scripts\python.exe -m ctarchive.mcp_server --db data/ct.sqlite --archive-root input
```

Ein lokaler MCP-Client startet diesen Befehl als Unterprozess. Sein Arbeitsverzeichnis muss der Projektordner sein, oder DB-/Archivpfade müssen absolut angegeben werden. Protokollausgaben auf stdout bleiben ausschließlich dem MCP-SDK vorbehalten.

Optionaler lokaler Streamable-HTTP-Transport:

```powershell
.\.venv\Scripts\python.exe -m ctarchive.mcp_server --db data/ct.sqlite --archive-root input --transport streamable-http --port 8766
```

Der Endpunkt ist dann `http://127.0.0.1:8766/mcp`. Auch hier gelten exakte Host-/Origin-Grenzen. Loopback-Bindung ist keine Benutzeranmeldung; ein weiterer lokaler Prozess läuft innerhalb derselben Geräte-Vertrauensgrenze.

Werkzeuge: `list_issues`, `search_articles`, `get_article`, `get_page_reference`, `get_topic_statistics`, `get_statistics`, `get_graph_context`. Artikelkontext ist außerdem als begrenzte MCP-Ressource verfügbar. Die tatsächlich registrierten Schemas sind im Dashboard abrufbar. Ein HTTP-Test dieser Suchfunktionen wird ausdrücklich als HTTP-Test ausgewiesen, nicht als MCP-Protokollnachweis.

## Browser-Erweiterung als Zugang

Die vorhandene Browser-Erweiterung eignet sich zum Lesen und Bedienen des auf demselben Rechner gestarteten Dashboards. Sie betreibt weder SQLite noch den Python-Importer und stellt durch die Browserbedienung allein keinen MCP-Server bereit. Ein vorhandener Browserzugang zu einer Quelle kann beim Prüfen der Quelle helfen; er wird nicht zu einem allgemeinen Dateisystem- oder Betriebssystemzugriff umgedeutet.

Die empfohlene erste Betriebsform ist deshalb: lokaler Dienst, normales Dashboard-Tab und bestehende Browser-Erweiterung. Eine zusätzliche eigene Erweiterung ist für diese Funktionen nicht erforderlich. File System Access API oder IndexedDB werden nicht als zweite maßgebliche Datenbank eingeführt. Merkliste und Oberflächenzustand können im Browser gespeichert werden; die Suchdaten liegen in SQLite.

Ein in der Cloud ausgeführter MCP-Client erreicht eine Benutzer-Loopback-Adresse nicht automatisch. Für ChatGPT beschreibt OpenAI einen Secure MCP Tunnel oder einen erreichbaren authentifizierten MCP-Endpunkt. Ein solcher Anschluss wurde hier nicht eingerichtet; seine Verfügbarkeit hängt vom konkreten Konto und Workspace ab.

## Prüfungen und Primärdokumentation

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Die Tests prüfen unter anderem Quellenidentität, unveränderte DB bei Lesen, FTS-Konsistenz, Wiederholungsimporte, PDF-Zuordnung, Pfadgrenzen, HTTP-Validierung sowie echtes MCP-`initialize`, Werkzeugentdeckung, Werkzeugaufrufe und Ressourcenlesen über STDIO. Der konkrete Laufbericht liegt dem ausgelieferten Paket bei.

- [Heise: Archivsoftware, ISO und content-Ordner](https://www.heise.de/Das-Heise-Archiv-Updates-FAQ-5037528.html)
- [Heise: Jahrgang 2026](https://www.heise.de/select/ct/archiv/2026)
- [SQLite FTS5: externe Inhaltstabellen und Integritätsprüfung](https://www.sqlite.org/fts5.html)
- [MDN: Shadow DOM und seine Grenzen](https://developer.mozilla.org/en-US/docs/Web/API/Web_components/Using_shadow_DOM)
- [FastAPI: Middleware](https://fastapi.tiangolo.com/tutorial/middleware/)
- [Offizielles MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [OpenAI: ChatGPT mit MCP verbinden](https://developers.openai.com/plugins/deploy/connect-chatgpt)
- [OpenAI: Secure MCP Tunnel](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels)

Das Projekt ist eine lokale Such- und Navigationsanwendung. Quellen, Originaltexte, Extraktionen, redaktionelle Klassifikationen und vorgeschlagene Engineering-Anwendungen bleiben nachvollziehbar getrennt.
