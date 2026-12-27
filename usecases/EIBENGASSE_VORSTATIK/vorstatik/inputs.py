"""Eingangswerte mit Quellenangabe (SSOT dieser Vorstatik). 'UNBELEGT' = Annahme, vor Einreichung pruefen."""
from __future__ import annotations

SITE = {
    "ag_ms2": (0.80, "ONORM B 1998-1 Tab. A, Wien (zit. MA 37 Merkblatt Aufzug-Erdbebenkategorie); GeoSphere-Karte gibt am Standort ggf. weniger (Audit 03.12.: 0,68)"),
    "gamma_I": (1.0, "EN 1998-1 Tab. 4.3, Bedeutungskategorie II Wohnbau"),
    "ground": ("B", "UNBELEGT - kein Bodengutachten; Sensitivitaet Baugrundklasse C mitgerechnet"),
    "q_behaviour": (1.5, "EN 1998-1 DCL (Holz §8.1.3, Beton §5.3.3) - konservativ; DCM spaeter moeglich"),
    "vb0_ms": (27.0, "UNBELEGT - ONORM B 1991-1-4 Anh. A Gemeindewert 1220 Wien pruefen"),
    "terrain": ("III", "Stadtrand/Vorstadt, ONORM B 1991-1-4 Tab. 2"),
}

BPL_I = {
    "BTH": {  # Hoftrakt Holzskelett, EG+3
        "L": (47.0, "Audit 03.12. aus Plaenen 24.11."), "B": (7.39, "Audit 03.12. (3,84+3,55)"),
        "z_decks": ([2.88, 5.76, 8.64, 11.52], "Koten -0,20/+2,68/+5,56/+8,44, Attika +11,78"),
        "h_wind": (11.98, "Attika +11,78 ueber Gelaende -0,20"),
        "gk": (3.85, "Audit 03.12. nachgerechnet (Bericht 3,80)"), "qk": (2.0, "EN 1991-1-1 Kat. A"),
        "q_tw": (0.8, "Trennwandzuschlag EN 1991-1-1 §6.3.1.2(8)"), "g_walls": (1.0, "Fassade + Waende verschmiert, Audit"),
        "g_roof_max": (15.79, "DA01c Dachgarten"), "g_roof_mean": (12.71, "Audit EQ-Masse"), "q_roof": (4.0, "Dachgarten begehbar"),
        "raster": (3.90, "Plaene 24.11."), "beam_span": (3.84, "Audit"), "h_storey": (2.88, "Plaene"),
    },
    "BTS": {  # Strassentrakt FT-Beton, UG + EG+5
        "A_floor": (393.0, "UNBELEGT - abgeleitet: (BGF 3750 - BTH 4x347)/6; Grundriss pruefen"),
        "z_decks": ([3.11, 6.06, 9.01, 11.96, 14.91, 17.71], "Koten +3,11 ... +14,91, Dach +17,71"),
        "h_wind": (18.50, "Dach +18,50"),
        "g_slab": (3.50, "FT 14 cm"), "g_floor": (1.75, "Fussbodenaufbau 175 kg/m2, Konzept"),
        "qk": (2.0, "Kat. A"), "q_tw": (0.8, "Trennwandzuschlag"), "g_walls": (1.0, "verschmiert, Annahme"),
        "g_roof": (7.46, "UNBELEGT - DA01b angenommen (WP-Aufstellung Dach)"), "q_roof": (2.0, "UNBELEGT"),
        "raster": (3.70, "Konzept"), "col_b": (240.0, "FT-Stuetze 24/48"), "col_h": (480.0, ""),
        "pilz_b": (1100.0, "Ortbeton-Pilz 1,1x1,4 m"), "pilz_h": (1400.0, ""), "d_pilz": (165.0, "h 20 cm"),
        "d_slab": (110.0, "h 14 cm"), "fck": (30.0, "C30/37 (Bericht)"),
        "rb_b": (240.0, "Randbalken 24/33"), "rb_h": (330.0, ""),
        "balcony_a": (2.0, "Kragarm, Audit"), "balcony_g": (6.0, "Audit"), "balcony_q": (4.0, "EN 1991-1-1 Balkon"),
        "bp_h": (450.0, "Bodenplatte i.M. 45 cm, Besprechung 17.12."),
    },
}

BPL_L1 = {
    "B": (20.4, "Techn. Bericht Bpl. L v3.0 / Verifikation 05/2026 - gegen Plaene 25.11. NICHT geprueft"),
    "spans": ([6.12, 8.16, 6.12], "3-Feld beidseitig, Bericht v3.0"),
    "z_decks": ([3.98 + 3.0 * i for i in range(9)] + [30.98], "Plaene 25.11.: OG1 +3,98 ... OG9 +27,98; Dach +30,98 UNBELEGT"),
    "g_slab": (4.0, "Voll-FT 16 cm"), "g_floor": (1.87, "Aufbau Tab. 03-02 (1,67) + Installation 0,2"),
    "qk": (2.0, "Kat. A"), "q_tw": (0.8, "Trennwandzuschlag"), "g_walls": (1.4, "Fassade + Baender verschmiert, Annahme"),
    "g_roof": (7.0, "UNBELEGT"), "q_roof": (1.0, "UNBELEGT Schnee/Wartung"),
    "band_b": (800.0, "Gurtstreifen 80/27"), "band_h": (270.0, ""), "fck_band": (40.0, "C40/50"),
    "d_slab": (130.0, "h 16 cm"), "col_in": ((240.0, 720.0), "Bericht v3.0"), "col_out": ((240.0, 480.0), ""),
    "fck_col": (40.0, "C40/50"), "wall_t": (250.0, "Kern 25 cm"), "wall_L": (4.0, "Verifikation 05/2026"),
    "walls_per_dir": (2, "Verifikation 05/2026"),
}


def v(entry: tuple) -> object:
    """Wert aus (Wert, Quelle)-Tupel."""
    return entry[0]
