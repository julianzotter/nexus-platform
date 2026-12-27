"""Regression tests for gate hardening (RM26/TR-004): package integrity + claim binding. Synthetic text only."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.nexus_l1.cli import main
from tools.nexus_l1.common import canonical_json, sha256_text
from tools.nexus_l1.gate import Package, PackageIntegrityError, check_claim
from tools.nexus_l1.pipeline import ingest

SRC = """# 2 Bemessung

## 2.1 Beiwerte

(1) Der Teilsicherheitsbeiwert γM für Vollholz beträgt 1,3. Der Modifikationsbeiwert kmod beträgt 0,8.

(2) γM = 1,3 für Vollholz und 1,25 für Brettschichtholz.

(3) Für Brettschichtholz darf γM = 1,25 angesetzt werden, sofern der Nationale Anhang keinen anderen Wert festlegt.

## 2.2 Fugen

(1) Die Fugenbreite darf nicht größer als 20 mm sein.

(2) Die Randabstände müssen mindestens 30 mm betragen.

(3) Die Bauteiltemperatur darf -5 °C nicht unterschreiten.

(4) Die Festigkeit beträgt 24 N/mm².

## 2.3 Ausführung

(1) Verbindungsmittel dürfen nicht gekürzt, gebogen oder erwärmt werden.

(2) Die Biegespannung sollte den Bemessungswert nicht überschreiten.

(4) Die Nachweise sind ohne Berücksichtigung der Reibung zu führen.

(5) Fluchtwege dürfen nicht länger als 40 m sein.

(6) Die Holzfeuchte soll zwischen 10 % und 14 % liegen.

(3) Ein Nachweis der Schwingung muss nicht geführt werden.

Tabelle 2.1 kmod für Vollholz, Nutzungsklasse 1: ständig 0,60, lang 0,70, kurz 0,90.
"""


@pytest.fixture(scope="module")
def pkg_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    tmp = tmp_path_factory.mktemp("gate")
    src = tmp / "s.md"
    src.write_text(SRC, encoding="utf-8")
    return ingest(src, "T", tmp / "pk", classification="internal")


@pytest.fixture(scope="module")
def pkg(pkg_dir: Path) -> Package:
    return Package(pkg_dir)


PASS = [
    ("Der Teilsicherheitsbeiwert γM für Vollholz beträgt 1,3.", "T#2.1(1)"),
    ("Der Modifikationsbeiwert kmod beträgt 0,8.", "T#2.1(1)"),
    ("k_mod = 0,80", "T#2.1(1)"),
    ("Für Vollholz gilt γM = 1,3.", "T#2.1(2)"),
    ("Für Brettschichtholz gilt γM = 1,25.", "T#2.1(2)"),
    ("γM = 1,25 für BSH", "T#2.1(2)"),
    ("Für Brettschichtholz darf γM = 1,25 angesetzt werden.", "T#2.1(3)"),
    ("Die Fugenbreite darf nicht größer als 20 mm sein.", "T#2.2(1)"),
    ("Die Fugenbreite darf höchstens 20 mm betragen.", "T#2.2(1)"),
    ("Fugenbreite ≤ 20 mm", "T#2.2(1)"),
    ("Die Fugenbreite darf 20mm nicht überschreiten.", "T#2.2(1)"),
    ("Die Randabstände dürfen nicht kleiner als 30 mm sein.", "T#2.2(2)"),
    ("Die Bauteiltemperatur muss mindestens -5 °C betragen.", "T#2.2(3)"),
    ("Die Festigkeit beträgt 24 MPa.", "T#2.2(4)"),
    ("Verbindungsmittel dürfen nicht gebogen werden.", "T#2.3(1)"),
    ("Die Biegespannung sollte den Bemessungswert nicht überschreiten.", "T#2.3(2)"),
    ("Der Nachweis der Schwingung muss nicht geführt werden.", "T#2.3(3)"),
    ("Die Holzfeuchte soll zwischen 10 % und 14 % liegen.", "T#2.3(6)"),
    ("kmod = 0,70 für lang, Nutzungsklasse 1", "T#2.3:tab(2.1)"),
]

BLOCK = [
    # swapped values
    ("kmod = 1,3", "T#2.1(1)", "G8"),
    ("Der Modifikationsbeiwert beträgt 1,3 und der Teilsicherheitsbeiwert 0,8.", "T#2.1(1)", "G8"),
    ("Für Vollholz gilt γM = 1,25.", "T#2.1(2)", "G8"),
    ("kmod = 0,60 für lang", "T#2.3:tab(2.1)", "G8"),
    # units
    ("Die Fugenbreite darf nicht größer als 20 cm sein.", "T#2.2(1)", "G7"),
    ("Die Fugenbreite darf nicht größer als 20 sein.", "T#2.2(1)", "G7"),
    ("Die Fugenbreite darf nicht größer als 25mm sein.", "T#2.2(1)", "G4"),
    ("Die Festigkeit beträgt 24 kN/m².", "T#2.2(4)", "G7"),
    # negation / comparator
    ("Die Fugenbreite darf größer als 20 mm sein.", "T#2.2(1)", "G9"),
    ("Die Fugenbreite muss mindestens 20 mm betragen.", "T#2.2(1)", "G9"),
    ("Die Fugenbreite beträgt 20 mm.", "T#2.2(1)", "G9"),
    ("Die Randabstände dürfen höchstens 30 mm betragen.", "T#2.2(2)", "G9"),
    ("Die Bauteiltemperatur darf 5 °C nicht unterschreiten.", "T#2.2(3)", "G4"),
    ("Verbindungsmittel dürfen gebogen werden.", "T#2.3(1)", "G9"),
    ("Die Biegespannung sollte den Bemessungswert überschreiten.", "T#2.3(2)", "G9"),
    ("Ein Nachweis der Schwingung muss geführt werden.", "T#2.3(3)", "G9"),
    ("γM = 1,25 darf für Brettschichtholz nicht angesetzt werden.", "T#2.1(3)", "G9"),
    ("Fluchtwege müssen länger als 40 m sein.", "T#2.3(5)", "G9"),
    ("Die Holzfeuchte soll 14 % betragen.", "T#2.3(6)", "G9"),
    # modality
    ("Für Brettschichtholz muss γM = 1,25 angesetzt werden.", "T#2.1(3)", "G10"),
    ("Die Biegespannung darf den Bemessungswert nicht überschreiten.", "T#2.3(2)", "G10"),
    # symbol / class
    ("kdef = 0,8", "T#2.1(1)", "G11"),
    ("kmod = 0,70 für lang, Nutzungsklasse 2", "T#2.3:tab(2.1)", "G4"),
    # paragraph marker and table number are not values
    ("Der Teilsicherheitsbeiwert γM beträgt 1.", "T#2.1(1)", "G4"),
    ("kmod = 2,1", "T#2.3:tab(2.1)", "G4"),
]

REVIEW = [
    ("Die Nachweise sind mit Berücksichtigung der Reibung zu führen.", "T#2.3(4)", "R4"),
    ("Der Teilsicherheitsbeiwert γM für Stahlbeton beträgt 1,3.", "T#2.1(1)", "R1"),     # other scope
    ("kmod für Vollholz beträgt 0,60.", "T#2.3:tab(2.1)", "R2"),                                   # which duration?
    ("Die Fugenbreite darf nicht größer als 20 mm sein, wenn Mörtel verwendet wird.", "T#2.2(1)", "R"),
]


@pytest.mark.parametrize("claim,cite", PASS)
def test_supported_claims_pass(pkg: Package, claim: str, cite: str) -> None:
    d = check_claim(pkg, claim, [cite])
    assert d.status == "PASS", d.reasons


@pytest.mark.parametrize("claim,cite,code", BLOCK)
def test_false_claims_block(pkg: Package, claim: str, cite: str, code: str) -> None:
    d = check_claim(pkg, claim, [cite])
    assert d.status == "BLOCK" and any(r.startswith(code) for r in d.reasons), (d.status, d.reasons)


@pytest.mark.parametrize("claim,cite,code", REVIEW)
def test_undecidable_claims_need_review(pkg: Package, claim: str, cite: str, code: str) -> None:
    d = check_claim(pkg, claim, [cite])
    assert d.status == "REVIEW_REQUIRED" and any(r.startswith(code) for r in d.reasons), (d.status, d.reasons)


def test_changed_condition_is_not_passed(pkg: Package) -> None:
    claim = "Für Brettschichtholz darf γM = 1,25 angesetzt werden, sofern der Nationale Anhang einen anderen Wert festlegt."
    assert check_claim(pkg, claim, ["T#2.1(3)"]).status != "PASS"


def test_omitted_condition_is_reported(pkg: Package) -> None:
    d = check_claim(pkg, "Für Brettschichtholz darf γM = 1,25 angesetzt werden.", ["T#2.1(3)"])
    assert any(w.startswith("W1_CONDITION_OMITTED") for w in d.warnings)


def test_omitted_condition_notifies_logs_and_continues(pkg_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """ID01 2026-12-27: an omitted condition must not stop the run; it is reported and documented."""
    log = tmp_path / "n.jsonl"
    args = ["check", str(pkg_dir), "Für Brettschichtholz darf γM = 1,25 angesetzt werden.", "--cite", "T#2.1(3)", "--notice-log"]
    assert main([*args, str(log)]) == 0
    assert "HINWEIS: W1_CONDITION_OMITTED:sofern" in capsys.readouterr().err
    row = json.loads(log.read_text(encoding="utf-8"))
    assert row["status"] == "PASS" and row["cited"] == ["T#2.1(3)"] and row["warnings"]
    assert main([*args, str(tmp_path / "missing" / "n.jsonl")]) == 0        # unwritable log does not stop either
    assert "Protokoll nicht geschrieben" in capsys.readouterr().err


def test_clean_pass_writes_no_notice(pkg_dir: Path, tmp_path: Path) -> None:
    log = tmp_path / "n.jsonl"
    assert main(["check", str(pkg_dir), "Fugenbreite ≤ 20 mm", "--cite", "T#2.2(1)", "--notice-log", str(log)]) == 0
    assert not log.exists()


def test_review_exits_nonzero(pkg_dir: Path) -> None:
    assert main(["check", str(pkg_dir), "kmod für Vollholz beträgt 0,60.", "--cite", "T#2.3:tab(2.1)"]) == 2


# --- package integrity -------------------------------------------------------------------------

@pytest.fixture()
def fresh(tmp_path: Path) -> Path:
    src = tmp_path / "s.md"
    src.write_text(SRC, encoding="utf-8")
    return ingest(src, "T", tmp_path / "pk", classification="internal")


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")


@pytest.mark.parametrize("name,old,new", [
    ("clauses.jsonl", "20 mm", "90 mm"),
    ("clause_index.json", '"paragraph"', '"note"'),
    ("bm25.json", '"n":', '"n" :'),
    ("manifest.json", '"internal"', '"public"'),
    ("manifest.json", '"counts":{', '"counts":{"x":1,'),
])
def test_tampered_package_is_rejected(fresh: Path, name: str, old: str, new: str) -> None:
    _edit(fresh / name, old, new)
    with pytest.raises(PackageIntegrityError):
        Package(fresh)
    assert main(["query", str(fresh), "Fugenbreite"]) == 2


@pytest.mark.parametrize("name", ["clauses.jsonl", "bm25.json", "clause_index.json", "manifest.json"])
def test_missing_file_is_rejected(fresh: Path, name: str) -> None:
    (fresh / name).unlink()
    with pytest.raises(PackageIntegrityError):
        Package(fresh)


def _reseal(d: Path) -> str:
    """Attacker recomputes every hash inside the package."""
    m = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    m["files"] = {k: sha256_text((d / k).read_text(encoding="utf-8")) for k in m["files"]}
    meta = {k: v for k, v in m.items() if k not in ("files", "root_hash", "counts")}
    m["root_hash"] = sha256_text(canonical_json({"files": m["files"], "meta": meta}))
    (d / "manifest.json").write_text(canonical_json(m), encoding="utf-8")
    return m["root_hash"]


def test_resealed_package_fails_directory_name_and_expected_root(fresh: Path) -> None:
    good = Package(fresh).manifest["root_hash"]
    _edit(fresh / "clauses.jsonl", "20 mm", "90 mm")
    new = _reseal(fresh)
    with pytest.raises(PackageIntegrityError):
        Package(fresh)
    moved = fresh.rename(fresh.parent / f"pkg-{new[:16]}")
    Package(moved)                                              # self-consistent: only an external anchor helps
    with pytest.raises(PackageIntegrityError):
        Package(moved, expected_root=good)
    assert main(["query", str(moved), "Fugenbreite", "--root", good]) == 2


def test_ingest_does_not_reuse_tampered_package(fresh: Path) -> None:
    _edit(fresh / "clauses.jsonl", "20 mm", "90 mm")
    src = fresh.parents[1] / "s.md"
    assert main(["ingest", str(src), "--doc-id", "T", "--out", str(fresh.parent), "--classification", "internal"]) == 2


def test_long_clause_stays_fast() -> None:
    import time
    from tools.nexus_l1.claimcheck import compare
    text = " ".join(f"Der Wert W{i} ist bei Fall {i} nicht größer als {i},5 mm, sofern ist und" for i in range(1500))
    start = time.perf_counter()
    compare("Der Wert W7 ist nicht größer als 7,5 mm.", [text])
    assert time.perf_counter() - start < 10


def test_crlf_and_unicode_line_separator(tmp_path: Path) -> None:
    src = tmp_path / "u.md"
    src.write_text("# 1 Test\n\n(1) Die Fugenbreite\u2028beträgt 5 mm.\n", encoding="utf-8")
    d = ingest(src, "U", tmp_path / "pk", classification="internal")
    assert b"\r\n" not in (d / "clauses.jsonl").read_bytes()
    assert "U#1(1)" in Package(d).clauses
    raw = (d / "clauses.jsonl").read_bytes()
    (d / "clauses.jsonl").write_bytes(raw.replace(b"\n", b"\r\n"))     # package written by an older Windows run
    assert "U#1(1)" in Package(d).clauses
