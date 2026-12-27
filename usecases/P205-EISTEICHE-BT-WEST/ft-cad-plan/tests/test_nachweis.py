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
    assert c["FUGE"].n_over_1 == 2 and c["FUGE"].n_over_lim == 1          # 1,05 hält, 1,051 nicht
    assert c["M-"].n_over_lim == 0 and c["M+"].n_over_lim == 1            # M+ Grenze 1,00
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
    bc = scan_sheet("T-4", _ws({34: [0.9], 57: [1.04], 66: [1.05], 72: [1.0], 156: [0.8], 245: [0.99]}))
    assert bc.reasons() == [] and bc.status.startswith("PLANBAR")
