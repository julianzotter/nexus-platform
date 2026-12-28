# vorstatik_core (PROTOTYP)

Projektneutrale, deterministische Bausteine fuer Vorbemessungen. Keine Projektdaten.

- `actions.py` – Boeengeschwindigkeitsdruck q_p(z) (ONORM B 1991-1-4), Winddruck auf Baukoerper (EN 1991-1-4 §7.2.2), Erdbeben-Ersatzkraftverfahren (EN 1998-1 §4.3.3.2)
- `ec2.py` – Biegung (mu-Verfahren), Querkraft, Durchstanzen §6.4, Biegeschlankheit §7.4.2, Stuetze, R-Klasse nach EN 1992-1-2 Tab. 5.2a, Torsion §6.3.2
- `ec5_clt.py` – CLT-Deckenstreifen (gamma-Verfahren), Rollschub, Eigenfrequenz
- `beams.py` – Durchlauftraeger mit Gleichstreckenlast (Dreimomentengleichung, Summe-V-Check)

Tests: `python -m pytest -q tests/test_vorstatik_core.py` (synthetische Kontrollwerte).
