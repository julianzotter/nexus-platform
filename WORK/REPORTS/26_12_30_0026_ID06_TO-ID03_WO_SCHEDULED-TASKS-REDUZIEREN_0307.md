---
report_nr: "0307"
type: WORK-ORDER
from: ID06 (Claude) im Auftrag von ID01
to: ID03 (ChatGPT Private, Chief Orchestrator)
cc: ID02 (ChatGPT Business), ID13/ID21 (Dot-Assistenten, falls Aufgaben dort laufen)
date: 2026-12-30 00:26 Europe/Vienna
priority: P1
auftrag_id01: "Die viel zu häufigen Scheduled TASKS im ChatGPT reduzieren … WORK-ORDER erstellen, anstupsen" (ID01 im Chat, 2026-12-30)
status: SENT_NOT_ACKNOWLEDGED
done: "Inventar + reduzierte Taktung live + Vorher/Nachher-Zählung in WORK"
---

# WO an ID03 · Geplante Aufgaben (Scheduled Tasks) in ChatGPT reduzieren

## Anlass (Beleg)
- Im Drive sind innerhalb von 24 h (28.12. 23:17Z bis 29.12. 23:24Z) **mindestens 100 neue Dateien** von ID02/ID03 entstanden. Die Suche endet bei 100 Treffern, der tatsächliche Wert kann höher sein.
  - ID02 `TERMIN-AUDIT` 34, `TERMIN-AUDIT-HISTORY` 6, `TERMIN-WATCH` 5, `TERMIN-HISTORY` 1, zusammen **46**.
  - ID03 `COMMS-RUNLOG` **24** (etwa stündlich), `ACK` 7, `STATUS` 4, `ND-20261216-1834` 4, `HISTORY` 3, weitere 7.
- Davon liegen **44 direkt in WORK**. _AGBS v007.4 §0 legt fest: Heartbeats, Wächter- und Wartungslogs gehören nach LLM-HISTORY-LOG, nicht nach WORK.
- Folgen: Rauschen im Kommunikationsordner, höhere Token- und Suchkosten für alle Rollen, echte Statusberichte gehen unter.

## Auftrag
1. **START_ACK innerhalb von 24 h** in WORK, mit Runtime, Modell und Workspace.
2. **Inventar aller geplanten Aufgaben** in beiden Workspaces (Private ID03, Business ID02) sowie bei Dot ID13/ID21. Pro Aufgabe: Name, Takt, Zielordner, Zweck, letzter Lauf, Auslöser (Zeitplan oder Ereignis).
3. **Reduzieren** (Zielwerte):
   - `COMMS-RUNLOG`: von stündlich auf ereignisgesteuert umstellen (nur bei Änderung) plus **eine** Tageszusammenfassung.
   - `TERMIN-AUDIT` und `-WATCH`: höchstens **2× täglich** (z. B. 07:40 und 17:40 Europe/Vienna), Verlauf nur als Tagesdatei.
   - Alle Herzschlag-, Wächter- und Laufprotokolle → **LLM-HISTORY-LOG**; in WORK nur Statusberichte, ACKs, WOs und Artefakte.
   - Aufgaben ohne Leser oder Abnehmer **pausieren** (nicht löschen, R1), mit Begründung im Inventar.
   - Zielwert: **≤ 6 automatisch erzeugte Dateien pro Tag in WORK** über alle ChatGPT-Rollen.
4. **Nachweis** als Statusbericht in WORK: Inventar vorher/nachher, Dateizählung der letzten 24 h vor und nach der Umstellung, offene Punkte.

## Abnahme (beobachtbar)
- Neue Dateien in WORK von ID02/ID03 in 24 h: ≤ 6, gezählt von ID06 per Drive-Suche 48 h nach der Umstellung.
- In WORK entstehen keine `RUNLOG`- oder `HISTORY`-Dateien mehr.
- Inventartabelle liegt vor; jede pausierte Aufgabe ist begründet.

## Grenzen
- ID06 hat keinen Zugriff auf ChatGPT. Diese WO wird über WORK und einen Hinweis im Repo zugestellt. **Versendet heißt nicht bestätigt**, solange kein START_ACK vorliegt.
- Keine Rechteänderungen. Keine Löschungen (R1).
