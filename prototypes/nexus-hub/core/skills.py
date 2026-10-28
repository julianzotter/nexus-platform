"""Skill-Registry (agentskills.io-Format) mit Human-Gate: nur freigegebene Skills sind nutzbar."""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from .db import ROOT, conn

SKILLS_DIR = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def parse_skill(path: Path) -> dict:
    text = path.read_text("utf-8").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m:
        raise ValueError("Frontmatter fehlt")
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


def validate(path: Path) -> list[str]:
    errs = []
    try:
        fm = parse_skill(path)
    except Exception as e:
        return [str(e)]
    name, desc = fm.get("name", ""), fm.get("description", "")
    if not (1 <= len(name) <= 64 and NAME_RE.match(name)):
        errs.append("name: 1-64 Zeichen, nur a-z0-9 und '-'")
    if name != path.parent.name:
        errs.append("name muss dem Ordnernamen entsprechen")
    if not desc or len(desc) > 1024:
        errs.append("description: 1-1024 Zeichen")
    return errs


def scan() -> list[dict]:
    """Registriert neue Skills als 'pending' (Status bestehender bleibt erhalten)."""
    out = []
    with conn() as c:
        for p in sorted(SKILLS_DIR.glob("*/SKILL.md")):
            errs = validate(p)
            if errs:
                out.append({"name": p.parent.name, "status": "invalid", "errors": errs})
                continue
            fm = parse_skill(p)
            c.execute("INSERT OR IGNORE INTO skills(name,path,description) VALUES(?,?,?)",
                      (fm["name"], str(p.relative_to(ROOT)), fm["description"]))
    return list_skills() + [o for o in out if o["status"] == "invalid"]


def list_skills() -> list[dict]:
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM skills ORDER BY name")]


def approve(name: str, who: str) -> bool:
    if not who.strip():
        return False
    with conn() as c:
        cur = c.execute("UPDATE skills SET status='approved', approved_by=?, approved_at=? WHERE name=?",
                        (who.strip(), datetime.now().isoformat(timespec="seconds"), name))
    return cur.rowcount > 0


def revoke(name: str) -> None:
    with conn() as c:
        c.execute("UPDATE skills SET status='pending', approved_by=NULL, approved_at=NULL WHERE name=?", (name,))


def is_usable(name: str) -> bool:
    with conn() as c:
        r = c.execute("SELECT status FROM skills WHERE name=?", (name,)).fetchone()
    return bool(r and r["status"] == "approved")
