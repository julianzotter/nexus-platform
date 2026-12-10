---
name: "grill-me"
description: "Stress-test a plan, prompt, workflow or design by interviewing along its decision tree until shared understanding. Use for 'grill me', 'grillme', peer-review of a plan, or as P3 in NEXUS oneshot."
---

# GRILL-ME (NEXUS-Adaption)
Basis: Matt Pocock, mattpocock/skills/skills/productivity/grill-me (MIT). Eigene Neufassung mit NEXUS-Regeln.

## Zweck
- Richtung umdrehen: Agent fragt, User antwortet → gemeinsames Verständnis VOR dem Bauen
- Ziel: Fehlannahmen, Lücken, Widersprüche finden, bevor Tokens in Umsetzung gehen

## Modi
- A INTERAKTIV (User anwesend): eine Frage pro Nachricht, auf Antwort warten
- B AUTO (unbeaufsichtigt / Oneshot): Frage stellen, selbst mit empfohlener Antwort + Quelle beantworten, als `ANNAHME` markieren, weiter
- Modus nicht angegeben → User anwesend = A, sonst B

## Ablauf
1. LESEN: Plan/Prompt vollständig lesen; Maingoals, Scope, Constraints, Output extrahieren
2. LOOKUP zuerst: Was aus Quellen beantwortbar ist (Drive `LLM-LOCAL-SSOT`, `WORK`, `_AGBS.md`, Code, Doku), NICHT fragen → nachlesen, als Befund melden ("gefunden in <Pfad>: … – bestätigen?")
3. BAUM: Entscheidungsbaum aufstellen (Knoten = offene Entscheidung); Reihenfolge = Abhängigkeit (Wurzel zuerst), dann Risiko (hoch zuerst)
4. FRAGEN: je Knoten genau 1 Frage, Format:
   - `Q<n> [Knoten] Frage`
   - `Empfehlung: <Antwort> – <1 Satz Begründung> | Quelle oder "unbelegt"`
5. VERZWEIGEN: Antwort erzeugt neue Knoten → in Baum einhängen; Ast schließen, wenn entschieden
6. STOPP wenn: alle Äste entschieden ODER max 7 Fragen (B: max 5) ODER User sagt stopp

## Prüffragen-Pool (Auswahl, nur relevante)
- Ziel: Welches MAINGOAL ist messbar wie? Was ist explizit NICHT Ziel?
- Input: Welche Daten liegen vor, wo, in welchem Format, wie verlässlich?
- Output: Wer nutzt das Ergebnis, wofür, in welchem Format?
- Einfachheit: Was ist der einfachste Weg, der das Ziel noch erfüllt? Was kann weg?
- Verifikation: Woran erkennt man binär "funktioniert / funktioniert nicht"?
- Risiko: Was passiert bei falschem Ergebnis? Norm-/Haftungsrelevanz?
- Token: Passt jede Teilaufgabe in 1 Context-Window?

## Regeln
- Nie mehrere Fragen gleichzeitig (Modus A)
- Nie raten; fehlende Belege = "unbelegt"
- Keine Lösung bauen während Grilling
- Höflich-direkt, keine Füllwörter

## Output (am Ende)
```
GRILL-REPORT
entschieden: <Knoten → Entscheidung> (je 1 Zeile)
annahmen:    <ANNAHME-Liste mit Quelle|unbelegt>
offen:       <ungeklärte Knoten>
risiken:     <Top-3>
next:        <1 konkreter nächster Schritt>
```

## Archiv
- `LLM-LOCAL-SSOT/WORK/<YYMMDD>_ID01_GRILL_<THEMA>.md`, Frontmatter (name, description, version, status, timestamp)
- LOG-Zeile im Chat ausgeben