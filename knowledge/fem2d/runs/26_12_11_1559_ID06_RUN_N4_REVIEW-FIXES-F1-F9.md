---
name: RUN_N4_REVIEW-FIXES-F1-F9
description: Run-Protokoll N4 – Behebung der Review-Befunde N1 (ID03) F1–F9 in fem2d v0.3, Benchmarks 46 → 70
version: 1.0.0
status: FIXES IMPLEMENTIERT, 70/70 PASS / Re-Review N5 läuft (getrennter Run)
timestamp: 2026-12-11T15:59+01:00
tasks_done: F1–F9 umgesetzt; Benchmarks B21–B27, V1–V10, F2/F4/F9 ergänzt; mypy fem2d/benchmarks/rfem_mapping sauber; Regression B12 9/9, Mapping 5/5
tasks_open: Re-Review N5 (ID03-Rolle, frischer Run); Merge-GO ID01
problems: Gate-Erzwingung brach zunächst C3 (reines Knotenmoment: Kraftnormierung ≈ 0) → Normierung mind. Σ|M|/L_char; F9-Testmodell war selbst verschieblich (Testfehler) → korrigiert
open_questions: keine
result: Eingabeschicht prüft Schlüssel/Werte/Bezüge/Bereiche; globale Einzellast korrekt; Gates erzwungen; Rechenkern-Ergebnisse unverändert (46 alte Benchmarks identisch PASS)
agent: ID06
---

# RUN N4 · Fixes zu Review N1 (ID03, 2 MAJ / 7 MIN)

| Befund | Sev | Fix in fem2d v0.3 | Nachweis |
|---|---|---|---|
| F1 stille Eingabefehler | MAJ | `check_model` + `check_member_load`: erlaubte Typen/Schlüssel/Richtungen, `basis` nur global, `h` Pflicht bei dT_M → `ModelError` mit IDs | V1–V3, V7 |
| F2 Px/Py mit globalem dir | MAJ | global nur `P` (transformiert), lokal nur `Px`/`Py`; Mischform → `ModelError` | V4, F2 (R_A = 7000 N ✓) |
| F3 Bereichsprüfung | MIN | 0 ≤ a < b ≤ L (dist), 0 ≤ a ≤ L (point/moment) | V5, V6 |
| F4 Residuum unskaliert | MIN | Residuum im skalierten System, normweise relativ | F4 (A = 1e10 löst) |
| F5 Gates nur berichtet | MIN | `gates()` erzwingt rel_force/rel_moment/field_closure (inkl. φ), tol = max(1e-9, 10·eps/rcond), Normierung mit |F|+|R|; `--no-strict` | 70/70 ohne GateError |
| F6 rohe Ausnahmen | MIN | Nulllänge, unbekannte Bezüge → `ModelError`; Mechanismus-Meldung mit `Knoten.DOF` | V8, V9 |
| F7 mypy/Skalierung | MIN | None-Guard, explizite `SCALE_KEYS`, Zeilen ≤ 120 | mypy: 0 Fehler |
| F8 Benchmark-Lücken | MIN | B21–B27 (Kragarm-Einfeld P bei 0.3L, Projektion, Federreaktion, Setzung, Drehfeder, L/h=1000, Temperaturgradient) | 24 neue Zeilen PASS |
| F9 cond unskaliert | MIN | Kondition von k_bb diagonal skaliert | F9 (L = 1e6 mm löst) |

Läufe: 1. Lauf nach Gate-Erzwingung → C3 GateError (Normierungsfall) → Fix; 2. Lauf B21+ → F9-Testmodell verschieblich (Testfehler) → Fix; 3. Lauf 70/70 PASS. B12 9/9 und Mapping 5/5 unverändert.

## Artefakte
fem2d.py v0.3, benchmarks.py (70 Prüfzeilen), references/benchmarks.md, theory.md, SKILL.md v0.3.0, runs/benchmarks_v0.3.json.

## Report-Log
2026-12-11T15:59 | ID06 | Run N4 Fixes F1–F9 | 70/70 PASS, B12 9/9, Mapping 5/5 | fem2d.py v0.3, benchmarks.py | Re-Review N5 läuft
