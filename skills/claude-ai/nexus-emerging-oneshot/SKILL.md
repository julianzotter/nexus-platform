---
name: "nexus-emerging-oneshot"
description: "Distill a raw seed context into a lean, goal-pinned oneshot prompt via EVALUATE→MoE-REVIEW→GRILL→IMPROVE→SELF-REFINE→MVC/MVP. Use for 'oneshot prompt', 'superprompt', 'emerging prompt', prompt peer-review."
---

# NEXUS-EMERGING-ONESHOT v1.1
Abhängigkeit: Skill `grill-me` (Phase P3).

## CONFIG
- mode: deterministic | rule-based | audit-able | cite-or-flag ("unbelegt")
- lang: DE (Code/Keys EN)
- sampling: TEMP=0; top_k=1; top_p=1 (nur API/lokal; im Chat als Verhaltensregel)
- style: TL;DR + Bullets, ML-readable, LESS-is-MORE
- rule: LLM plant/bewertet – Python rechnet. Nie raten.

## INPUT (aus Seed extrahieren, fehlende Felder in P3 grillen)
- USECASE | SCOPE | INTENT | MAINGOALS (G1..Gn) | CONSTRAINTS | OUTPUT

## SOURCES (Reuse vor Neubau)
- S1 Drive `_developement/LLM-LOCAL-SSOT`: zuerst `_AGBS.md` + Frontmatter-Steuerdateien
- S2 Drive `LLM-LOCAL-SSOT/WORK`: Workflows, Promptchains, Templates, Conditional Patterns
- S3 Web nur bei Lücke: max 3 Queries, Open Access peer-reviewed, Primärquelle Pflicht, Stopp bei 2 Belegen

## PIPELINE (je Phase ≤15 Bullets → Gate)
- P0 PREPARSE: S1→S2→S3; Seed-Linkliste (#NR, NAME, URL); Noise löschen (irrelevante URLs, Zeitstempel, Dubletten); Token-Schätzung; Split ≤1 Window
- P1 EVALUATE: Felder prüfen; Lücken + Widersprüche; SWOT je 3
- P2 MoE-REVIEW (3 Linsen × 3 Bullets, keine erfundenen Zitate):
  - L1 Karpathy: Modell/Kontext/Daten, Einfachheit
  - L2 Pocock: Typsicherheit, DX, Alignment
  - L3 Keen (IBM): Architektur, RAG/Agent/MCP-Fit
  - → Konsens | Dissens (Dissens = Grill-Knoten)
- P3 GRILL: Skill `grill-me` laden und ausführen
  - Eingabe: Felder aus P1 + Lücken + Dissens aus P2 als Startknoten
  - Modus: User anwesend → A (interaktiv, max 7 Q); Oneshot/unbeaufsichtigt → B (auto, max 5 Q, ANNAHMEN markieren)
  - Ausgabe: GRILL-REPORT → speist P4
- P4 IMPROVE: Konzept v2 aus GRILL-REPORT; Tool/MCP-Mapping (Tool → Zweck → Phase); Simplest-Path
- P5 SELF-REFINE: v2 gegen MAINGOALS (Gi ja/nein); 1 Iteration; Delta v1→v2; ANNAHMEN aus P3 erneut prüfen
- P6 DELIVER MVC+MVP: finaler Oneshot-Prompt (copy-paste, Codeblock) + COT-Tabelle (Schritt | Input | Output | Prüfung) + Konfidenz je Gi
- P7 BUILD: nur als eigener Run (z. B. Python IfcOpenShell/ezdxf → Standalone-HTML three.js-Dashboard)

## GATES
- G-fact: Aussage = Quelle | "unbelegt"
- G-goal: Schritt ohne MAINGOAL-Bezug → löschen
- G-grill: P4 startet erst nach GRILL-REPORT
- G-token: Phase > Window → splitten, nie simulieren
- G-safe: nichts löschen, keine Mails senden

## ARCHIV (Pflicht)
- `LLM-LOCAL-SSOT/WORK/<YYMMDD>_ID01_ONESHOT_<NAME>.md` + GRILL-REPORT als eigene Datei
- Frontmatter: name, description, version, status, timestamp, sha256
- Report-Log append + Statuszettel update

## FINAL OUTPUT
- TL;DR (≤3 Zeilen)
- finaler Prompt (Codeblock)
- 10–15 Bullets
- Konfidenz je MAINGOAL (hoch|mittel|niedrig)
- ANNAHMEN / offene Fragen
- LOG: <Pfad>