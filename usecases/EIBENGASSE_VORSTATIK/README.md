# EIBENGASSE_VORSTATIK – Rechenkern Vorstatik (PROTOTYP)

Deterministische Vorbemessung Bauplatz I (Holzskelett + STB-FT) und L1 (STB-Punkthaus).

- `vorstatik/inputs.py` – alle Eingangswerte mit Quelle bzw. Kennzeichnung UNBELEGT
- `vorstatik/actions.py` – Wind (ÖNORM B 1991-1-4), Erdbeben-Ersatzkraft (EN 1998-1 §4.3.3.2)
- `vorstatik/ec2.py` – Biegung, Querkraft, Durchstanzen, l/d, Stütze, R90 (Tab. 5.2a), Torsion
- `vorstatik/ec5_clt.py` – CLT-Decke (γ-Verfahren), nutzt `ec5_core` für BSH
- `vorstatik/beams.py` – Durchlaufträger (Dreimomentengleichung, ΣV-Check)
- `vorstatik/bpl_i.py`, `vorstatik/bpl_l1.py` – Nachweisketten je Bauplatz
- `run_vorstatik.py` – schreibt `results.json` (Schema `nexus.vorstatik.results/v0.1`, für Dashboard-Import)
- `VORSTATIK_BERICHT.md` – Bericht v0.1

```bash
python -m usecases.EIBENGASSE_VORSTATIK.run_vorstatik   # aus Repo-Root
python -m pytest -q tests/test_eibengasse_vorstatik.py
```

Status: Vorbemessung, nicht prüfstatisch freigegeben. Kein Dashboard-Code geändert (Baustopp IH-001).
