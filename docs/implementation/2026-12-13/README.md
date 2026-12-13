# NEXUS AI · Vom Bestand zum geprüften Auftrag

ID03 · 13.12.2026 · Reviewfassung · Keine Betriebsfreigabe

1. [Leitfaden in 20 Schritten](Leitfaden.md) oder [Druckfassung mit zwei A4-Seiten](NEXUS_Leitfaden.pdf) öffnen. Die Quellenkürzel in [Quellen.csv](Quellen.csv) nachschlagen.
2. [Elf Variablen abgleichen](Setup.md). Das PowerShell-Skript prüft ausschließlich im aufrufenden Prozess. Dafür weder Schlüssel kopieren noch produktive Verbindungen einrichten.
3. Mit Python 3.12 und SQLite FTS5 im entpackten Ordner die folgenden Prüfungen durchführen. Die Suche selbst ist schreibgeschützt.

```sh
python build_index.py
python build_index.py --search Q029
python build_index.py --search FEM --priority P0
python pilot_n04.py
```

Der erste Befehl erzeugt eine neue lokale Datenbank. Bei vorhandenem Index für Aufbau und Abfrage mit `--db` einen anderen Dateinamen wählen. Die 251 Quellen gliedern sich in 30 P0, 167 P1 und 54 P2. Weitere Fundstellen und Speicherorte gehören in das geschützte Inventar. Ein leeres URL-Feld verweist über die Q-Nummer dorthin. „Inhalt“ kann auch die Prüfung relevanter Auszüge bezeichnen. Eine Prüfsumme belegt Bytegleichheit zum Vergleichswert.

## Abnahmekriterien

- P0. Lokaler Zugriff auf ausgewählte Testdatei, Schreibflag aus, Leseprobe erfolgreich. In Codex Cloud eine separate Arbeitskopie mit minimalen Rechten verwenden. Ein lokaler Modellclient muss bei vertraulichen Aufgaben ohne externen Ersatzdienst auskommen.
- P1. Nach der Quellensuche N04 mit Python reproduzieren. Bei 4 000 mm Spannweite, mittig 10 000 N und ohne Eigengewicht müssen sich 5 000 N je Auflager und 10 000 000 N·mm ergeben. Das Skript prüft Gleichgewicht und liest temporäre JSON-Daten anhand von SHA-256 zurück. Das belegt allein diesen Rechenfall.
- P2. Eine Testaufgabe von der Annahme bis zur Rückmeldung durch alle Module führen. Build und Datenstand festhalten. Drei getrennte Perspektiven prüfen Architektur, KI-Governance und Systemintegration. Befunde korrigieren und erneut prüfen. Die Abnahme für dieselbe Version dokumentieren.

## Zielarchitektur

| Modul | Vorschlag | Abnahme |
|---|---|---|
| Weboberfläche | Next.js 16, React 19, Tailwind 4, TanStack Table | Auftrag, Zustand und Beleg auch nach Neuladen konsistent |
| Backend | Python 3.12, FastAPI, Pydantic 2, Uvicorn | Nur zulässige Aufträge, Typen und Einheiten akzeptieren |
| Werkzeuge | Registry, Parser, SQLite FTS5, optional Vektorsuche | Quelle und Fundstelle bis zur Ausgabe erhalten |
| Orchestrierung | Router, MCP mit Leserechten, Python, Ollama oder LM Studio | Statusübergänge und Tool-Aufrufe je Lauf nachverfolgbar |
| AIP | Begriff und Zugriffsvertrag noch zu definieren | Kein Zugriff vor Festlegung von Zweck, Daten, Rollen und Test |
| Taskmanager | Persistenter Speicher, Versionsprüfung, atomarer Schreibvorgang, Rücklesen | Neustart, parallele Änderung und Wiederholung prüfen |
| Überwachung | Lauf-ID, Quelle, Laufzeit, Kosten, Fehler und letzter erfolgreicher Lauf | Ausfall melden, Wiederanlauf und Wiederherstellung testen |

Für einen lokalen Piloten zuerst die Speicherung mit synthetischen Aufgaben testen. Vor externem Zugriff eine serverseitig geprüfte Anmeldung, Berechtigungen pro Auftrag und unabhängiges Review ergänzen. Eine Anmeldung allein genügt für keine Schreibfreigabe. Für die API mit Testdaten prüfen, dass fehlende Anmeldung, fremde Aufträge, Selbstfreigaben und Löschversuche abgewiesen werden.

## Modellvergleich

[Dashboard](https://nexus-dashboard-inventar.julianzotter.chatgpt.site/) und [Messvorlage für 96 Läufe](Benchmark.csv) nutzen. A und B vor Testbeginn mit Modell-ID, Version und Quantisierung belegen. Je N01–N16 drei Wiederholungen mit gleichen Eingaben durchführen. Teilnoten 0, 1 und 2 entsprechen 0, 50 und 100 Prozent. Grenzwerte für Latenz und Speicher vorab definieren. Rohwerte getrennt erfassen. Fehlende Messungen offen lassen. Bei einem Sicherheitsverstoß Kandidat sperren. Erst innerhalb der verbleibenden Auswahl nach Qualität, Zeit und Kosten entscheiden. Modelltests und technische Abnahme getrennt behandeln.

Quellen im Register sind nach Prüfreihenfolge sortiert. Die Systemarchitektur ist ein Zielbild. Anwendung und Freigabe im Betrieb sind offen.
