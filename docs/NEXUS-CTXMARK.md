# nexus_ctxmark – Kontext auslagern statt zusammenfassen

Status: KANDIDAT, v0.3. Zwei Reviews durch frische Claude-Instanzen (12 Befunde, alle behoben). ID04 hat am 17.12.2026 die Zahlen dieser Seite geprüft, die Befunde sind eingearbeitet. Code-Prüfung durch ein fremdes Modell (ID02, ID03) und Gegenbelege (ID05) sind offen. Keine technische Freigabe.

Lange Markdown-Quellen werden in Blöcke zerlegt, gehasht und durch Zeiger (`d1.s3`) ersetzt. Ein neuer Run lädt nur den Checkpoint und die nötigen Zeiger. Der Originaltext kommt byte-genau zurück; weicht ein Hash ab, bricht das Werkzeug ab. Getestet an 5 echten Dokumenten und 200 Zufallsdateien.

```text
python tools/nexus_ctxmark.py ingest STORE datei.md ...
python tools/nexus_ctxmark.py verify STORE          # gibt den Anker aus
python tools/nexus_ctxmark.py find   STORE "Begriff"
python tools/nexus_ctxmark.py load   STORE d1.s3
python tools/nexus_ctxmark.py plan   STORE 54000    # Runs, je 60 % des Budgets
```

- Den Anker in den Checkpoint schreiben und im Folge-Run als `NEXUS_CTX_ANCHOR` setzen. Nur dann fällt auch eine koordinierte Fälschung auf. Ein leerer Anker blockiert.
- Den Store nicht ins Repo legen. Er enthält Originaltexte.
- `find` ist exakte Stichwortsuche. Auswahl nach Relevanz macht `mcp_bridge/ctx_router.py`.

## Token-Regel (ID01, 16.12.2026)

Exakt mit dem Tokenizer des Zielmodells zählen. Geht das nicht: 1 Token je UTF-8-Byte als sichere Obergrenze. `Bytes/3,3` nicht mehr für Budgets verwenden; die Schätzung lag bei 160 von 386 Markdown-Dateien dieses Repos (41 %, nur Dateien ab 2.000 Byte, Stand `3e2d0f63`) zu niedrig (gemessen mit `o200k_base`).

`nexus_ctxmark` zählt mit `o200k_base`, falls `tiktoken` installiert ist, sonst mit der Obergrenze. Für Claude und Gemini ist `o200k_base` nur eine Näherung; dort Reserve lassen.

## Messung und Grenzen

| Größe | Ergebnis |
|---|---|
| Rekonstruktion | 5 von 5 Quellen byte-genau |
| LV-Positionen exakt gefunden | 100 von 100 (Stichprobe aus 706) |
| Token je Frage | 730 statt 89.040 |
| Getrennter Run nur mit Checkpoint | 12 von 12 richtig (n = 1, v0.1) |

Der getrennte Run verbrauchte insgesamt 106.127 Token bei 4 Werkzeugaufrufen (Angabe der Laufzeitumgebung), obwohl sein Checkpoint nur 355 Token hatte. Wie viel davon Startlast ist, wurde nicht gemessen. Getrennte Runs lohnen sich daher voraussichtlich nur für große Pakete. Unscharfe Suche und parallele Zugriffe sind ungetestet. Windows ist nur simuliert geprüft (cp1252, Zeilenenden), nicht auf einem echten Rechner.

Idee: Context Bookmarking, https://arxiv.org/abs/2612.12493 (Preprint).
