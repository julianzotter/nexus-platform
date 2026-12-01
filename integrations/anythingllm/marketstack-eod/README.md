# AnythingLLM Werkzeughilfe + Marketstack EOD · 0.2.0

## Start in Desktop oder Docker

1. ZIP entpacken und den gesamten Ordner `marketstack-eod` in `plugins/agent-skills/` im AnythingLLM-Speicherverzeichnis ablegen. Unter Docker ist das der Hostordner des Storage-Volumes. Direkt im Zielordner `marketstack-eod` müssen `plugin.json` und `handler.js` liegen.
2. AnythingLLM neu laden. Unter Agent Skills **AnythingLLM Werkzeughilfe + Marketstack EOD** aktivieren. Nur für Kursabfragen den eigenen Schlüssel in `MARKETSTACK_API_KEY` eintragen und speichern. Eine bereits offene Agentensitzung mit `/exit` beenden. Das ausgelieferte Paket enthält keinen Schlüssel. Konfigurierte lokale Plugin-Dateien können Zugangsdaten enthalten. Zur Weitergabe das unveränderte ZIP verwenden.
3. Ohne Schlüssel starten: `@agent Welche AnythingLLM-Werkzeuge stehen im Katalog?` oder `@agent Wie werte ich auf Windows eine Besprechung mit einem lokalen Modell aus?`
4. Für Börsendaten im Workspace eingeben: `@agent Hole die letzten verfügbaren Schlusskurse für AAPL und MSFT. Zeige Ticker, Handelstag, Börse, Währung und Schlusskurs. Melde fehlende Werte.` Für ein bestimmtes Datum: `@agent Hole den Schlusskurs von AAPL am 2. Januar 2025.` Für die Abnahme den Tool-Aufruf und die zurückgegebenen Kurse im Agentenlauf prüfen.

## Werkzeugauskunft

Der lokale Katalog umfasst 17 Themen. Für eine Übersicht ruft der Agent diesen Skill mit `{"topic":"index"}` auf, für eine konkrete Anleitung z. B. mit `{"topic":"meeting"}`. Jeder Eintrag enthält Einsatzbereich, Bedienweg, Datenfluss und Herstellerquellen. Die Auskunft greift auf mitgelieferte Daten zu. Aufnahmen, Browserimporte, Telegram-Kopplung und Jobs werden in den jeweiligen AnythingLLM-Funktionen bedient. Der Chat, der die Auskunft anfordert, verwendet weiterhin den gewählten LLM-Provider.

## Datenvertrag für Börsendaten

Der Skill sendet Ticker, optional das Datum und den lokalen Marketstack-Schlüssel ausschließlich per HTTPS an api.marketstack.com. Ein Abruf ohne Datum nutzt /v2/eod/latest. Ein expliziter Handelstag nutzt /v2/eod mit identischem date_from und date_to. 1 bis 100 unterschiedliche Ticker je Aufruf, abhängig von Datenabdeckung und Tarif. Keine automatischen Wiederholungen. Das Ausgabefeld close ist der unbereinigte Schlusskurs je Börse. Der Handelstag stammt vom Anbieter. Die Währung bleibt null, wenn der Anbieter sie nicht liefert. Bei fehlenden Daten bleiben die betroffenen Symbole unter missing sichtbar. Für Wochenenden wird kein Ersatzkurs eines anderen Tages verwendet.

## Vorhandenen No-Code-Flow verwenden

Der im Auftrag angegebene MintplexLabs-Flow hat den Importcode `allm-community-id:agent-flow:2BCXtC9eFf2kHFvyM61D`. Dieser Code gehört zur vorhandenen Hub-Vorlage. In das Community-Hub-Importfeld einfügen. Vor Eingabe eines Schlüssels im API-Block des importierten Flows das Protokoll auf HTTPS stellen und die Ticker-Variable kontrollieren. Die Hub-ID wurde aus der Nutzervorlage übernommen. Diese paketierte Eigenentwicklung wird über den Skillordner installiert.

## Optionales lokales GGUF-Textmodell

Desktop: Im LLM-Provider unter „Import custom model“ eine GGUF-Datei für Textgenerierung wählen, anschließend Modell auswählen und speichern. Für Docker/Web das Modell in Ollama oder LM Studio laden und den entsprechenden Provider in AnythingLLM konfigurieren. Ein bestehendes Workspace-Modell kann den Skill ebenfalls aufrufen. Ein Ausführungstest mit dem gewählten Modell bestätigt die Werkzeugwahl.

## Offline-Test

Ab Node.js 18 im Skillordner `node --test test/handler.test.js` ausführen. Die Tests simulieren den HTTP-Dienst. Für die Funktionsprüfung in AnythingLLM ist ein gültiger Marketstack-Schlüssel erforderlich.

## Primärquellen

- [Installation von Agent Skills](https://docs.anythingllm.com/agent/custom/developer-guide)
- [Manifest](https://docs.anythingllm.com/agent/custom/plugin-json) und [Handler](https://docs.anythingllm.com/agent/custom/handler-js)
- [Marketstack v2](https://docs.apilayer.com/marketstack/docs/api-documentation) und [EOD-Beispiele](https://blog.apilayer.com/stock-data-api-guide-how-to-get-real-time-and-historical-stock-prices-using-rest-endpoints/)
- [Community-Hub-Import](https://docs.anythingllm.com/community-hub/import) und [GGUF-Modellimport](https://docs.anythingllm.com/import-custom-models)
