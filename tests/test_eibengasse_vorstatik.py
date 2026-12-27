"""Eibengasse Vorstatik: Handrechnungs-Kontrollwerte und Gleichgewicht."""
from __future__ import annotations

import pytest

from usecases.EIBENGASSE_VORSTATIK.run_vorstatik import build
from usecases.EIBENGASSE_VORSTATIK.vorstatik import actions, ec2
from usecases.EIBENGASSE_VORSTATIK.vorstatik.beams import continuous_beam_udl


def test_v01_continuous_beam_two_equal_spans() -> None:
    # Zweifeldtraeger: M_B = -q l^2 / 8, R_B = 1,25 q l, Summe R = 2 q l
    r = continuous_beam_udl([4.0, 4.0], 10.0)
    assert r["M_support_kNm"][1] == pytest.approx(-20.0, rel=1e-6)
    assert r["R_kN"][1] == pytest.approx(50.0, rel=1e-6)
    assert sum(r["R_kN"]) == pytest.approx(80.0) and r["check_sumV"]


def test_v02_spectrum_plateau() -> None:
    # Typ 1, B: Sd = ag S 2,5 / q = 0,8 * 1,2 * 2,5 / 1,5 = 1,60 m/s2 fuer TB <= T <= TC
    assert actions.sd_design(0.3, 0.8, "B", 1.5) == pytest.approx(1.60, rel=1e-6)


def test_v03_bending_rect_hand() -> None:
    # mu = M / (b d^2 fcd); C30: fcd = 0,85 * 30 / 1,5 = 17,0
    r = ec2.bending_rect(100.0, 1000.0, 200.0, 30.0)
    assert r["mu_Eds"] == pytest.approx(100e6 / (1000 * 200**2 * 17.0), rel=1e-6)


def test_v04_results_bpl_i() -> None:
    r = build()["bpl_i"]
    clt = r["BTH_vertikal"]["clt160"]
    assert clt["eta_m"] == pytest.approx(0.31, abs=0.01)
    assert clt["f1_Hz"] > 8.0
    assert r["BTH_vertikal"]["beam_sumV_ok"]
    assert r["BTS_decke_stuetzen"]["punch_u1_pilz"]["status"] == "PASS"
    assert r["BTS_randbalken"]["torsion_24_33"]["interaction"] > 1.0  # bekannter Befund
    assert r["BTH_horizontal"]["EQ"]["Fb_kN"] > 1000.0  # >> 85-120 kN aus Bericht 04/2026


def test_v05_results_l1() -> None:
    r = build()["bpl_l1"]
    assert r["basis_80_27"]["band_bending"]["eta"] > 1.0
    assert r["band_variante"]["band_bending"]["eta"] <= 1.0
    assert r["columns_basis_24_72_C40"]["cold"]["eta"] > 1.0
    assert r["columns_variante_40_80_C50"]["cold"]["eta"] <= 1.0
    assert r["basis_80_27"]["sumV_ok"]
    assert r["horizontal"]["EQ"]["T1_s"] == pytest.approx(0.05 * 30.98**0.75, rel=1e-3)


def test_v06_deterministic() -> None:
    assert build() == build()
