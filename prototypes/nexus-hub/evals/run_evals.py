"""15 Evals (deterministisch, ohne LLM/Netz). Start: python evals/run_evals.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import math

from core import db, semantic, skills, stack

db.index_folder()
skills.scan()


def t_index_files():
    assert len(db.inventory()) >= 4


def t_idempotent():
    s = db.index_folder()
    assert s["new"] == 0 and s["updated"] == 0 and s["unchanged"] >= 4


def t_search_hit():
    assert any("seilstatik" in h["path"] for h in db.search("Parabel Horizontalzug Seil"))


def t_search_empty():
    assert db.search("xqzvwk") == []


def t_hash_stable():
    assert db.chunk_id("abc", "text") == db.chunk_id("abc", "text") != db.chunk_id("abc", "anderer")


def t_layers():
    assert {r[2] for r in db.inventory()} >= {"fast", "medium", "slow"}


def t_skills_found():
    assert {"onboarding-guide", "markdown-chunking", "cable-statics"} <= {s["name"] for s in skills.list_skills()}


def t_skill_invalid_name(tmp=Path(__file__).parent / "_bad" / "SKILL.md"):
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_text("---\nname: Bad_Name\ndescription: x\n---\n", "utf-8")
    try:
        assert skills.validate(tmp)
    finally:
        tmp.unlink()
        tmp.parent.rmdir()


def t_gate_blocks():
    skills.revoke("cable-statics")
    assert not skills.is_usable("cable-statics")


def t_gate_approve():
    assert not skills.approve("cable-statics", "  ")
    assert skills.approve("cable-statics", "tester") and skills.is_usable("cable-statics")
    skills.revoke("cable-statics")


def t_stack_missing():
    assert "chroma" in stack.check(["chroma"])["missing_requirements"]


def t_stack_conflict():
    assert stack.check(["gemini-live", "openai-realtime", "mcp"])["conflicts"]


def t_cable_value():
    r = semantic.cable(2, 100, 10)
    assert math.isclose(r["H_kN"], 250) and math.isclose(r["Tmax_kN"], math.hypot(250, 100))


def t_cable_crosscheck():
    assert semantic.cable(3.5, 80, 6)["consistent"]


def t_golden_levels():
    skills.revoke("cable-statics")
    g = semantic.golden()
    assert g["levels"]["L1_quelle"] and g["levels"]["L2_berechnung"] and not g["verified"]
    skills.approve("cable-statics", "tester")
    assert semantic.golden()["verified"]
    skills.revoke("cable-statics")


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("t_")]


def run() -> tuple[int, list[str]]:
    lines, ok = [], 0
    for t in TESTS:
        try:
            t()
            ok += 1
            lines.append(f"PASS {t.__name__}")
        except Exception as e:
            lines.append(f"FAIL {t.__name__}: {e!r}")
    return ok, lines


if __name__ == "__main__":
    ok, lines = run()
    print("\n".join(lines), f"\n{ok}/{len(TESTS)} bestanden")
    sys.exit(0 if ok == len(TESTS) else 1)
