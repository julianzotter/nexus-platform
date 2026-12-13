"""FEM-INDEX builder: Quelleninventar -> SQLite (FTS5) + JSONL seed + Linklisten-MD.

Deterministisch: gleiche Eingabe -> gleiche JSONL-Bytes -> gleicher SHA-256.
Aufruf: python3 build_fem_index.py <out_dir>
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from urllib.parse import quote_plus

RETRIEVED = "2026-12-11"
VERSION = "1.3.0"

# kind | title | url_or_id | license | domain | plan_ref | verified | notes | tags
SOURCES: list[tuple[str, ...]] = [
    ("drive", "hbv_discrete_matrix.py (HBV Diskretmethode, Systemmatrix)",
     "private:drive", "eigen", "software", "§1",
     "VER", "Bestand: Muster Dataclasses/Docstrings, nicht Stabwerk-FEM", "reuse hbv drive"),
    ("drive", "hbv_discrete_solver.py (Thomas-Algorithmus)",
     "private:drive", "eigen", "numerics", "§1",
     "VER", "Bestand: Tridiagonal-Solver", "reuse hbv drive"),
    ("drive", "hbv_discrete_deflection.py (PvK Durchbiegung)",
     "private:drive", "eigen", "theory", "§1",
     "VER", "Bestand: Kraftgroessenverfahren HBV", "reuse hbv drive"),
    ("web_doc", "CALFEM beam2e Elementsteifigkeit 2D-Balken",
     "https://calfem-python-manual.readthedocs.io/en/latest/beam2e.html", "MIT", "theory",
     "T6,T7", "VER", "k_l und f_eq Referenzform", "calfem stiffness hermite"),
    ("repo", "CALFEM for Python (calfem-python)", "https://github.com/calfem/calfem-python", "MIT",
     "vv", "§1,B12", "VER", "B12-Orakel #2 (MIT); Kopie nur mit Copyright", "calfem oracle"),
    ("repo", "PyNite (PyniteFEA) 3D elastic FEA", "https://github.com/JWock82/Pynite", "MIT",
     "vv", "B12,WP9", "VER", "B12-Orakel #1 (MIT); API 3.x", "pynite oracle"),
    ("repo", "anaStruct 2D frames/trusses", "https://github.com/ritchie46/anaStruct",
     "LGPL-3.0", "vv", "§1", "VER", "LICENSE.txt sdist 1.7.1 = LGPL-3.0, PyPI-Metadaten = GPL-3.0-or-later (Widerspruch) -> konservativ: nur unveraendert, dev-only, nie vendorisieren", "anastruct lgpl"),
    ("web_doc", "OpenSees Lizenz (UC Regents)",
     "https://openseesdocumentation.readthedocs.io/en/latest/developer/license.html",
     "UC-Regents-NC", "software", "§1", "VER(E2)", "nicht OSI; nicht kommerziell; DO-NOT-BUNDLE, nicht in oeff. CI",
     "opensees license"),
    ("paper", "OpenSeesPy: Python library for the OpenSees FE framework (SoftwareX 7, 6-11; online 2017-11-23)",
     "https://doi.org/10.1016/j.softx.2017.10.009", "CC-BY (Paper)", "vv", "§1", "VER(OpenAlex)",
     "Zhu, McKenna, Scott; Paper-Lizenz != Software-Lizenz (siehe OpenSees Lizenz)", "opensees python"),
    ("book", "McGuire/Gallagher/Ziemian Matrix Structural Analysis 2nd ed. (frei)",
     "https://digitalcommons.bucknell.edu/books/7/", "frei", "theory", "T1-T12",
     "VER", "Standardwerk Matrix-Stabwerk", "msa dsm textbook"),
    ("course", "Bathe Finite Element Procedures (MIT OCW RES.2-002)",
     "https://ocw.mit.edu/courses/res-2-002-finite-element-procedures-for-solids-and-structures-spring-2010/",
     "OCW", "theory", "T4-T10", "VER", "Textbuch FEP 2nd ed. 2014", "bathe fep"),
    ("lecture", "Regueiro CVEN4511 Intro FEA (Bernoulli-Euler strong/weak/Galerkin)",
     "https://ceae.colorado.edu/~regueiro/courses/CVEN4511_5511_notes.pdf", "frei", "theory",
     "T3-T6", "VER", "Kap. 3 Bernoulli-Euler", "weak form galerkin"),
    ("lecture", "Oestergaard Matrix methods (HS Rhein-Waal, Kap. 10)",
     "https://www.hochschule-rhein-waal.de/sites/default/files/documents/2019/07/30/lecturesnotes_chapter10_matrixmethods.pdf",
     "frei", "theory", "T6-T8", "VER", "plane beam element", "lecture dsm"),
    ("lecture", "Felippa IFEM (CU Boulder) Kap. 12-13", "unbelegt", "BY-NC?", "theory",
     "T4-T6", "CHK", "offizielle URL nicht verifiziert", "felippa ifem"),
    ("paper", "MacNeal & Harder 1985 Standard test problems FE accuracy",
     "https://doi.org/10.1016/0168-874X(85)90003-4", "closed", "vv", "§6", "VER",
     "Benchmarkkultur, primaer Platten/Schalen", "benchmark macneal"),
    ("paper", "Zlamal 1978 Superconvergence and reduced integration (Math. Comp.)",
     "https://doi.org/10.1090/s0025-5718-1978-0495027-4", "OA", "theory", "§2 knotenexakt",
     "VER(OpenAlex)", "Superkonvergenz-Hintergrund", "superconvergence"),
    ("paper", "FEM applied to plane frames (CILAMCE 2024)",
     "https://doi.org/10.55592/cilamce.v6i06.10343", "OA", "software", "§4", "VER(OpenAlex)",
     "Vergleichsimplementierung", "plane frame implementation"),
    ("artifact", "E3 Review-Prototyp e3_solver.py (B1-B8 PASS)", "local:prototype",
     "eigen", "vv", "WP9", "VER(run)", "Test-Orakel #1", "oracle prototype"),
    ("drive", "12_hbv_fem_validation.py (1D-Balken 4x4, Bestand)",
     "private:drive", "eigen", "vv", "§1", "DEFEKT",
     "Einheitenfehler EI N*mm2 mit kN/m -> w Faktor 1e9; nicht wiederverwenden", "bestand defect legacy"),
    ("drive", "13_hbv_fem_validation_plot.py (Biegelinie-Plot)",
     "private:drive", "eigen", "software", "§1", "CHK",
     "nicht gelesen", "plot legacy"),
    ("drive", "14_FEM_REFERENCE_MODEL.md (6 Phasennamen KB-Prozess)",
     "private:drive", "eigen", "governance", "§1", "VER",
     "140 Byte, keine FEM-Methodik", "phases legacy"),
    ("drive", "rfem6_model_export.json (RFEM 6.06, global_z_down)",
     "private:drive", "eigen", "software", "§2b I/O", "VER",
     "3 Duplikate; Referenz fuer Konventions-Mapping", "rfem io mapping"),
    ("artifact", "Autor-Pruefprototyp v1.2 (Releases, Schraeglager, Temperatur, Lasten)",
     "local:prototype", "eigen", "vv", "§2a", "VER(run)", "B13-B20 PASS", "oracle prototype v12"),
    ("paper", "Tong 1969 Exact solution of certain problems by FEM (AIAA J 7(1):178-180)",
     "https://doi.org/10.2514/3.5067", "closed", "theory", "§2 knotenexakt,T13", "VER(OpenAlex)",
     "Knotenexaktheit 1D bei konsistenten Lasten; Hinweis ID04", "tong nodal exactness"),
]

# Lizenzfelder getrennt von Quellen-/Bibliographiestatus (Review ID04): url_or_id -> (spdx, status, evidence)
LICENSES: dict[str, tuple[str, str, str]] = {
    "https://calfem-python-manual.readthedocs.io/en/latest/beam2e.html": ("MIT", "PERMISSIVE", "PyPI calfem-python 3.6.16 license=MIT"),
    "https://github.com/calfem/calfem-python": ("MIT", "PERMISSIVE", "PyPI calfem-python 3.6.16 license=MIT + Classifier"),
    "https://github.com/JWock82/Pynite": ("MIT", "PERMISSIVE", "PyPI PyniteFEA 3.2.2 license_expression=MIT"),
    "https://github.com/ritchie46/anaStruct": ("LGPL-3.0-only", "WEAK_COPYLEFT", "sdist anastruct-1.7.1/LICENSE.txt (sha256 176527fe...); PyPI-Metadaten GPL-3.0-or-later"),
    "https://openseesdocumentation.readthedocs.io/en/latest/developer/license.html": ("LicenseRef-UC-Regents", "RESTRICTED_NC_DO_NOT_BUNDLE", "OpenSees-Lizenzseite (E2-Abruf); README OpenSeesPy lt. ID04"),
    "https://doi.org/10.1016/j.softx.2017.10.009": ("CC-BY-4.0", "PUBLICATION_OA", "OpenAlex license=cc-by (nur Paper)"),
    "https://doi.org/10.2514/3.5067": ("n/a", "PUBLICATION_CLOSED", "OpenAlex oa_status=closed; nur zitieren"),
}
LIC_FIELDS = ("license_spdx", "license_status", "license_evidence")

QUERIES: list[str] = [
    "Euler-Bernoulli beam finite element stiffness matrix",
    "direct stiffness method plane frame Python",
    "Hermite cubic beam element nodal exactness",
    "consistent nodal load vector beam element",
    "Lagrange multiplier boundary conditions finite element",
    "stiffness matrix conditioning scaling frame structures",
    "finite element verification benchmark beam frame",
    "Stabwerk Steifigkeitsmatrix Weggroessenverfahren",
]

ENGINES: dict[str, str] = {
    "openalex": "https://openalex.org/works?search={q}",
    "arxiv": "https://arxiv.org/search/?query={q}&searchtype=all",
    "scholar": "https://scholar.google.com/scholar?q={q}",
    "core": "https://core.ac.uk/search?q={q}",
    "base": "https://www.base-search.net/Search/Results?lookfor={q}",
    "semanticscholar": "https://www.semanticscholar.org/search?q={q}",
    "sciencedirect": "https://www.sciencedirect.com/search?qs={q}",
    "ieee": "https://ieeexplore.ieee.org/search/searchresult.jsp?queryText={q}",
    "mdpi": "https://www.mdpi.com/search?q={q}",
    "repositum_tuwien": "https://repositum.tuwien.at/discover?query={q}",
    "site_tugraz": "https://www.google.com/search?q=site%3Atugraz.at+{q}",
    "github": "https://github.com/search?q={q}&type=repositories",
}

FIELDS = ("kind", "title", "url_or_id", "license", "domain", "plan_ref", "verified",
          "notes", "tags")


def build_records() -> list[dict[str, str]]:
    """Quellen -> Records mit stabiler ID FEM-S###."""
    recs: list[dict[str, str]] = []
    for i, row in enumerate(SOURCES, start=1):
        lic = LICENSES.get(row[2], ("n/a", "n/a", ""))
        rec = {"src_id": f"FEM-S{i:03d}", **dict(zip(FIELDS, row)), **dict(zip(LIC_FIELDS, lic)),
               "retrieved": RETRIEVED}
        recs.append(rec)
    return recs


def build_links() -> list[dict[str, str]]:
    """Generierte Such-URLs (Status GEN = nicht abgerufen)."""
    links: list[dict[str, str]] = []
    for qi, q in enumerate(QUERIES, start=1):
        for eng, tpl in ENGINES.items():
            links.append({"link_id": f"FEM-Q{qi:02d}-{eng}", "query": q, "engine": eng,
                          "url": tpl.format(q=quote_plus(q)), "status": "GEN"})
    return links


def write_jsonl(path: Path, recs: list[dict[str, str]], links: list[dict[str, str]]) -> str:
    """JSONL (sortierte Keys) schreiben, SHA-256 zurückgeben."""
    lines = [json.dumps({"type": "source", **r}, ensure_ascii=False, sort_keys=True) for r in recs]
    lines += [json.dumps({"type": "link", **l}, ensure_ascii=False, sort_keys=True) for l in links]
    data = ("\n".join(lines) + "\n").encode("utf-8")
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def write_sqlite(path: Path, recs: list[dict[str, str]], links: list[dict[str, str]],
                 jsonl_sha: str) -> None:
    """SQLite mit FTS5-Volltextindex über Quellen."""
    path.unlink(missing_ok=True)
    con = sqlite3.connect(path)
    cols = ", ".join(("src_id",) + FIELDS + LIC_FIELDS + ("retrieved",))
    con.execute(f"CREATE TABLE sources ({cols})")
    con.execute("CREATE VIRTUAL TABLE sources_fts USING fts5(src_id UNINDEXED, title, notes, "
                "tags, domain, plan_ref)")
    con.execute("CREATE TABLE links (link_id, query, engine, url, status)")
    con.execute("CREATE TABLE meta (key, value)")
    keys = ("src_id",) + FIELDS + LIC_FIELDS + ("retrieved",)
    con.executemany(f"INSERT INTO sources VALUES ({','.join('?' * len(keys))})",
                    [tuple(r[k] for k in keys) for r in recs])
    con.executemany("INSERT INTO sources_fts VALUES (?,?,?,?,?,?)",
                    [(r["src_id"], r["title"], r["notes"], r["tags"], r["domain"],
                      r["plan_ref"]) for r in recs])
    con.executemany("INSERT INTO links VALUES (?,?,?,?,?)",
                    [tuple(l[k] for k in ("link_id", "query", "engine", "url", "status"))
                     for l in links])
    con.executemany("INSERT INTO meta VALUES (?,?)",
                    [("version", VERSION), ("retrieved", RETRIEVED), ("jsonl_sha256", jsonl_sha),
                     ("ssot", "fem_index.jsonl (SQLite wird deterministisch daraus gebaut; FTS5 contentful, kein Trigger noetig)")])
    con.commit()
    con.close()


def write_linklist_md(path: Path, links: list[dict[str, str]]) -> None:
    """Linkliste als MD (Format #NR, NAME, URL)."""
    out = ["# FEM-INDEX Linklisten (generiert, Status GEN = nicht abgerufen)", ""]
    for q in QUERIES:
        out += [f"## {q}"]
        out += [f"#{l['link_id']}, {l['engine']}, {l['url']}" for l in links if l["query"] == q]
        out.append("")
    path.write_text("\n".join(out), encoding="utf-8")


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    recs, links = build_records(), build_links()
    sha = write_jsonl(out_dir / "fem_index.jsonl", recs, links)
    write_sqlite(out_dir / "fem_index.sqlite", recs, links, sha)
    write_linklist_md(out_dir / "fem_index_linklist.md", links)
    print(f"sources={len(recs)} links={len(links)} jsonl_sha256={sha}")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
