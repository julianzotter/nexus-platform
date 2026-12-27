"""Träger-Nachweise je Ergebnisblatt (V, Schubfuge, M−, M+, Konsole, Durchbruch) aus gespeicherten Werten.

Read-only. Zeilen über Labels in Spalten A–F gefunden (nicht fest verdrahtet), Grenzen laut Restliste D-S3.
Ergebnis: je Nachweis Maximum mit Zellbezug, Anzahl > 1,00 und > Grenze, Fehlerzellen, RFEM-Platzhalter.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

from openpyxl.utils import get_column_letter as L

# Grenzen: Projektvorgabe laut Restliste D-S3 (26.12.2026); 1,05 = Sichtungsgrenze, EC2 selbst verlangt η ≤ 1,00
LIMITS: dict[str, float] = {"V": 1.05, "FUGE": 1.05, "M-": 1.05, "M+": 1.00, "KONS": 1.00, "DSUK": 1.00, "DB": 1.00}
NAMES: dict[str, str] = {"V": "Querkraft", "FUGE": "Schubfuge", "M-": "Stützmoment", "M+": "Feldmoment",
                         "KONS": "Konsole", "DSUK": "Konsole Druckstrebe", "DB": "Durchbruch"}
FIRST_COL, STATION_ROW, RFEM_ROWS = 7, 10, range(22, 26)


@dataclass
class Check:
    key: str
    row: int | None
    eta_max: float | None = None
    cell: str = "-"
    n_over_1: int = 0
    n_over_lim: int = 0
    partial: bool = False          # True: DB ohne GESAMTAUSLASTUNG → max(Pos-Nachweis)

    @property
    def limit(self) -> float:
        return LIMITS[self.key]


@dataclass
class BeamChecks:
    sheet: str
    checks: dict[str, Check] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)     # Zellen mit #WERT! usw.
    rfem_missing: list[str] = field(default_factory=list)  # '?' in V/M-Eingaben Z22–25

    def reasons(self) -> list[str]:
        """Sperrgründe (leer = alle Nachweise innerhalb Grenze, Daten vollständig)."""
        r = [f"{NAMES[c.key]} η {c.eta_max:.3f} > {c.limit:.2f} ({c.cell}, {c.n_over_lim}×)".replace(".", ",")
             for c in self.checks.values() if c.n_over_lim]
        if self.rfem_missing:
            r.append(f"RFEM-Werte fehlen: {len(self.rfem_missing)} Zellen ({self.rfem_missing[0]} …)")
        if self.errors:
            r.append(f"{len(self.errors)} Fehlerzellen ({self.errors[0]} …)")
        return r

    @property
    def status(self) -> str:
        return "PLANBAR (Vorabzug)" if not self.reasons() else "GESPERRT"


def _num(v: object) -> float | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return float(v) if math.isfinite(float(v)) else None


def _label_rows(grid: list[list]) -> dict[str, list[int]]:
    """Alle Zeilen je Label-Muster (Spalten A–F)."""
    pats = {"QUER": r"QUERKRAFTBEMESSUNG", "VED": r"^v,Ed$", "MOM": r"MOMENTENBEMESSUNG", "NW": r"^Nachweis$",
            "KONS": r"KONSOLENAUSLASTUNG", "DSUK": r"Druckstrebe-UK", "GES": r"GESAMTAUSLASTUNG",
            "POSNW": r"^Pos\.?\s*[1-5]\b"}
    out: dict[str, list[int]] = {k: [] for k in pats}
    for r, row in enumerate(grid, 1):
        for v in row[:6]:
            if isinstance(v, str):
                for k, p in pats.items():
                    if re.search(p, v.strip()) and r not in out[k]:
                        out[k].append(r)
    return out


def find_check_rows(grid: list[list]) -> tuple[dict[str, int | None], list[int]]:
    """Zeilen je Nachweis; zweites Ergebnis: Pos-Nachweiszeilen DB (Fallback ohne GESAMTAUSLASTUNG)."""
    lab = _label_rows(grid)
    after = lambda a, k=0: ([n for n in lab["NW"] if a and n > a] + [None] * 2)[k]   # noqa: E731
    first = lambda k: lab[k][0] if lab[k] else None                                  # noqa: E731
    ges = [r for r in lab["GES"] if r >= 200]
    kons = first("KONS") or next((r for r in lab["GES"] if r < 200), None)            # 4OG-1: Konsole = Z156 GESAMT
    rows = {"V": after(first("QUER")), "FUGE": after(first("VED")), "M-": after(first("MOM")),
            "M+": after(first("MOM"), 1), "KONS": kons, "DSUK": first("DSUK"), "DB": ges[0] if ges else None}
    posnw = [r + 1 for r in lab["POSNW"] if 158 <= r <= 175 and r + 1 in lab["NW"]]
    return rows, posnw


def scan_sheet(name: str, ws, max_row: int = 300) -> BeamChecks:
    """Ein Trägerblatt auswerten: Maxima, Überschreitungen, Fehlerzellen, RFEM-Platzhalter."""
    grid = [list(r) for r in ws.iter_rows(min_row=1, max_row=max_row, values_only=True)]
    rows, posnw = find_check_rows(grid)
    bc = BeamChecks(name, {k: Check(k, r, partial=(k == "DB" and r is None and bool(posnw)))
                           for k, r in rows.items()})
    get = lambda r, c: grid[r - 1][c - 1] if r and r <= len(grid) and c <= len(grid[r - 1]) else None  # noqa: E731
    cols = [c for c in range(FIRST_COL, max(map(len, grid)) + 1) if _num(get(STATION_ROW, c)) is not None]
    for c in cols:
        for k, ch in bc.checks.items():
            cand = [ch.row] if ch.row else (posnw if ch.partial else [])
            for r in cand:
                _account(ch, _num(get(r, c)), f"{L(c)}{r}")
        bc.rfem_missing += [f"{L(c)}{r}" for r in RFEM_ROWS if isinstance(get(r, c), str) and get(r, c).strip() == "?"]
        bc.errors += [f"{L(c)}{r}" for r in range(1, len(grid) + 1)
                      if isinstance(get(r, c), str) and get(r, c).startswith("#")]
    return bc


def _account(ch: Check, v: float | None, cell: str) -> None:
    if v is None:
        return
    if ch.eta_max is None or v > ch.eta_max:
        ch.eta_max, ch.cell = v, cell
    ch.n_over_1 += v > 1.0 + 1e-9
    ch.n_over_lim += v > ch.limit + 1e-9
