"""tools/vorstatik_core: Handrechnungs-Kontrollwerte mit synthetischen Eingaben."""
from __future__ import annotations

import pytest

from tools.vorstatik_core import actions, ec2
from tools.vorstatik_core.beams import continuous_beam_udl
from tools.vorstatik_core.ec5_clt import clt_floor_check


def test_c01_two_equal_spans() -> None:
    # M_B = -q l^2 / 8, R_B = 1,25 q l, Summe R = 2 q l
    r = continuous_beam_udl([4.0, 4.0], 10.0)
    assert r["M_support_kNm"][1] == pytest.approx(-20.0, rel=1e-9)
    assert r["R_kN"][1] == pytest.approx(50.0, rel=1e-9)
    assert r["check_sumV"]


def test_c02_three_equal_spans() -> None:
    # Dreifeldtraeger: M_B = M_C = -0,1 q l^2, R_A = 0,4 q l, R_B = 1,1 q l
    r = continuous_beam_udl([5.0, 5.0, 5.0], 8.0)
    assert r["M_support_kNm"][1] == pytest.approx(-20.0, rel=1e-9)
    assert r["R_kN"][0] == pytest.approx(16.0, rel=1e-9)
    assert r["R_kN"][1] == pytest.approx(44.0, rel=1e-9)
    assert sum(r["R_kN"]) == pytest.approx(120.0)


def test_c03_single_span() -> None:
    r = continuous_beam_udl([6.0], 10.0)
    assert r["M_field_kNm"][0] == pytest.approx(45.0) and r["R_kN"] == pytest.approx([30.0, 30.0])


def test_c04_spectrum_plateau() -> None:
    # Typ 1, Baugrund B: Sd = ag S 2,5 / q = 0,8 * 1,2 * 2,5 / 1,5 = 1,60 m/s2
    assert actions.sd_design(0.3, 0.8, "B", 1.5) == pytest.approx(1.60, rel=1e-9)


def test_c05_lateral_force_sum() -> None:
    st = [actions.Storey(3.0 * i, 1000.0) for i in range(1, 5)]
    r = actions.lateral_force_method(st, 12.0, 0.8, "B", 1.5)
    assert sum(r["F_i_kN"]) == pytest.approx(r["Fb_kN"])
    assert r["T1_s"] == pytest.approx(0.05 * 12.0**0.75, rel=1e-9)


def test_c06_bending_mu() -> None:
    r = ec2.bending_rect(100.0, 1000.0, 200.0, 30.0)
    assert r["mu_Eds"] == pytest.approx(100e6 / (1000 * 200**2 * 0.85 * 30 / 1.5), rel=1e-9)


def test_c07_clt_plausible() -> None:
    r = clt_floor_check([(40, True), (20, False), (40, True), (20, False), (40, True)], 4.0, 3.0, 2.0)
    assert 0.0 < r["eta_m"] < 1.0 and r["f1_Hz"] > 0.0


def test_c08_deterministic() -> None:
    assert continuous_beam_udl([3.0, 4.5, 3.0], 12.0) == continuous_beam_udl([3.0, 4.5, 3.0], 12.0)


def test_c09_field_moment_stays_inside_span() -> None:
    # 1 m + 6 m, q = 10: M_B = -(1 + 216) * 10 / (8 * 7) = -38,75; V_A = 5 - 38,75 = -33,75 < 0
    # -> kein Querkraftnulldurchgang in Feld 1, Feldmaximum = Randwert M_A = 0 (nicht 56,95 bei x = -3,4 m)
    r = continuous_beam_udl([1.0, 6.0], 10.0)
    assert r["M_support_kNm"][1] == pytest.approx(-38.75, rel=1e-9)
    assert r["M_field_kNm"][0] == pytest.approx(0.0, abs=1e-9)
    v_b = 30.0 + 38.75 / 6.0
    assert r["M_field_kNm"][1] == pytest.approx(-38.75 + v_b**2 / 20.0, rel=1e-9)
    assert continuous_beam_udl([6.0, 1.0], 10.0)["M_field_kNm"] == pytest.approx(r["M_field_kNm"][::-1], abs=1e-9)


def test_c10_field_moment_matches_sampling() -> None:
    spans, q = [1.0, 6.0, 1.5, 5.0], 10.0
    r = continuous_beam_udl(spans, q)
    m = r["M_support_kNm"]
    for i, l in enumerate(spans):
        v = q * l / 2.0 + (m[i + 1] - m[i]) / l
        xs = [l * k / 20000 for k in range(20001)]
        assert r["M_field_kNm"][i] == pytest.approx(max(m[i] + v * x - q * x * x / 2 for x in xs), abs=1e-5)


def test_c11_punching_column_face_governs() -> None:
    # u1 unkritisch, Stuetzenrand u0 ueber v_Rd,max (EN 1992-1-1 §6.4.3(2)a): FAIL, Bewehrung hilft nicht
    args = (300.0, 1.15, ec2.u1_rect(100.0, 100.0, 200.0), 200.0, 0.02, 30.0)
    r = ec2.punching(*args, u0=400.0)
    assert r["eta_c"] < 1.0 < r["eta_max_u0"] and r["status"] == "FAIL"
    assert ec2.punching(*args, u0=800.0)["status"] == "PASS"
