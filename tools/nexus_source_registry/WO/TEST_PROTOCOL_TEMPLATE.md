# NEXUS | Prüfprotokoll

Auftrag ______ · Lauf-ID ______ · UTC ______ · Bearbeiter ______ · Prüfer ______
Code-Commit ______ · SQLite-Version ______ · Register-ID ______ · Quellrevision ______
SHA-256 JSONL ______ · SHA-256 SQLite-Snapshot ______ · Prüfdateien ______

| ID | Prüfschritt und Soll | Ist | Status | Beleg / Abweichung |
|---|---|---|---|---|
| T01 | Register vor und nach dem Test bytegleich, Drive-Hash bestätigt | | NOT_RUN | |
| T02 | Schema und Feldtypen erfasst, C01 ok, C02 leer | | NOT_RUN | |
| T03 | Alle Originalzeilen und das Registerpräfix stimmen mit der DB überein | | NOT_RUN | |
| T04 | Identitäten vollständig und eindeutig oder Ausnahmen fachlich aufgelöst | | NOT_RUN | |
| T05 | Revisionen und Bytehash-Kandidaten nachgewiesen und geklärt | | NOT_RUN | |
| T06 | Wiederholung erzeugt keine Duplikate, defekte Eingabe bewirkt Rollback | | NOT_RUN | |
| T07 | Keine verwaisten Kanten, Wissensabschnitte über Quelle und Byteposition auflösbar | | NOT_RUN | |
| T08 | FTS5 vollständig und konsistent, Suchprobe mit bekanntem Treffer | | NOT_RUN | |
| T09 | N04 in richtigen Einheiten, zwei bytegleiche Ergebnisläufe, Negativtest bestanden | | NOT_RUN | |
| T10 | Sicherung zurückgelesen, Restore geprüft, getrennte Prüfung und Freigabe dokumentiert | | NOT_RUN | |

Statuswerte NOT_RUN, PASS, FAIL, BLOCKED. Ein technischer Erfolg erteilt keine fachliche Freigabe.

Abweichung ______ · Verantwortliche Person ______ · Wiederholungsbedingung ______
Unabhängige Prüfung ______ · ID01-Entscheidung ______ · Standard NO_RELEASE_GO
