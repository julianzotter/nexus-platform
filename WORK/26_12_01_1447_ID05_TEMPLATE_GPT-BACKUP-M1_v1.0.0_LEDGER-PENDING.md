---
# === GPT-BACKUP M1 · 1 Datei je GPT · Ablage: _SECURE_REPOSITORIES/GPT-BACKUP/<gpt_id>_<slug>/backup_m1.md ===
template: TEMPLATE_GPT-BACKUP-M1
template_version: 1.0.0
gpt_id: "g-XXXXXXXX"            # aus URL chatgpt.com/g/g-XXXX-slug (Original-ID behalten)
gpt_url: ""
name: ""
slug: ""
owner_role: ID03                # ID03 = ChatGPT Private, ID02 = Business
status: published|draft         # draft = vor Migration veroeffentlichen (Nur ich)
visibility: only_me|link|store
last_used: ""                   # YYYY-MM-DD oder unknown
captured_at: ""                 # ISO-8601 Europe/Berlin
captured_by: ""                 # Rollen-ID + Runtime
method: M1                      # M1 manuell | M2 JSON-Export | M3 offizielle Migration
model_selection: ""             # geht bei Migration verloren -> festhalten
capabilities: {web: false, image: false, code_interpreter: false, canvas: false, apps: []}
actions_count: 0
knowledge_count: 0
triage: migrate|rebuild|retire|tbd
sha256_instructions: ""         # sha256 des Abschnitts INSTRUCTIONS (Bytes zwischen den Markern)
---

## DESCRIPTION
<Beschreibung aus dem Editor, 1:1>

## INSTRUCTIONS
<<<BEGIN_INSTRUCTIONS>>>
<Volltext 1:1 aus Configure > Instructions. Nichts kuerzen, nichts korrigieren.>
<<<END_INSTRUCTIONS>>>

## CONVERSATION_STARTERS
1. 
2. 
3. 
4. 

## KNOWLEDGE_FILES
| # | Dateiname (Editor) | Typ | Groesse | Original-Pfad/Drive-ID | sha256 | Status |
|---|---|---|---|---|---|---|
| 1 |  |  |  |  |  | ok / missing_original |

## ACTIONS
| # | Name | Auth-Typ (none/api_key/oauth) | Domain(s) | Zweck | Schema-Datei |
|---|---|---|---|---|---|
| 1 |  |  |  |  | actions/<name>.openapi.yaml |
Hinweis: Schema 1:1 aus dem Action-Editor kopieren. API-Keys/Client-Secrets NIE speichern, nur "SECRET_REDACTED".

## DATA_STRUCTURES (aus Instructions/Knowledge extrahiert)
| # | Name | Art (Tabelle/JSON/YAML/Schema) | Quelle (Zeile/Datei/Seite) | Kurzbeschreibung |
|---|---|---|---|---|

## ALGORITHMS (Rechenwege, Normbezug)
| # | Name | Norm/Teil (z. B. EN 1995-1-1 6.1.7) | Eingaben | Ausgaben | Quelle | deterministisch umsetzbar j/n |
|---|---|---|---|---|---|---|

## NOT_EXPORTABLE
- Modellwahl, Sharing-Einstellungen, Entwurfsversionen, interne Logs: <festgehaltene Werte oder "n/a">

## CHECK
- [ ] Instructions vollstaendig (Zeichenzahl Editor = Zeichenzahl Datei)
- [ ] alle Knowledge-Dateien gelistet, Originale abgelegt + sha256
- [ ] Actions-Schema gesichert, Secrets entfernt
- [ ] Golden-Prompts angelegt (golden/<gpt_id>.md)
