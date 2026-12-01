---
name: GPT-MIGRATION-PRUEFSTAND
version: 1.1.0
ticket_id: WO-GPT-MIGRATION-20261111
dispatch_id: WO-GPT-MIGRATION-MANAGER-20261201
owner: ID01
role_id: ID03
executor: OpenAI Codex Work Mode
timestamp: "2026-12-01T15:10:28+01:00"
timestamp_utc: "2026-12-01T14:10:28Z"
registration_status: REGISTRATION_PENDING
ledger_id: null
status: PILOT_EXECUTED_REVIEW_OPEN
tasks: [MIG-01, MIG-02, MIG-03]
pruefstatus: "Technische Einzelbelege vorhanden. Fachfreigabe offen."
offene_fragen: "Fachfreigabe, fehlende Originalbelege und produktive Action-Endpunkte."
hash_scope: body_utf8_after_closing_frontmatter_lf
content_hash_sha256: "c35c2b7f855770e1e5dce35ba52e658b9cc74a25e1faaacb9249ac48d235c32e"
---
# Persönlicher GPT-Bestand und Migrationsprüfung

Im persönlichen Verzeichnis wurden 212 GPTs gezählt. Ursprünglich standen 193 zur Migration bereit, 17 waren Entwürfe und zwei trugen bereits eine Plugin-Verknüpfung. Vier native Übertragungen wurden in diesem Auftrag bestätigt. Der persönliche Bestand lautet damit 189 veröffentlichte GPTs mit ausstehender Migration, 17 Entwürfe und sechs migrierte GPTs. Ein aus geprüftem Editorstand erzeugter zusätzlicher Zielkandidat ist separat verzeichnet.

## Pilotbefunde

| Prüfpunkt | A · Rechner | B · Quellenrecherche | C · Bericht |
|---|---:|---:|---:|
| M1 Live-Editor gegen M2 strukturiertes Archiv, gleiche geprüfte Felder | 5/5 | 5/5 | 5/5 |
| M3 native Zielreferenzen, übereinstimmende Namen | 12/12 | 16/16 | 3/4 |
| Zusätzliche Referenzen in M3 | 0 | 0 | 10 |
| Golden-Fälle vollständig erfüllt, Original → Ziel | 0/6 → 1/6 | 2/6 → 2/6 | 4/6 → 3/6 |

M1 und M2 wurden je Pilot separat verarbeitet. M2 stammt aus einem archivierten Editorabzug. Die native M3-Zielrevision und der aktuelle Entwurf können sich unterscheiden. Eine zusätzliche, vierte native Rolloutprobe war ein reiner Instruktions-GPT. Der Inhalt blieb byteidentisch. Die beiden bereits vor dem Lauf migrierten GPTs wurden nicht erneut migriert.

Für A bleibt der Nachweis eines tatsächlichen Solverlaufs offen. Bei B fehlte in einer Zielantwort der geforderte spezifische Quellenverweis. Für C erzeugte der eigene Konverter einen getrennten privaten Kandidaten. Der Rohbytevergleich am heruntergeladenen Zielarchiv bestätigte alle vier ausgewählten Quelldateien und die Steuerdateien. Der Kandidat erfüllt 3/6 Golden-Fälle vollständig. Zu klären bleiben unter anderem das vertraglich festgehaltene JSON-Schema und der Prüfstatus im Ergebnisabschnitt. Die zwei GPTs mit Actions haben einen lokalen MCP-Kandidaten für elf Operationen. Die Backend-Anbindung und fachliche Abnahme stehen aus.

## Sicherung und Betrieb

Die persönlichen Quellarchive, Nachweise, Zuordnungen und der Projektbestand liegen eigentümergebunden. Das Portfolio-Register enthält 1.967 historische Knowledge-Verweise. Bei 583 Referenzen ist mindestens ein Drive-Kandidat aus Originalbytes gehasht, bei 417 fehlt ein Speicherort in den untersuchten Katalogen. Mehrdeutigkeiten sind einzeln gekennzeichnet. Die damaligen Uploadbytes des GPT-Editors stehen außerhalb der konkret ausgewiesenen Zielprüfungen nicht als Hashreferenz zur Verfügung.

Die Workbench wurde mit drei echten Konfigurationen durch den Konverter geprüft. Zusätzlich wurde der vollständige Browserablauf mit synthetischen Eingaben auf einem privaten GitHub-Runner in Chrome 158 geprüft. Die 18 fachlichen Fälle liefen mit echten GPTs und Plugins. Die Tests von Mikrofon, Bildschirm und produktivem Modell am Zielrechner stehen aus.

Zwei aktive, fachlich unterschiedliche stündliche Aufgaben prüfen im Wechsel zur vollen und halben Stunde Rollenmeldungen und die Integrität der Artefakte. Die Workorder steht für ID04 und ID06 bereit. Auf den direkt zugestellten Prüfauftrag hat Gemini keine fachliche Annahme abgegeben. Für Claude liegt noch kein eigener Empfangsbeleg vor. Formale Registrierung und fachliche Freigabe bleiben bei den vorgesehenen Rollen.

[Arbeitsauftrag und Review-Branch](https://github.com/julianzotter/nexus-platform/pull/197) · [Offizielle Frist und Übertragungsregeln](https://help.openai.com/en/articles/20001519-custom-gpt-retirement-and-migration-faq)
