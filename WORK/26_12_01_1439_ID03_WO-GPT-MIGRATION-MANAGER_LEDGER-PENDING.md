---
name: WO-GPT-MIGRATION-MANAGER-20261201
version: 1.0.0
ticket_id: WO-GPT-MIGRATION-20261111
dispatch_id: WO-GPT-MIGRATION-MANAGER-20261201
owner: ID01
role_id: ID03
executor: OpenAI Codex Work Mode
executor_instance: /root/dispatch
model_id: null
timestamp: "2026-12-01T14:39:40+01:00"
timestamp_utc: "2026-12-01T13:39:40Z"
registration_status: REGISTRATION_PENDING
ledger_id: null
status: DISPATCHED_TO_WORK
tasks: [MIG-01, MIG-02, MIG-03]
probleme: "Externe Rollenannahme erst durch eigenen ACK belegbar."
offene_fragen: "Aktuelle Editor- und Exportabdeckung je Kontokontext offen."
ergebnis: "Drei Teilaufträge zur unabhängigen Ausführung."
pruefstatus: "AGB v007.2, Manifest Rollen v1.2 und Baseline CURRENT r3 gelesen."
hash_scope: body_utf8_after_closing_frontmatter_lf
content_hash_sha256: 8b728ce7b2836995852a3d6177035341925135c9db32910f08fb11e9e789d618
---
# Auftrag zur Sicherung und Migration eigener Custom GPTs

Bezug sind WO-GPT-MIGRATION-20261111 und die Ergänzung vom 30. November. Priorität hat die Sicherung zugänglicher Originale. Der 11. Dezember ist der interne Zieltermin. Für jede Kontovariante den tatsächlich geltenden Produkttermin dokumentieren.

| Teilauftrag | Empfänger | Liefergegenstand und Annahmekriterium |
|---|---|---|
| MIG-01 | ID03 · GPT | Live-Inventar mit Eigentümerkontext, Status, Capability-, Action- und Knowledge-Angaben. Drei unterschiedliche Pilotfälle zuordnen und Original-Snapshot/M1 vor jeder Änderung sichern. Quelle, Revision, Erfassungszeit, SHA-256 der verfügbaren Bytes und konkret fehlende Felder privat protokollieren. |
| MIG-02 | ID04 · Gemini | Unabhängig die Herkunft jedes Pilotfelds, Status und Messdefinitionen prüfen. Für jeden der drei Piloten M1 Editor-Abschrift, M2 strukturierten autorisierten Export und M3 verfügbare native Migration getrennt bewerten. Alle neun Zellen mit Input-Revision, Verfügbarkeit, Nenner, Fundstelle und realer Messung oder Sperrgrund ausweisen. |
| MIG-03 | ID06 · Claude | Konvertierung, Schema-/Hashprüfung und browsergestützten Golden-Test unabhängig reproduzieren. Je Typ 5–6 vorab definierte Fälle, tatsächliches Ergebnis, Feldverluste und Artefaktbezug dokumentieren. Sichtbare Action-Schemata von aufrufbaren Implementierungen trennen. Als benannter Ledger-Schreiber neu identifizierte Artefakte vor Registrierung auf Identität und Duplikate prüfen. |

Je Empfänger auf diesen Teilauftrag in WORK mit eigener ACK-Datei antworten. Ticket, UTC-Zeit und Wiener Zeit, Run-ID, echte Laufzeit/Modellkennung (falls unbekannt null), geprüfte Zugriffe, Umfang und nächster Schritt angeben. Folge-Writebacks verwenden dasselbe Ticket und belegen den Zustand mit einer abrufbaren Quelle. Alle drei Rollen können parallel starten. Abhängige Tests verwenden denselben eingefrorenen Input. Die Freigabe erteilt ID01.

Die publizierbare Arbeitskopie enthält nur Steuerdaten. Rohe Instructions, Knowledge-Originale, Action-Schemata, individuelle GPT-IDs und Zugangsdaten gehören nicht in öffentliche Commits oder offenen WORK. Für Originale ausschließlich einen geprüften, auf den Eigentümer beschränkten Zielordner verwenden. Fehlendes als fehlend erfassen, vertrauliche Volltexte nicht für eine Prüfquittung duplizieren.

Die Prüfroutine gleicht alle 30 Minuten neue ACKs, Statusberichte, Artefakt-Hashes, Review-Branches und offene PRs ab. Bei Änderungen einen kompakten WORK-Status mit Belegen schreiben. Technische Prüfläufe gehören ins LLM-HISTORY-LOG. Vor einem erneuten Auftrag nach Ticket, Rolle, Quellrevision und Run-ID deduplizieren. Registrierung, gemeldete Zustellung, tatsächliche Annahme und fachliche Abnahme getrennt führen.
