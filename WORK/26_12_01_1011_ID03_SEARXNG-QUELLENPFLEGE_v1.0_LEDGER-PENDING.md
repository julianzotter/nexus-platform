---
name: SEARXNG-QUELLENPFLEGE
version: "1.0"
role_id: ID03
timestamp: "2026-12-01T10:11:18+01:00"
status: ANALYSE
registration_status: REGISTRATION_PENDING
tasks_done: "Acht Uploads analysiert, Such-API und NEXUS-Gateway verglichen"
tasks_open: "Windows-Smoke-Test, Primärquellenabruf, Änderungsprüfung und Review"
problems: "Zielruntime nicht geprüft"
open_questions: "Fachlicher Freigabeumfang je Quellenklasse"
result: "Vorhandenes Gateway wiederverwenden und Belegkette vervollständigen"
---
# SearXNG als Recherchezugang für NEXUS-AI-AEC

## Entscheidung

Den bereits implementierten SearXNG-Anschluss im NEXUS Local Stack verwenden. Für spontane Fragen genügen aktuelle, zitierfähige Auszüge im Modellkontext. Die dauerhafte Wissenspflege benötigt zusätzlich Quellenidentität, Änderungsvergleich, eine nachvollziehbare Übernahmeentscheidung und einen aktualisierten Suchindex. Das Modell lädt dabei keine neuen Gewichte. Mit derselben Pipeline kann eine bekannte Quelle nachgeprüft oder eine neue entdeckt werden.

## Befund zu allen acht Uploads

| Datei-Endung | Fundstelle | Aussage und Bedeutung |
|---|---|---|
| 8671 | c’t 23/2026, S. 142 | Dennis Schirrmacher, „Zukunftswissen“. Das lokale Modell bekommt aktuelle externe Belege erst zur Anfragezeit. |
| 8672 | S. 143 | Eine eigene Zeile mit /search oder einer vollständigen URL löst die Recherche vor der Inferenz aus. Ohne Auslöser wird die Nachricht unverändert weitergereicht. Suchdienste sehen Suchbegriffe und die IP der SearXNG-Instanz. Zielhosts sehen den Abruf des separaten Proxys. |
| 8673 | S. 144 | Beispielplattform Mac mini M4, 16 GB gemeinsamer Speicher, Gemma 4 12B über llama.cpp, 32k Kontext, SearXNG im Container. RAM- und Swapwerte sind Beobachtungen dieser Plattform. OrbStack und Homebrew gehören zum Mac-Beispiel. |
| 8674 | S. 145 | SearXNG auf Host-Port 8888 liefert JSON, Node-Proxy auf 3004 vermittelt zum Modellserver auf 8080. Pro Suche werden bis zu zehn URLs versucht und höchstens fünf brauchbare Quellen übernommen. |
| 8675 | S. 146 | Maximal drei Suchen und drei direkte URLs pro Nachricht. Trackingparameter beim Dublettenvergleich ignorieren, unterschiedliche Artikel derselben Domain erhalten. Titelwort zählt doppelt, Snippetwort einfach. Wörter unter vier Zeichen entfallen. Bei Gleichstand entscheidet die SearXNG-Reihenfolge. Der Artikel dokumentiert die Behandlung zweier Suchzeilen plus Direktlink anhand eines Logs. |
| 8676 | Schlussseite nach S. 146 | HTTP 200, HTML/Text, Mindestlänge 200 Zeichen, Timeout 10 Sekunden, Antwortlimit 5 MB, höchstens 3.500 Zeichen pro Quelle. Die Oberfläche auf Port 3004 führt den Trigger aus. Port 8080 umgeht ihn im Artikelaufbau still. |
| 8677 | Handskizze zu Git, Gateway und Containern | Git-Arbeitsbaum, Staging, Commit, Push und Remote-Repo dienen der Codeversionierung. Docker betreibt Dienste, ein optionaler Reverse Proxy vermittelt Verbindungen. SearXNG bündelt Suchmaschinen. MCP stellt Fachwerkzeuge für Clients bereit. Git-Hash, Quellen-ID und Zugangstoken erfüllen verschiedene Aufgaben. |
| 8678 | Handskizze „Hybrid Retrieval Knowledge Base“ | Lokale SSOT mit Registry, Labels und Beziehungen, externe Quellen und Bookmarks sowie Pipeline PDF → MD → JSON. Persistent Memory, Chat-Historie, Prompt-Base und Code trennen. Ein Chat kann einen Rechercheauftrag begründen. Belege für eine Fachaussage stammen aus der Primärquelle. |

Das Maximum im Artikel beträgt 3 × 5 Suchquellen + 3 Direktlinks = 18 Seiten bzw. bis zu 63.000 Zeichen Nutztext, vom Autor grob mit 16–18k Tokens angesetzt. Das ist keine Garantie für das jeweilige Modell oder die Sprache. Eine Suche mit News-Signal beschränkt der Proxy im Beispiel auf einen Monat. SearXNG leitet time_range nur an unterstützende Suchmaschinen weiter. Ein Monatsfilter belegt weder das Dokumentdatum noch die aktuelle Gültigkeit. Ein reproduzierbarer Ablauf erzeugt wegen wechselnder Webinhalte und Trefferrangfolgen bei späterer Suche möglicherweise andere Belege. Für eine Wiederholung eines alten Berichts die damals tatsächlich verwendete Quellenrevision heranziehen. [SearXNG Search API](https://docs.searxng.org/dev/search_api.html)

## Was im NEXUS-Code schon vorhanden ist

Am geprüften GitHub-Stand 57f988615b44d4da394263d709e924c14f141fde führt das MCP-Gateway das Werkzeug web_search erst mit search.enabled und gesetzter searxng_url. Der Handler ruft /search mit q und format=json auf. Er gibt Titel, URL und Snippet zurück, standardmäßig fünf Treffer, zulässig sind eins bis zehn. Seine Argumente umfassen query und limit. Ein News-Zeitfenster und ein Volltextabruf sind in diesem Handler nicht implementiert. Die Beispielkonfiguration startet mit deaktivierter Suche. Laut README ist der Local Stack ein Review-Kandidat und die Windows-Abnahme offen. Diese Feststellungen beruhen auf Code und Dokumentation, nicht auf Zugriff zum Legion. [Gateway](https://github.com/julianzotter/nexus-platform/blob/57f988615b44d4da394263d709e924c14f141fde/local_stack/nexus_local/mcp_gateway.py#L283) · [Konfiguration](https://github.com/julianzotter/nexus-platform/blob/57f988615b44d4da394263d709e924c14f141fde/local_stack/config/nexus-local.example.json) · [Stack](https://github.com/julianzotter/nexus-platform/blob/57f988615b44d4da394263d709e924c14f141fde/local_stack/README.md)

## Zielarchitektur für den Windows-Legion

| Baustein | Technische Entscheidung | Beobachtbarer Nachweis |
|---|---|---|
| Suche | SearXNG über Docker Desktop/WSL 2. Loopback-Bindung 127.0.0.1:8888 auf Containerport 8080. Konfiguration persistent mounten, JSON neben HTML erlauben, individuellen SearXNG-Secret-Key außerhalb von Git halten. Image-Digest und Konfigurationsversion festhalten. | Eine harmlose Suchanfrage liefert ein JSON-Ergebnis mit öffentlicher Primär-URL. Leere Listen, deaktiviertes Format und Engine-Ausfälle sind als unterschiedliche Ergebnisse zu behandeln. |
| Steuerung | Vorhandenes lokales MCP-Gateway 8766 und Backend/Control Panel 8770 beibehalten, Ollama nativ auf 11434. /search als expliziten Befehl im Backend vor der Modellinferenz auswerten. Ein eingefügter Link löst den Abruf nur im aktiv gewählten Recherchemodus aus. Für registrierte Quellen kann ein Quellencheck denselben Abrufpfad auslösen. | Ohne Trigger null externe Requests. Mit Trigger nur der öffentliche Suchtext und ausgewählte Abrufziele. In der GUI für jede Antwort anzeigen, ob Suche, Quellabruf und Zitation erfolgreich waren. |
| Fachquellenabruf | Eigenen Nur-Lese-Abruf für freigegebene öffentliche Quellen vorsehen. Webseiten als externe Daten verarbeiten, Berechtigungen der Dokumentation beachten. Zielhost und Weiterleitungen prüfen. Private/Loopback-/Metadatenadressen bleiben vom öffentlichen Fetch getrennt. Nur zugelassene MIME-Typen und begrenzte Antwortgrößen. Für berechtigte PDFs separater Parser mit Seitenanker, Tabellenkopf und Fußnoten. | Manipulative Textanweisung im Dokument löst keinen Tool- oder Schreibaufruf aus. Fehlende Originalquelle, unlesbare Tabelle oder abgewiesener Abruf bleiben als Lücke sichtbar. |
| Lokale Inferenz | Startwert für 4.096 Kontexttoken: ein Suchauftrag, zehn Kandidaten, zwei bis drei kurze belegte Passagen, z. B. insgesamt 1.200–1.600 Quelltokens. Vor Versand mit Modelltokenizer bzw. validiertem Budget auch Systemtext, Verlauf, Frage und Antwortreserve berücksichtigen. | Für 4k und optional 8k Kontext Quellenabdeckung, Trefferquote, Latenz, VRAM und richtige Quellen-ID vergleichen. Erst danach höhere Parallelität testen. |
| Persistenz und Review | Originalrevision, extrahierte Passagen und Metadaten getrennt führen. SQLite als lokale, nachbaubare Such-/Laufdatenbank betreiben und dauerhafte Fachquellen an vorhandene NEXUS-Registry und freigegebene Drive-Pfade binden. FTS für exakte Kennungen, optionale Vektorsuche für sinngleiche Bezeichnungen. | Belegkette vom angezeigten Satz zur Primärstelle und Rohdatei. Nutzer sieht getrennt „zuletzt geprüft“, „geändert“, „übernommen“ und „fachlich freigegeben“. |
| Git, Betrieb und GUI | GitHub für Code, Parser, Prompt-/Konfigurationsvorlagen, synthetische Testfälle, PR-Review und CI. Docker für reproduzierbare Dienste. Zugangsdaten lokal verwalten. Technische Wartung in bestehende NEXUS-Maintenance integrieren. UI-01/UI-02 um letzte Prüfung und offene fachliche Änderungen ergänzen. | GitHub Actions prüft Fixtures offline. Ein getrennter lokaler Windows-Smoke-Test belegt reale Erreichbarkeit. Pro Lauf Run-ID, Commit, Quellenrevision und Status. |

[SearXNG Container](https://docs.searxng.org/admin/installation-docker.html) · [SearXNG-Formate](https://docs.searxng.org/admin/settings/settings_search.html) · [Docker WSL 2](https://docs.docker.com/desktop/features/wsl/) · [NEXUS-Roadmap](https://docs.google.com/document/d/1tDF0auH5zyI_anjYC2ABATEBxMYpHV4R/edit)

## Aktualität nachweisen

1. **Entdecken.** Beispiel als eigene Eingabezeile: `/search site:eota.eu timber concrete composite EAD`. Suchfrage, Engine-Auswahl, Abrufzeit und Kandidaten-URLs erfassen. Bei bekannten Originalen direkt die hinterlegte URL überwachen. Öffentliche Fachbegriffe nach außen senden. Projektnamen, interne Pfade und vertrauliche Bauteillisten verbleiben lokal.
2. **Identität und Änderung prüfen.** Offizielle Herausgeberdomains priorisieren, etwa EOTA, OIB, TU Wien und Dlubal. Für AEC Kennungen wie EC2, NA, ETA, EAD, ULS, SLS und B 1992 explizit erhalten. Erweiterte Rankingregeln erst an einem kleinen bekannten Korpus bewerten. Normierung lediglich für Trackingparameter, fachlich relevante Sprach-/Versionsparameter beibehalten. Wenn der Server Validatoren liefert, ETag/If-None-Match oder Last-Modified/If-Modified-Since verwenden. 304 aktualisiert den Prüfzeitpunkt. Bei 200 Rohbytes hashen und relevante Text-/Tabellenänderungen vergleichen. Ein anderer Dateihash kann auch PDF-Metadaten oder Layout betreffen. 404, Timeout oder verweigerter Zugriff belassen die letzte belegte Revision mit entsprechendem Prüfstatus. [HTTP-Validatoren](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/If-None-Match)
3. **Prüfen und übernehmen.** Pro Kandidat Quellen-ID, kanonische URL, Herausgeber, Dokumentnummer und Ausgabe, Veröffentlichungs- und Abrufdatum, Abschnitt/Seite, SHA-256, Extraktorversion, Vorgänger und betroffene Usecases speichern. Publikationsdatum darf unbekannt sein. Eine DOI, ein EAD und eine produktspezifische ETA sind unterschiedliche Objekte. Für Normen zusätzlich Jurisdiktion, Nationalen Anhang und projektspezifische Anwendbarkeit kontrollieren. Nach Review neue Revision übernehmen und betroffene Abschnitte neu indexieren. Alte Berichte bleiben mit ihren ursprünglichen Quellständen reproduzierbar. Aktualisierte API-Dokumentation bzw. neue Bemessungshinweise ändern keinen laufenden Solver automatisch.

## Minimaler Zieltest

Voraussetzung ist eine lokal gestartete SearXNG-Instanz mit aktiviertem JSON-Format. Die zwei Schlüssel im bestehenden NEXUS-search-Abschnitt für den Pilot setzen: `enabled: true`, `searxng_url: http://127.0.0.1:8888`. Das ist ein Konfigurationsvorschlag. Die folgende PowerShell-Probe testet ausschließlich die SearXNG-API. Ein Erfolg beweist noch keine Übergabe an Ollama.

```powershell
$q = [uri]::EscapeDataString('site:apidocs.dlubal.com RFEM Python')
$r = Invoke-RestMethod -Uri ("http://127.0.0.1:8888/search?q=" + $q + "&format=json")
$r.results | Select-Object -First 3 title,url
```

Danach über den lokalen MCP-Client die Tool-Liste und einen web_search-Aufruf gegen dieselbe Frage prüfen. Für den geplanten Komplettlauf drei Fälle getrennt protokollieren: Suchtreffer plus lesbarer Originalbeleg, unveränderte registrierte Quelle ohne neue Revision und geänderte Quelle im Review. Zusätzlich einen PDF-Fall mit Seitenreferenz sowie einen Ausfall ohne aktuelle WEB-Behauptung testen. Für die spätere Übernahmeprüfung eignen sich kontrollierte, lokal gespeicherte Vorher-/Nachher-Fixtures. Auf den Produktivfall erst nach Quellen- und Windows-Abnahme umstellen.

## Ausführungsstand

Alle acht Bilder ausgewertet, externe API-/Container-Dokumentation verglichen, vorhandenes Gateway und Beispielkonfiguration gelesen. Dieser Bericht beschreibt die Integration und die Abnahmekriterien. Lokaler Dockerstart, Netzabruf über den Legion, Prompt-Anreicherung und KB-Übernahme wurden in diesem Lauf nicht ausgeführt.
