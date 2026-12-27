"""Vorgaben ID01 16.12.2026 im Generator v0.6 (ohne Excel lauffaehig)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import model as M

def test_verankerung_durchbruch_d16_48cm() -> None:
    assert M.LBD * 16 / 10 == 48            # 30 x d, strikt laut Plan TWP-05-04

def test_verankerung_konsole() -> None:
    assert (M.LBD_K1_OBEN, M.LBD_K1_UNTEN, M.LBD_K3) == (30, 15, 25)

def test_dorn_regel_26() -> None:
    assert M.dorn_d({}) == 26
    assert M.dorn_d({'druckstrebe_ok': True}) == 26

def test_dorn_30_nur_ohne_druckstrebennachweis() -> None:
    assert M.dorn_d({'druckstrebe_ok': False}) == 30
    assert M.dorn_d({'druckstrebe_ok': None}) == 26   # nur ausdruecklich False erhoeht

def test_fuge_bt04_24cm() -> None:
    assert M.BI_SOLL['BT04'] == 24 and M.BI_SOLL['BT04a'] == 24

def test_d3_d4_laenge_b_plus_2x10_plus_2x30d() -> None:
    b, d = 45, 16                              # Oeffnung 45 cm, d16
    assert b + 20 + 2 * M.LBD * d / 10 == 161  # Achse 10 cm neben Oeffnung + 2 x 48 cm
