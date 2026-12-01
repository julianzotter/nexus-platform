---
name: LOKALE-LLM-RTX3080-NEXUS-AEC
version: "1.0"
role_id: ID03
timestamp: "2026-12-01T10:02:23+01:00"
status: RESEARCH_COMPLETED
registration_status: REGISTRATION_PENDING
tasks_done: "Uploadanalyse, Primärquellen, Bestand, gestufter Implementierungsplan"
tasks_open: "Zielgerät, Kontextbudget, Quellenqualität und RFEM-Pilot messen"
problems: "Kein Ausführungszugang zum Windows-Legion in diesem Lauf"
open_questions: "GPU-Variante und freie Ressourcen im Projektbetrieb"
result: "Windows-Messablauf und drei abnehmbare Entwicklungsstufen"
---
# Lokale Sprachmodelle auf dem Lenovo Legion für NEXUS-AI-AEC

## Entscheidung

Den Windows-PC mit RTX 3080, 32 GB RAM und Core i9 zunächst als Einzelplatz für quellengebundene Recherche, Werkzeugwahl und Berichtsentwürfe einsetzen. Ollama nativ auf Windows liefert Inferenz, AnythingLLM Desktop den Arbeitsbereich. Das bestehende NEXUS Local Backend ruft definierte Fachfunktionen auf. Ein Modell, ein aktiver Auftrag und 4.096 Kontexttoken sind der erste Messpunkt. Die Angaben zum Legion stammen vom Eigentümer. GPU-Variante, freie Ressourcen, Windows-Build, Treiber und Laufzeiten wurden auf diesem Gerät noch nicht ausgelesen. [Windows](https://docs.ollama.com/windows) · [GPU-Unterstützung](https://docs.ollama.com/gpu) · [Kontext](https://docs.ollama.com/context-length)

## 1 · Was auf dem PC die Leistung bestimmt

NVIDIA nennt für die Desktop-RTX 3080 10 oder 12 GB GDDR6X. Zur Laufzeit teilen sich Modellgewichte, Kontextcache, Rechenpuffer und die Windows-Grafikausgabe diesen Speicher. CAD, Desktop-Capture und andere GPU-Programme können die Reserve verschieben. Ein größeres Kontextfenster und gleichzeitig bearbeitete Anfragen erhöhen den Speicherbedarf. Die maximale Kontextlänge einer Modellkarte ist daher kein Zielwert für den Legion. Bei CPU-Offload Teile des Modells im System-RAM und die Geschwindigkeit mit der vollständig auf GPU geladenen Variante vergleichen. Der i9 und seine Speicherausstattung sind außerdem für Parser, SQLite, OCR, RFEM und Berichtslayout relevant. [NVIDIA](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3080-3080ti/) · [Ollama FAQ](https://docs.ollama.com/faq)

| Kandidat für denselben Referenzfall | Modellpaket laut Registry | Entscheidung für den Legion |
|---|---:|---|
| Qwen3 4B Instruct 2507, Q4_K_M | 2,5 GB | Vergleich für schnelle Extraktion, Router und Voice-Kommandos. Auf korrekte Einheiten und Tool-Argumente testen. |
| Qwen3 8B, Q4_K_M | 5,2 GB | Startmodell für deutschsprachige Quellenfragen, JSON-Ausgabe und Berichtstext. Erst 4k, anschließend 8k Kontext messen. |
| Qwen3 14B, Q4_K_M | 9,3 GB | Vergleich für anspruchsvollere Reviews. Bei 10 GB besonders wenig Reserve. Bei 12 GB volle GPU-Belegung am konkreten Kontext prüfen. |
| Qwen3 32B, Standardtag | 20 GB | Gewichte übersteigen den Speicher beider Desktop-Varianten. CPU-Offload ist denkbar. Für interaktiven Parallelbetrieb mit RFEM als letzter Vergleich sinnvoll. |

Die Werte sind Größen der veröffentlichten Pakete. Q4_K_M ist eine Quantisierung, die Gewichtsgrößen reduziert. Welche Auswirkung sie auf deutschsprachige Normzitate, strukturierte Ausgaben und Fehlerraten hat, entscheidet der eigene Testkorpus. Tags können wechseln. Modell-ID/Digest und Quantisierung je Lauf sichern. Ein 64-GB-RAM-Ausbau ist erst begründet, wenn Windows mit RFEM, Browser und lokalem Modell regelmäßig auslagert. Ein GPU-Wechsel ist dann begründet, wenn nachweislich benötigte Modellgröße oder Kontext trotz Optimierung dauerhaft am VRAM scheitern. SSD-Kapazität für mehrere Modellpakete, Parser-Zwischenstände und Vektorindex mitmessen. [Modellgrößen und Tags](https://ollama.com/library/qwen3/tags) · [VRAM und Parallelität](https://docs.ollama.com/faq)

### Reproduzierbare Windows-Messung

Ollama nennt Windows 10 22H2 oder neuer und für Windows einen NVIDIA-Treiber ab 551.61. Bei späteren Laufzeitversionen die aktuelle Windows-Anforderung heranziehen. Die folgenden PowerShell-Befehle sind ein Ablauf für das Zielgerät. Zunächst Bestand erfassen, anschließend bei installiertem, laufendem Ollama das Modell einmalig herunterladen. [Windows-Anforderungen](https://docs.ollama.com/windows) · [NVIDIA-SMI](https://docs.nvidia.com/deploy/nvidia-smi/index.html)

```powershell
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,BuildNumber,TotalVisibleMemorySize,FreePhysicalMemory
Get-Volume -DriveLetter C | Select-Object DriveLetter,Size,SizeRemaining
nvidia-smi --query-gpu=name,driver_version,memory.total,memory.used,memory.free --format=csv
ollama --version
ollama pull qwen3:8b-q4_K_M
ollama list
```

Messbeispiel für einen wiederholbaren API-Aufruf. Die Referenz extrahiert drei Werte aus synthetischem Text. Für Deutschzeichen verwendet der Request explizit UTF-8. „Kalt“ erst nach Entladen messen. Während eines zweiten Durchlaufs GPU-Belegung und Spitzenwert z. B. in einem zweiten Terminal mit `nvidia-smi -l 1` beobachten. In einem bereits genutzten Prozess vor dem Entladen einen laufenden Auftrag abschließen.

```powershell
$model = 'qwen3:8b-q4_K_M'
$body = @{
  model = $model
  prompt = 'Extrahiere aus diesem Satz: Stab S17 ist 4,25 m lang. Gib ausschließlich die Felder stab, laenge und einheit als JSON aus.'
  format = 'json'
  stream = $false
  think = $false
  keep_alive = '5m'
  options = @{ num_ctx = 4096; num_predict = 128; temperature = 0; seed = 42 }
} | ConvertTo-Json -Depth 5
1..4 | ForEach-Object {
  $r = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/generate' -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body))
  [pscustomobject]@{
    Lauf = $_
    Laden_s = [math]::Round($r.load_duration / 1e9, 3)
    Gesamt_s = [math]::Round($r.total_duration / 1e9, 3)
    PromptToken = $r.prompt_eval_count
    AusgabeToken = $r.eval_count
    AusgabeToken_s = if ($r.eval_duration -gt 0) { [math]::Round($r.eval_count * 1e9 / $r.eval_duration, 1) }
    Antwort = $r.response
  }
}
ollama ps
```

Sollinhalt ist Stab S17, Länge 4,25 und Einheit m. Die Zahl im JSON muss numerisch 4.25 sein. Das Beispiel prüft den Übertragungsweg und liefert erste Messwerte. Für den Leistungsvergleich zusätzlich Kurzfrage, reales Quellenpaket von ca. 3k Token und bei 8k Kontext eines von ca. 6k Token testen. Identische Eingaben, Ausgabelimits und Betriebsbedingungen verwenden. Kaltstart separat, Median der Warmläufe, Zeit bis zum ersten sichtbaren Token bei Streaming gesondert messen. Für den Lastvergleich einmal im Leerlauf, einmal mit typischer RFEM-/Browser-Sitzung messen. Im Laufprotokoll Modell-Digest, Backend-/Treiberstand, num_ctx, CPU/GPU-Anteil, Peak-VRAM, RAM/Paging, Temperaturen bei Dauerlast und JSON-/Quellengüte erfassen. Der kurze Prompt allein misst keine RAG-Leistung. [API-Felder](https://docs.ollama.com/api/generate) · [Strukturierte Ausgaben](https://docs.ollama.com/capabilities/structured-outputs)

## 2 · Befund aus Uploads und aktuellem Quellenvergleich

Ulrich Wolfs iX-Beitrag vom 21.03.2025 und der zugehörige Screenshot vergleichen Laufzeiten, Benutzeroberflächen und Workspace-Anwendungen in einer Matrix. Die Unterscheidung ist für NEXUS weiterhin wichtig. Einzelne API-Angaben sind inzwischen überholt. Open WebUI dokumentiert einen Chat-Endpunkt, Jan einen lokalen API-Server, AnythingLLM eine Workspace-API mit instanzbezogener Dokumentation unter /api/docs. LM Studio bietet lokale APIs und ist eine Alternative zu Ollama, wenn Modellvarianten über eine GUI verglichen werden sollen. Die NEXUS-Entscheidung ist, genau einen lokalen Inferenzdienst als Standard anzubinden. Weitere Oberflächen lassen sich später gegen dieselben Referenzfälle testen. [Heise/iX](https://www.heise.de/hintergrund/Sprachmodelle-lokal-betreiben-Fuenf-Tools-vorgestellt-10312843.html) · [Open WebUI](https://docs.openwebui.com/reference/api-endpoints/) · [Jan](https://docs.jan.ai/desktop/api-server) · [AnythingLLM](https://docs.anythingllm.com/features/api) · [LM Studio](https://lmstudio.ai/docs/developer)

Die NEXUS-Roadmap 3.2.1 sieht UI-01 als kanonische Anzeige und UI-02 als lokales Backend. Die dort aufgeführten Ports 8770, 8766 und 11434 sind Konfiguration. Die Roadmap ist vom 30.11.2026. Ihre damalige Beschreibung des Wrapper-PR und Gallery-Fehlers ist überholt: #184 und #194 sind inzwischen gemergt. Der AnythingLLM-Skill v0.2.0 liegt am überprüften Stand als Draft-PR #196 vor. Er dokumentiert Werkzeuge und ruft optional Börsendaten ab. Seine Tests belegen keine allgemeine EC- oder Windows-Zielabnahme. [Roadmap](https://docs.google.com/document/d/1tDF0auH5zyI_anjYC2ABATEBxMYpHV4R/edit) · [Wrapper](https://github.com/julianzotter/nexus-platform/pull/184) · [Gallery](https://github.com/julianzotter/nexus-platform/pull/194) · [Skill](https://github.com/julianzotter/nexus-platform/pull/196)

THON bringt für das Holzdach bereits DXF→neutrales Stabmodell, RFEM-5-RF-COM, SQLite-Runregister, EC5/EC3-Module, Three.js-Viewer sowie JSON-Import und CSV-Export mit. Die README beschreibt den Drive-Job als Bereitschaftsprüfung. Issue #15 ist offen und verlangt u. a. RF-COM auf einem lizenzierten Windows-Host, normbezogene Nachweise und geprüfte Ablage. Das Statusdokument nennt B14/Lastpfad als Hindernis für den Bemessungslauf. Deshalb zuerst am synthetischen Stab abnehmen und die offene Projektentscheidung getrennt nachführen. RFEM 6 ist ein möglicher zweiter Adapter mit eigener API und Authentifizierung. [THON README](https://github.com/julianzotter/THON-DLUBAL-RFEM/blob/main/README.md) · [Status](https://github.com/julianzotter/THON-DLUBAL-RFEM/blob/main/docs/STATUS.md) · [Issue 15](https://github.com/julianzotter/THON-DLUBAL-RFEM/issues/15) · [Dlubal RFEM 6](https://apidocs.dlubal.com/quick_start.html)

## 3 · Implementierung in drei abnehmbaren Schritten

| Schritt | Auf dem bestehenden System umsetzen | Abnahme und Liefergegenstand |
|---|---|---|
| 1 · Quelle bis Werkzeugaufruf | Windows-Messung ausführen. In AnythingLLM einen Testworkspace mit lokalem LLM und lokalem Embedder öffnen. Im Backend zuerst über Normteil, Ausgabe, Land, NA und Abschnitt im Quellenregister filtern. Danach Volltext/RAG für die Fundstellensuche nutzen. Ollama liefert ein JSON-Objekt, das gegen das Eingabeschema geprüft wird. | Ein positiver und ein negativer Test je Konfliktklasse: falsche Ausgabe, fehlender NA, Zahl ohne Einheit, unbestätigter Materialwert. Scope, Input-/Quellenhash, Fundstelle und Tool-Aufruf sind im Run-JSON lesbar. Fehlende Primärstelle sperrt den betroffenen Nachweis. |
| 2 · Ein Stab bis zum technischen Bericht | Einen synthetischen Einfeldträger mit konstantem EI, gelenkigen Lagern und gleichmäßig verteilter Last aus dem neutralen Modell an Python und RFEM übergeben. Projektadapter, ULS-Modul und SLS-Modul versionieren. Ergebnisse aus JSON in die bestehende HTML5/JS/CSS-Workbench und denselben Bericht rendern. | Geometrie, lokale Achsen, Abmessungen, Lastfälle und Kombinationen durch Rücklesen vergleichen. Reaktionen, Schnittgrößen und Verformung gegen Handlösung testen. ULS/SLS zusätzlich mit unabhängig gerechneten, normgebundenen Referenzwerten prüfen. Bericht mit Quellen, Einheiten, Ergebnisstatus, Git-SHA und Freigabezeile. |
| 3 · Review, Betrieb und Erweiterung | Lokaler Agent strukturiert, Rechenkern rechnet, separater Reviewer erhält Quellen und Ergebnis unabhängig. Ein Korrekturlauf übergibt nur die beanstandeten Felder. Bestehende GitHub Actions und NEXUS-Maintenance um dieselben Prüffälle ergänzen. Voice, Screensharing und RFEM 6 nach erfolgreicher Abnahme als Adapter anschließen. | Regression auf exakt geprüftem Commit. Nach planmäßig maximal zwei Korrekturen bleiben offene Differenzen zur Entscheidung sichtbar. Lokalen Run mit Pull Request, Testbeleg, versioniertem Drive-Artefakt und identischem SHA-256 verknüpfen. ID01 zeichnet fachlich ab. |

### Fachlicher Datenvertrag

Fall-ID, Quellen-ID mit SHA-256, Ausgabe, NA, Abschnitt/Seite, Gültigkeitsbereich, Eingabewert mit Einheit, Achse, Lastfall/Kombination, Grenzzustand, Modell-/Kernversion und Run-ID gehören zusammen. Rechenkerne können intern N/mm/MPa führen. Ein expliziter Adapter übersetzt die Einheiten der jeweiligen Schnittstelle. Prüffälle sind 1 kN/m = 1 N/mm und 1 kNm = 10⁶ Nmm. B550B ist als Werkstoff nur mit bestätigter Projektzuordnung einzusetzen. Ein LLM darf fehlende Klassen, Beiwerte oder Lastkombinationen nicht ergänzen. In Österreich Projekt-Normenliste und zutreffende nationale Festlegungen je Teil prüfen. Für die zweite Eurocode-Generation nennt das JRC den 30.09.2027 als spätesten nationalen Publikationstermin und den 30.03.2028 als Rückzugstermin widersprechender Normen. Das Datum allein legt für ein konkretes Projekt keine Fassung fest. [Nationale Umsetzung](https://eurocodes.jrc.ec.europa.eu/en-eurocodes-implementation/national-standards) · [JRC-Übergang](https://eurocodes.jrc.ec.europa.eu/second-generation-eurocodes)

Synthetische Referenz für den Solverabgleich: L = 4 m, q = 2 kN/m, EI = 10 000 kNm²; linear-elastische Euler-Bernoulli-Theorie, statische Gleichlast, Biegung um eine Achse, kein zusätzliches Eigengewicht. Sollbeträge je Auflager qL/2 = 4 kN, Feldmoment qL²/8 = 4 kNm, Durchbiegung 5qL⁴/(384EI) = 0,667 mm. Für den Vergleich Vorzeichen, Netzdichte und Schubverformungsoption dokumentieren. Eine reine Gleichgewichtsprüfung kann ein falsch gelagertes oder zu weiches Modell übersehen. ULS und SLS getrennt prüfen: z. B. Biegetragfähigkeit samt Stabilität nach Gültigkeitsbereich sowie Gebrauchstauglichkeit mit passender Kombination, Kriechanteil und projektspezifischem Grenzwert. Dieser synthetische Fall ist ein Mechaniktest. [Formelvergleich, Imperial College London, Tabelle D.2](https://www.imperial.ac.uk/media/imperial-college/faculty-of-engineering/mechanical-engineering/public/DandF-A4-PRINT-TEXT.pdf#page=72)

### Quellenretrieval und LLM-Evaluation

Für Formeln und Tabellen vollständigen Tabellenkopf, Fußnoten und Randbedingungen zusammen mit dem Wert sichern. Bei Scan/OCR zusätzlich die Originalseite für die Sichtkontrolle referenzieren. Reproduzierbar mit Abschnitt und Quellhash suchen, dann etwa 3–5 passende Abschnitte an den LLM übergeben. Vektoren und OCR sind neu erzeugbare Suchindizes. Projektbezogen autorisierte Normtexte verbleiben in der freigegebenen Ablage. Wenn die Evidence fehlt, führt der Lauf die konkrete Lücke auf. Forschung belegt, dass lange Kontexte relevante Information je nach Position unterschiedlich zuverlässig zugänglich machen. [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) · [ALCE zu Zitationsqualität](https://aclanthology.org/2023.emnlp-main.398/)

Für den Pilot 20 anonymisierte, vorab beantwortete Fälle vorschlagen: fünf Quellen-/NA-Fragen, fünf Tabellen-/Einheitenfälle, fünf Werkzeugaufrufe und fünf Negativfälle. Erfassen: Treffer der richtigen Primärstelle unter den ersten fünf Kandidaten, fachlich tragfähige Zitate je Behauptung, gültiges Schema, richtige Werkzeugargumente, numerische Abweichung je Größe sowie berechtigtes Abbrechen. Piloterfolg erfordert, dass alle kritischen Negativfälle stoppen und der deterministische Referenzsatz innerhalb vorab je Größe festgelegter Toleranzen liegt. Zeit und Qualität getrennt ausweisen. Ein Selbstdurchlauf des gleichen Modells dient der Korrektur. Ein unabhängiger Review braucht einen getrennten Prüfer mit eigenem Beleg oder eigener Rechnung.

### Module, Oberfläche und Betrieb

- **Codebase, Skills, Prompt-Base, Agent-Hub.** Vorhandene Registries verwenden. Je Werkzeug Eingabe-/Ausgabeschema, Version, zulässige Operation, Datenklasse und Code-Commit hinterlegen. Lokales MCP-Gateway stellt eng definierte Dienste bereit, z. B. Quellen lesen, Modell validieren, freigegebenen Rechenkern starten und Ergebnis lesen. Python-Fachkernel bleiben separat aufrufbar. Die identischen Run-Daten sind auch ohne Chat prüfbar. Ein ADK/SDK kann die Reihenfolge und begrenzte Review-Schleife ausführen. Auf der einzelnen GPU den lokalen LLM-Zugriff serialisieren. [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) · [ADK Workflow Agents](https://adk.dev/agents/workflow-agents/)
- **GUI und Import/Export.** Am vorhandenen Three.js-Stabmodell Geometrie, lokale Achsen, Lager und Lasten visualisieren. Klick auf eine Stab-ID zeigt Kombination, ULS/SLS-Ergebnis, Primärseite und Run-ID. Schema-geprüftes JSON ist der verlustfreie Austausch, CSV die tabellarische Ansicht. Für DXF/IFC-Roundtrip separat Stabzahl, Geometrie, Achsen, Einheiten und Zuordnung prüfen. Ein Template erzeugt HTML und PDF aus demselben freigegebenen Resultat. [Bestehende THON-Workbench](https://github.com/julianzotter/THON-DLUBAL-RFEM/tree/main/webui)
- **Dual Voice und Bildschirm.** Im ersten Schritt lokales STT, getrennte Sprecherkanäle oder Push-to-talk, LLM und lokales TTS koppeln. Gesprochene Fachwerte mit Einheit im Formular anzeigen und bestätigen. Beispiel: „Vier Komma fünf Kilonewton pro Quadratmeter“. Für echten Duplexbetrieb Unterbrechung der Sprachausgabe, Echo und Zeit von Sprechende bis Antwort messen. Optional Gemini Live für extern freigegebene Audio-/Bilddaten anschließen. Im Browser kurzlebiges Token vom Backend verwenden und die Bildschirmfreigabe pro Sitzung gezielt starten und beenden. Im Protokoll den tatsächlich genutzten Provider erfassen. [Lokales STT](https://github.com/ggml-org/whisper.cpp) · [Live API](https://ai.google.dev/gemini-api/docs/live) · [Kurzlebige Tokens](https://ai.google.dev/gemini-api/docs/ephemeral-tokens) · [Bildschirmfreigabe](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getDisplayMedia)
- **Drive, Git und Maintenance.** Google Drive für Desktop kann lokal spiegeln oder Inhalte streamen. Für den Pilot einen tatsächlich offline lesbaren, versionierten Quellensatz samt Hash sichern. Lokale Arbeitsdatenbank, laufendes RFEM-Modell und Git-Arbeitsbaum außerhalb gleichzeitig synchronisierter Ordner betreiben. Geschlossene Exporte mit festem Stand, Provider-Datei-ID und Rohbyte-Readback nach Drive übergeben. GitHub führt Code, Schemas, synthetische Fixtures und Reviewhistorie. PR-CI führt Parser-, Einheiten-, Solverreferenz- und Quellenregression aus. Ein vertrauenswürdiger lizenzierter Windows-Host führt RF-COM-Tests auf freigegebenem Commit aus. Bestehende Wartung prüft neue Quellrevisionen, Indexalter, Modell-Digest, Verfügbarkeit der Adapter, letzte erfolgreiche Ausführung und Restore eines Snapshots. Ein schlafender Legion liefert keine lokale Laufbestätigung. [Drive für Desktop](https://support.google.com/drive/answer/13401938) · [GitHub Runner](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners) · [GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) · [THON-Abnahmekriterien](https://github.com/julianzotter/THON-DLUBAL-RFEM/issues/15)

## Offener Nachweis

Dies ist ein Implementierungsplan und eine Quellenanalyse, Stand 01.12.2026. Ausgeführt wurden Quellenabgleich und Repository-Prüfung. Die Windows-Kommandos, GPU-Messung, Dual-Voice-Latenz und RFEM-Berechnung auf dem Lenovo stehen aus. Die Referenzwerte oben sind analytisch berechnet. Eine fachliche Projektfreigabe liegt außerhalb dieses Berichts.
