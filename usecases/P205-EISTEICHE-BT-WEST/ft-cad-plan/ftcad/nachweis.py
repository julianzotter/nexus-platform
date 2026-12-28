"""Träger-Nachweise je Ergebnisblatt (V, Schubfuge, M−, M+, Konsole, Durchbruch) aus gespeicherten Werten.

Read-only. Zeilen über Labels in Spalten A–F gefunden (nicht fest verdrahtet), Grenzen siehe LIMITS.
Ergebnis: je Nachweis Maximum mit Zellbezug, Anzahl > 1,00 und > Grenze, Fehlerzellen, RFEM-Platzhalter.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

from openpyxl.utils import get_column_letter as L

# Grenzen: EC2 streng η ≤ 1,00 (z. B. EN 1992-1-1 §6.2.5 Gl. 6.23). SICHTUNG = alte Projektgrenze 1,05 (Quelle unbelegt),
# nur noch als Hinweis im Text.
LIMITS: dict[str, float] = {k: 1.00 for k in ("V", "FUGE", "M-", "M+", "KONS", "DSUK", "DB", "KONS_H")}
SICHTUNG: dict[str, float] = {"V": 1.05, "FUGE": 1.05, "M-": 1.05}
NAMES: dict[str, str] = {"V": "Querkraft", "FUGE": "Schubfuge", "M-": "Stützmoment", "M+": "Feldmoment",
                         "KONS": "Konsole", "DSUK": "Konsole Druckstrebe", "DB": "Durchbruch",
                         "KONS_H": "Konsole Zugband mit H_Ed=0,1F_Ed (B 1992-1-1 25.4.1 d, Nachrechnung)"}
FIRST_COL, STATION_ROW, RFEM_ROWS = 7, 10, range(22, 26)
REQUIRED = ("V", "FUGE", "M-", "M+")          # je Blatt Pflicht; KONS zusätzlich, wenn das Blatt Konsolen hat
BLANK = {"", "-", "--", "–", "—"}              # Platzhalter der Mappe für „kein Nachweis an dieser Station“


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
    missing: list[str] = field(default_factory=list)    # Pflicht-Nachweise ohne Zeile oder ohne Zahlenwert
    invalid: list[str] = field(default_factory=list)    # Nachweiszellen mit Text oder negativem η

    def reasons(self) -> list[str]:
        """Sperrgründe (leer = alle Nachweise innerhalb Grenze, Daten vollständig)."""
        r = [(f"{NAMES[c.key]} η {c.eta_max:.3f} > {c.limit:.2f} ({c.cell}, {c.n_over_lim}×)"
              + (" [≤ 1,05]" if c.key in SICHTUNG and c.eta_max <= SICHTUNG[c.key] + 1e-9 else "")).replace(".", ",")
             for c in self.checks.values() if c.n_over_lim]
        r += [f"{m}: kein Nachweis gefunden" for m in self.missing]
        if self.invalid:
            r.append(f"{len(self.invalid)} Nachweiszellen mit Text/negativ ({self.invalid[0]} …)")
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
            "POSNW": r"^Pos\.?\s*[1-5]\b", "SCHL": r"^SCHLAUFEN", "KL": r"Konsolenlänge", "KH": r"Konsolenhöhe",
            "B": r"^Breite$", "H": r"^Gesamthöhe", "H1": r"^Höhe Vergussfuge", "KON": r"^Konsole \("}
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
    kons = first("KONS") or next((r for r in lab["GES"] if r < 200), None)            # Konsolenblock mit Label GESAMT unter Z200
    rows = {"V": after(first("QUER")), "FUGE": after(first("VED")), "M-": after(first("MOM")),
            "M+": after(first("MOM"), 1), "KONS": kons, "DSUK": first("DSUK"), "DB": ges[0] if ges else None}
    posnw = [r + 1 for r in lab["POSNW"] if 158 <= r <= 175 and r + 1 in lab["NW"]]
    rows["KONS_H"] = first("SCHL") + 1 if first("SCHL") else None                     # Pos.1 Schlaufen, Nachweis
    rows.update({f"_{k}": first(k) for k in ("KL", "KH", "H", "H1", "KON")})          # Hilfszeilen, nicht geprüft
    return rows, posnw


def konsole_h(get, rows: dict, c: int) -> float | None:
    """η Pos.1 mit H_Ed = 0,1·F_Ed: Ftd = F·a/z + H_Ed (B 1992-1-1:2018 25.4.1 d, Gl. 39; a, z nach Gl. 41/42 wie Mappe)."""
    eta, k = _num(get(rows["KONS_H"], c)), _num(get(rows["_KON"], c))
    if eta is None or k not in (1.0, 2.0):
        return None
    l = _num(get(rows["_KL"], c)) or 30.0                                              # Mappe: IF(l=0,30,l)
    hc = _num(get(rows["_KH"], c)) or ((_num(get(rows["_H"], c)) or 0) - (_num(get(rows["_H1"], c)) or 0) - 1) / 2
    d = hc - 3.5 - 1 - 0.5                                                             # Mappe: Deckung + Bügel + 1/2 d
    if d <= 0:
        return None
    a_z = (l / 2 + 5.0 + 0.12 * d) / (0.9 * d)
    return eta * (a_z + 0.1) / a_z


def scan_sheet(name: str, ws, max_row: int = 300, h_ed_included: bool = False) -> BeamChecks:
    """Ein Trägerblatt auswerten: Maxima, Überschreitungen, Fehlerzellen, RFEM-Platzhalter.

    h_ed_included: die Mappe rechnet H_Ed = 0,1·F_Ed im Konsolen-Zugband bereits selbst
    → keine zusätzliche Nachrechnung KONS_H (sonst doppelt).
    """
    grid = [list(r) for r in ws.iter_rows(min_row=1, max_row=max_row, values_only=True)]
    rows, posnw = find_check_rows(grid)
    bc = BeamChecks(name, {k: Check(k, r, partial=(k == "DB" and r is None and bool(posnw)))
                           for k, r in rows.items() if not k.startswith("_")
                           and not (h_ed_included and k == "KONS_H")})
    get = lambda r, c: grid[r - 1][c - 1] if r and r <= len(grid) and c <= len(grid[r - 1]) else None  # noqa: E731
    cols = [c for c in range(FIRST_COL, max(map(len, grid)) + 1) if _num(get(STATION_ROW, c)) is not None]
    for c in cols:
        for k, ch in bc.checks.items():
            if k == "KONS_H":
                if ch.row:
                    _account(ch, konsole_h(get, rows, c), f"{L(c)}{ch.row}")
                continue
            cand = [ch.row] if ch.row else (posnw if ch.partial else [])
            for r in cand:
                v = get(r, c)
                _account(ch, _num(v), f"{L(c)}{r}")
                if _invalid(v) and f"{L(c)}{r}" not in bc.invalid:
                    bc.invalid.append(f"{L(c)}{r}")
        bc.rfem_missing += [f"{L(c)}{r}" for r in RFEM_ROWS if isinstance(get(r, c), str) and get(r, c).strip() == "?"]
        bc.errors += [f"{L(c)}{r}" for r in range(1, len(grid) + 1)
                      if isinstance(get(r, c), str) and get(r, c).startswith("#")]
    corbel = any(_num(get(rows["_KON"], c)) in (1.0, 2.0) for c in cols)
    bc.missing = [NAMES[k] for k in (*REQUIRED, *(("KONS",) if corbel else ())) if bc.checks[k].eta_max is None]
    return bc


def _invalid(v: object) -> bool:
    """Text (außer Platzhalter und #-Fehlern, die zählt errors) oder negatives η."""
    if isinstance(v, str):
        return v.strip() not in BLANK and not v.strip().startswith("#")
    n = _num(v)
    return n is not None and n < 0


def _account(ch: Check, v: float | None, cell: str) -> None:
    if v is None:
        return
    if ch.eta_max is None or v > ch.eta_max:
        ch.eta_max, ch.cell = v, cell
    ch.n_over_1 += v > 1.0 + 1e-9
    ch.n_over_lim += v > ch.limit + 1e-9
