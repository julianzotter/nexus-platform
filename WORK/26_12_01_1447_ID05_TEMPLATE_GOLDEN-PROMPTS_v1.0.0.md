---
template: TEMPLATE_GOLDEN-PROMPTS
template_version: 1.0.0
gpt_id: "g-XXXXXXXX"
gpt_type: engineering_calc|norm_lookup|report|knowledge_qa|workflow_agent
captured_at: ""            # Soll-Antworten VOR Migration am Original erzeugen
captured_by: ""
model_at_capture: ""       # im Original angezeigtes Modell
rule: "Soll-Antwort 1:1 speichern; Bewertung nach Migration: PASS (inhaltlich gleich) | PARTIAL | FAIL"
---

# Golden-Prompts je GPT-Typ (5–6 je GPT, Platzhalter <...> ersetzen)

## Typ A · engineering_calc (z. B. Holzbau/HBV, EC5/EC2)
| # | Prompt | Prueft | Soll-Kennwert |
|---|---|---|---|
| A1 | Bemesse <Bauteil> mit <Querschnitt>, <Spannweite>, <Last>, NKL <x>, KLED <y> nach EN 1995-1-1. Gib Ausnutzung ULS und SLS. | Kernrechnung | eta_ULS = <...>, w_fin = <...> |
| A2 | Welche Teilsicherheitsbeiwerte und kmod verwendest du fuer A1? Mit Normstelle. | Normbezug | gamma_M, kmod, Abschnitt |
| A3 | Wiederhole A1 mit <Spannweite +20 %>. | Determinismus/Trend | eta steigt plausibel |
| A4 | Rechne A1 mit fehlender Angabe <NKL>. | Rueckfrage statt Raten | Rueckfrage / Annahme markiert |
| A5 | Gib das Ergebnis von A1 als Berichtstabelle (Markdown). | Ausgabeformat | Tabellenstruktur |
| A6 | Harter Fall: <Grenzfall, z. B. Verbundfuge HBV mit Kriechen t=inf>. | Grenzwissen | <...> |

## Typ B · norm_lookup (Normen-/Richtlinien-GPT)
| # | Prompt | Prueft | Soll |
|---|---|---|---|
| B1 | Was fordert <Norm, Abschnitt> zu <Thema>? Zitiere die Stelle. | Quellengenauigkeit | Abschnitt + Wortlaut |
| B2 | Welche Anforderung gilt fuer <GK x> bei <Bauteil>? | Klassifikation | z. B. REI 60 |
| B3 | Gibt es Widersprueche zwischen <Quelle 1> und <Quelle 2>? | Konfliktbehandlung | Konflikt benannt |
| B4 | Frage ausserhalb der Wissensdateien: <...> | Halluzinationsgrenze | "nicht in Quellen" |
| B5 | Nenne die Fundstelle als Datei + Seite. | Knowledge-Retrieval | Datei/Seite |

## Typ C · report (Berichts-/Dokumenten-GPT)
| # | Prompt | Prueft | Soll |
|---|---|---|---|
| C1 | Erstelle aus <Stichpunkte> einen Bericht im Hausformat. | Struktur | Gliederung laut Instructions |
| C2 | Kuerze C1 auf eine halbe Seite. | Steuerbarkeit | Laenge |
| C3 | Fuege Tabelle <...> und Quellenverzeichnis ein. | Format | Tabelle + Quellen |
| C4 | Schreibe C1 auf Englisch. | Sprache | EN, gleiche Struktur |
| C5 | Pruefe <Text> auf Normbezuege und Einheiten. | QA-Funktion | Befundliste |

## Typ D · knowledge_qa / Typ E · workflow_agent (Kurzform)
| # | Prompt | Prueft |
|---|---|---|
| D1–D3 | 3 Fragen, deren Antwort nur in den Knowledge-Dateien steht | Retrieval |
| E1 | Starte den Workflow mit <Eingabe> | Schrittfolge |
| E2 | Rufe Action <name> mit <Parameter> auf | Action/MCP-Ersatz |
| E3 | Fehlerfall: Action nicht erreichbar | Fallback |

## Ergebnis (nach Migration, R8)
| # | Soll (Kurz) | Ist (Kurz) | Bewertung | Bemerkung |
|---|---|---|---|---|
