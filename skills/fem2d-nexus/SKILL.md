---
name: fem2d-nexus
description: Linear-elastic 2D Euler-Bernoulli frame analysis (direct stiffness method) with NEXUS conventions, verified benchmark suite B1-B20/C1-C3 and a FEM source index (SQLite-FTS5/JSONL). Use for beams, continuous beams, frames, trusses, hinges, springs, inclined supports, settlements, temperature, load cases/combinations, or to look up FEM theory/sources and verify another solver.
version: 0.5.0
owner: Julian Zotter
tools: python3 (numpy, scipy)
runtime: python>=3.10
---

# fem2d-nexus · Matrix-FEM 2D-Stabwerke (NEXUS FEM-EB-FRAME2D, Plan v1.3)

KI plant – Python rechnet. Dieser Skill liefert einen geprüften Rechenkern, eine Benchmark-Suite und einen Quellenindex. Er ersetzt keine Bemessung und keine Freigabe durch ID01 (Human Gate).

## Wann verwenden
- Schnittgrößen, Verformungen, Auflagerkräfte ebener Stabwerke (Einfeld-/Durchlaufträger, Rahmen, Fachwerke, Gerberträger) linear-elastisch, Theorie I. Ordnung.
- Gegenrechnung/Plausibilisierung von RFEM-, PyNite- oder Handrechnungsergebnissen.
- FEM-Theorie und Quellen nachschlagen (Seed-Kontext für neue Runs).
- Nicht verwenden für: Th. II. O./P-Δ, Stabilität, Timoshenko-Schub, Dynamik, 3D (vorbereitet, noch nicht implementiert), Flächentragwerke, Normnachweise.

## Workflow (deterministisch)
1. **Seed laden** (optional): `python scripts/build_fem_index.py /tmp/fi && python scripts/query_fem_index.py /tmp/fi/fem_index.sqlite seed` → Quellen mit Status/Lizenz. Suche: `... search "hermite"`.
2. **Modell als JSON** schreiben (Schema unten). Einheiten N, mm. Konventionen strikt einhalten (references/theory.md §SPEC).
3. **Rechnen:** `python scripts/fem2d.py model.json -o result.json [--stations 11]`.
4. **Gates** werden erzwungen (Standard `strict`): `rel_force`, `rel_moment`, `field_closure` (u, v, φ) ≤ max(1e-9, 10·eps/rcond) → sonst `GateError`; Residuum (skaliert) ≤ 1e-8 und `rcond_scaled` > 1e-12 → sonst `MechanismError`. `--no-strict` nur zur Diagnose.
5. **Benchmark-Lauf** vor jeder Weitergabe von Codeänderungen: `python scripts/benchmarks.py --json bm.json` → muss `86/86 PASS` liefern (B1–B28, C1–C3, Eingabeprüfungen V1–V22, F2/F4/F9, Gate-Zähne G1).
   Optional Fremdcode-Vergleich B12 (braucht `pip install PyNiteFEA calfem-python`, beide MIT, nur als Orakel): `python scripts/b12_crosscheck.py --json b12.json` → `9/9 PASS`, Vorzeichen-Mapping konsistent.
6. **Bericht/Archiv** nach NEXUS-AGBs: Artefakt + Report-Log + Statusbericht; Autor ≠ Reviewer.

## Modell-JSON (Kurzschema)
```json
{"nodes":[{"id":"A","x":0,"y":0},{"id":"B","x":6000,"y":0}],
 "materials":{"S":{"E":210000,"alpha":1.2e-5}},
 "sections":{"IPE300":{"A":5380,"I":8.356e7,"h":300}},
 "elements":[{"id":"E1","i":"A","j":"B","mat":"S","sec":"IPE300","release":[]}],
 "supports":[{"node":"A","dofs":["u","v"]},
             {"node":"B","dofs":["v"],"angle_deg":0,"springs":{},"prescribed":{}}],
 "load_cases":{"G":{"member":[{"el":"E1","type":"dist","dir":"global_Y","q1":-10,"basis":"length"}],
                    "nodal":[{"node":"B","Fx":0,"Fy":0,"M":0}]}},
 "combinations":{"CO1":{"G":1.35}}}
```
- `release` (Stabende): `phi_i`, `phi_j` (Momentengelenk), `u_i/u_j` (Normalkraftgelenk), `v_i/v_j` (Querkraftgelenk). Fachwerkstab = `["phi_i","phi_j"]`; nicht gelagerte Gelenkknoten werden automatisch gesperrt (K5).
- `supports`: `dofs` starr, `springs` {dof: k}, `prescribed` {dof: Wert} (Setzung), `angle_deg` = geneigtes Lager (Rollrichtung (cosβ, sinβ)).
- Lasten `type` (unbekannte Typen/Schlüssel/Richtungen → `ModelError`):
  - `dist`: `dir` local_y (q1,q2 quer; p1,p2 axial) oder global_X/global_Y (nur q1,q2; `basis` length | projection); Teilbereich 0 ≤ a < b ≤ L.
  - `point`: lokal `Px`, `Py` (ohne `dir`) **oder** global `dir` global_X/global_Y mit `P`; 0 ≤ a ≤ L.
  - `moment`: `M` (CCW+), `a`. `temp`: `dT_N`, `dT_M` = T_oben − T_unten; `dT_M` braucht Querschnittshöhe `h`; Temperatur braucht `alpha` im Material.

## Konventionen (Kurz)
X→, Y↑, φ CCW+; lokal x: i→j. N Zug +, M positiv bei Zug unten (sagging), V = dM/dx (= klassisches Q mit z↓). „q abwärts" = negativer Wert. Details: references/theory.md.

## RFEM-Anbindung (Entscheide QA/QB)
- `scripts/rfem_mapping.py`: RFEM-2D (X, Z; kN, m) ↔ Kern (X, Y↑; N, mm). `Axes(global_z_down=True)` = Standard Ingenieurbau.
- `model_from_rfem(rfem_model, Axes())` → fem2d-Modell; RFEM-Modell wird vorab geprüft (`check_rfem_model`: Schlüssel-Whitelist, Pflichtschlüssel, Bezüge, Zahlen → `ValueError`); Stablasten nur `type` dist mit `dir` "Z" (global) oder "z" (lokal); `h`/`alpha` nur wenn angegeben; Verschiebungen bleiben in mm; Ergebnisse zurück mit `forces_to_rfem(N, V, M, tau(xi, xj, ax), ax)`, `nodal_to_rfem(...)`, `station_disp_to_rfem(...)`.
- Regeln aus Dlubal-Doku (lokale z-Achse, My Zug an +z, Querkraft auf positivem Schnittufer); Stand: dokumentbasiert geprüft (`scripts/test_rfem_mapping.py`, 7/7), **gegen RFEM-Lauf noch nicht verifiziert**.
- Wichtig: Kern-M hängt an der Stabrichtung (Zug an lokal −y); RFEM-My ist bei Z↓ richtungsunabhängig (Zug an +z, z nach unten).

## Ergebnis
Je Lastfall/Kombination: Knotenverschiebungen `u=[u,v,φ]`, Reaktionen `R` (inkl. Federkräfte), je Element `end_forces` (lokal, Knoten auf Stab), `stations` mit N, V, M, u, v (exakt nach T12/T13, auch zwischen Knoten), `checks`.

## Fehlerklassen
`ModelError` (Eingabe: nur bekannte Schlüssel auf allen Ebenen, Pflichtschlüssel, Zahlen endlich und typrichtig, A/I/E/h/Federn > 0, eindeutige IDs, Kombinationsnamen ≠ Lastfallnamen, Bezüge, Bereiche; Meldung mit IDs) · `MechanismError` (verschieblich; Meldung mit Knoten.DOF) · `ReleaseError` (instabile Gelenkkombination, skalierte Kondition) · `LoadOnReleasedDOF` (Knotenmoment auf Gelenkknoten) · `GateError` (Gleichgewicht/Feldschluss über Toleranz).

## Referenzen im Skill
- references/theory.md – SPEC, Theoriekette T1–T13, Modellbildung S/K/L, Numerik-Regeln
- references/benchmarks.md – B1–B20, C1–C3 mit Formeln
- references/linklists.md – priorisierte Quellen und Suchlinks
- data/fem_index.jsonl – Quelleninventar (SSoT des Index; private Speicherorte entfernt)

## Grenzen / offen
- Prototyp; Freigabe für Projekte nur nach unabhängigem Review (ID03) und ID01-Entscheid.
- B12 (PyNite/calfem) separat in `b12_crosscheck.py` (optionale Abhängigkeiten).
- RFEM-Mapping noch ohne Abgleich gegen echten RFEM-Lauf.
- 3D (12×12) vorbereitet, nicht implementiert.
