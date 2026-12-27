"""pytest: Träger-Nachweise (nachweis.py) auf synthetischem Blatt im Zeilenmodell der FT-Matrix."""
from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ftcad.nachweis import scan_sheet  # noqa: E402

LAB = {28: "QUERKRAFTBEMESSUNG", 34: "Nachweis", 56: "v,Ed", 57: "Nachweis", 60: "MOMENTENBEMESSUNG",
       66: "Nachweis", 72: "Nachweis", 155: "Druckstrebe-UK-Auslastg", 156: "KONSOLENAUSLASTUNG",
       161: "Pos.1", 162: "Nachweis", 245: "GESAMTAUSLASTUNG"}


def _ws(vals: dict[int, list], konsole_label: str = "KONSOLENAUSLASTUNG", ges: bool = True):
    ws = Workbook().active
    for r, t in LAB.items():
        if r == 245 and not ges:
            continue
        ws.cell(r, 4, konsole_label if r == 156 else t)
    for i in range(4):
        ws.cell(10, 7 + i, i * 1.35)
    for r, row in vals.items():
        for i, v in enumerate(row):
            ws.cell(r, 7 + i, v)
    return ws


def test_grenzen_und_zellbezug():
    bc = scan_sheet("T-1", _ws({34: [0.5, 1.06], 57: [1.05, 1.051], 66: [1.0], 72: [1.001], 245: [0.9]}))
    c = bc.checks
    assert (c["V"].eta_max, c["V"].cell, c["V"].n_over_lim) == (1.06, "H34", 1)
    assert c["FUGE"].n_over_1 == 2 and c["FUGE"].n_over_lim == 2          # streng 1,00: auch 1,05 sperrt
    assert c["M-"].n_over_lim == 0 and c["M+"].n_over_lim == 1
    assert any("Schubfuge" in r and "[≤ 1,05]" not in r for r in bc.reasons())   # 1,051 > Sichtung
    assert bc.status == "GESPERRT" and any("Feldmoment" in r for r in bc.reasons())


def test_rfem_platzhalter_und_fehlerzellen():
    bc = scan_sheet("T-2", _ws({22: ["?", 10], 24: [None, "?"], 33: ["#VALUE!"]}))
    assert bc.rfem_missing == ["G22", "H24"] and bc.errors == ["G33"]
    assert bc.status == "GESPERRT"


def test_konsole_als_gesamt_unter_z200_und_db_teil_eta():
    bc = scan_sheet("T-3", _ws({156: [1.2], 162: [1.3]}, konsole_label="GESAMTAUSLASTUNG", ges=False))
    assert bc.checks["KONS"].row == 156 and bc.checks["KONS"].eta_max == 1.2
    assert bc.checks["DB"].row is None and bc.checks["DB"].partial and bc.checks["DB"].eta_max == 1.3


def test_alles_in_grenze_planbar():
    bc = scan_sheet("T-4", _ws({34: [0.9], 57: [0.99], 66: [1.0], 72: [1.0], 156: [0.8], 245: [0.99]}))
    assert bc.reasons() == [] and bc.status.startswith("PLANBAR")


def test_sichtungsband_sperrt_mit_hinweis():
    bc = scan_sheet("T-5", _ws({57: [1.04]}))
    assert bc.status == "GESPERRT" and "[≤ 1,05]" in bc.reasons()[0]


def test_konsole_zugband_mit_horizontalkraft():
    """a/z = (15+5+0,12·d)/(0,9·d), d = 32,5−5 = 27,5 → a/z = 0,9414; η_H = η·(a/z+0,1)/(a/z)."""
    ws = _ws({15: [1], 129: [0.979], 124: [30], 126: [32.5]})
    for r, t in ((15, "Konsole (1…links; 2…rechts)"), (124, "Konsolenlänge (opt.)"), (126, "Konsolenhöhe (opt.)"),
                 (128, "SCHLAUFEN")):
        ws.cell(r, 5, t)
    ch = scan_sheet("T-6", ws).checks["KONS_H"]
    a_z = (15 + 5 + 0.12 * 27.5) / (0.9 * 27.5)
    assert abs(ch.eta_max - 0.979 * (a_z + 0.1) / a_z) < 1e-9 and ch.n_over_lim == 1   # 1,083 > 1,00



def test_h_ed_included_skips_konsole_h():
    """Rechnet die Mappe H_Ed selbst, entfällt die Zusatz-Nachrechnung (keine Doppelzählung)."""
    ws = _ws({15: [1], 129: [0.979], 124: [30], 126: [32.5]})
    for r, t in ((15, "Konsole (1…links; 2…rechts)"), (124, "Konsolenlänge (opt.)"), (126, "Konsolenhöhe (opt.)"),
                 (128, "SCHLAUFEN")):
        ws.cell(r, 5, t)
    assert "KONS_H" in scan_sheet("T-7", ws).checks
    bc = scan_sheet("T-7", ws, h_ed_included=True)
    assert "KONS_H" not in bc.checks and bc.status == "PLANBAR (Vorabzug)"
