---
name: USECASE_DRIVE-CODE-SEARCH-FEM
description: Rotierende iterative Drive-Suche nach Python-Code, Index-/Tree-Listen und KB-Artefakten zum FEM-Stabwerkskern; Fundstellenliste + wiederverwendbares Suchmuster
version: 1.0.0
status: DONE_SEARCH / REVIEW_PENDING (ID03) / FREIGABE_PENDING (ID01)
timestamp: 2026-12-11T10:10+01:00
tasks_done: 6 Suchrunden R1–R6 (fullText Code, Ordner, Index/Tree, Libraries, Ordner-Ancestors, Titel-Stichworte); Fundstellen klassifiziert; Suchpfade ergänzt
tasks_open: R7 Grep im TREE-Dump (1.1 MB) und MASTER-INDEX lesen; Inhalte der Top-Funde gegen fem2d-Benchmarks prüfen; Duplikat-Bereinigung (move-only)
problems: viele Duplikate (hbv-bemessung.py ×15, numpy hermite.py-Kopien); Drive-fullText findet auch Chat-Exporte (Rauschen); Connector darf Fremddateien nicht verschieben (canMove=false)
open_questions: Q-S1 Sollen Bestandsfunde als B-Fälle (Cross-Check) in die fem2d-Suite? Q-S2 Duplikate zentral konsolidieren (ID01)?
result: 22 relevante Fundstellen, 6 priorisiert (P1), 1 bekannt defekt (Bestandsskript); Prüfstatus: nur Metadaten gesichtet, Inhalte nicht ausgeführt
agent: ID06
ledger_nr: "0295"
public_copy: "Fundstellen- und Pfadliste (Abschnitte 2–3) nur in der privaten Ablage; hier nur Suchmuster"
---

# USECASE · Drive-Code-Suche FEM (rotierend, iterativ)

TL;DR
- 6 Suchrunden, 22 relevante Fundstellen; Kern-Reuse-Kandidaten = projektspezifische HBV-Matrixlöser und ein HBV-Benchmark-Anhang (privat).
- Kein allgemeiner 2D-Stabwerkskern im Bestand gefunden → fem2d-nexus (neu) schließt die Lücke; Bestandsskripte = Gegenrechnung/Erweiterung (Verbund, Kerven).
- Nur Metadaten/Titel gesichtet. Inhalte nicht ausgeführt → Status „unbelegt“ bis Run.

## 1 Suchmuster (wiederverwendbar)
| Runde | Winkel | Query-Kern (Drive API) |
|---|---|---|
| R1 | Code-Volltext | `mimeType='text/x-python' and fullText contains 'stiffness'/'Hermite'/'Steifigkeitsmatrix'` |
| R2 | Ordnernamen | `mimeType=folder and title contains 'KB-'/'WORKFLOW'/'PYTHON'/'_INDEX'` |
| R3 | Index/Tree | `title contains 'TREE'/'INDEX'/'MASTER'` (txt/md/json) |
| R4 | Libraries | `fullText contains 'pynite'/'anastruct'/'openseespy'/'calfem'/'FEModel3D'/'direct stiffness'` |
| R5 | Ordner-Ancestors | `'<folderId>' in ancestors and mimeType in (py, md, json, html)` |
| R6 | Titel-Stichworte DE/EN | `title contains 'stiffness'/'steifigkeit'/'stabwerk'/'fem_'/'FEM-'` + Fachwörter Durchbiegung/Biegemoment/Durchlaufträger |
Regeln: je Runde anderer Winkel; Stopp, wenn eine Runde < 2 neue relevante Treffer liefert; Duplikate über Titel+Größe erkennen; Treffer nur als „Kandidat“ führen, bis Inhalt geprüft ist.

## 4 Bewertung
- Bestand = HBV-spezifische Matrixlöser (Verbundfuge, Kerven). Kein generischer, benchmark-geprüfter 2D-Stabwerkskern → Neubau fem2d berechtigt (Reuse-Prüfung erfüllt).
- Reuse-Pfad: Bestandsfunde → Federsteifigkeiten (S2) im fem2d-Modell; Bestandsfunde → Cross-Check-Run gegen fem2d (diskretes Verbundmodell als Stabwerk mit Federn).
- Das defekte Bestandsskript bleibt gesperrt (DEFEKT).

## 5 Nächste Schritte
#N1 --> R7 Grep --> TREE-Dump+MASTER lesen
#N2 --> Cross-Check --> Bestandsfunde als B-Fall in fem2d
#N3 --> Federn --> Bestandsfunde als S2-Input
#N4 --> Duplikate --> ID01 entscheidet Move

## Report-Log
2026-12-11T10:10 | ID06 | USECASE_DRIVE-CODE-SEARCH-FEM | R1–R6 ausgeführt, 22 Funde, 6 P1 | Artefakt: diese Datei | Review: ID03 offen
