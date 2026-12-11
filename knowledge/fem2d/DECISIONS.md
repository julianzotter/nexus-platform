---
name: FEM2D-DECISIONS
description: Entscheidungsregister FEM-EB-FRAME2D / fem2d-nexus (append-only)
version: append-only
status: AKTIV
timestamp: 2026-12-11T15:45+01:00
---

# Entscheidungsregister FEM-EB-FRAME2D (append-only)

| Zeit | Entscheider | ID | Entscheid | Quelle |
|---|---|---|---|---|
| 2026-12-11 09:01 | ID01 | Q1/Q2 | 2D zuerst, 3D vorbereiten; inkl. Auflager-/Knotenbedingungen (Modellbildung) + Lasten | Chat ID01 |
| 2026-12-11 15:42 | ID01 | Q3 | Ziel-Repo nexus-platform: `skills/fem2d-nexus`, `knowledge/fem2d` | Chat ID01 („folge den empfohlenen Entscheidungen“) |
| 2026-12-11 15:42 | ID01 | QA | Kern X→, Y↑, φ CCW+; RFEM-Vorzeichen über Mapping-Schicht | dto. |
| 2026-12-11 15:42 | ID01 | QB | intern N–mm; Ein-/Ausgabe kN/m in Mapping-Schicht | dto. |
| 2026-12-11 15:42 | ID01 | QC | Bestandsskript `12_hbv_fem_validation.py` als DEFEKT markieren, nicht löschen | dto. |
| 2026-12-11 15:42 | ID01 | AUFLAGE | laufende Statusberichte + Artefakt-Archivierung inkl. GitHub konsequent je Run | dto. |

Nicht entschieden: Merge PR #233 (bleibt Draft bis Review ID03 + Merge-GO ID01).
