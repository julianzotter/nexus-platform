#!/usr/bin/env python3
"""nexus_canon.py -- NEXUS Canonical Source Freeze, TOC-Generator und Bereinigung.

Logik (Vorschlag v1.1, ID03-Review REVIEW_PASS_WITH_MINOR_FIXES, 2026-12-15):
  * 1 Bootloader -> _TOC_STEUERDATEIEN.md (feste Drive-ID) -> 4 kanonische Steuerdateien.
  * TOC + _AGBS = ALWAYS, Manifest/Baseline = ON_DEMAND, Troubleshooting = ON_BLOCKER.
  * ACTIVE = released AND hash_ok  (hash_ok = SHA-256 Ist == freigegebener SHA-256).
  * TOC wird IN PLACE ueberschrieben (gleiche Datei = gleiche Drive-ID); alte Fassung -> _ALT.
  * TOC-Manipulation: SHA des TOC gegen letzte Log-Zeile -> TOC_TAMPERED (Meldung, keine Sperre).
  * Bereinigung: nur umbenennen (_DUPLICATE_/_SUPERSEDED_), nie loeschen (R1). Default Dry-Run.

Befehle:
  check                 nur lesen: Status je Datei, Exit 0 wenn alle ACTIVE, sonst 2
  freeze  --by ID06     Ist-SHA-256 als Referenz in tools/nexus_canon.json, released=false (-> PR)
  release --by ID01 --key agbs|all   released=true (nur ID01)
  write-toc             TOC in place schreiben + Log-Zeile
  cleanup [--apply]     Duplikate/Altfassungen finden; --apply benennt um (move-only)

Nur Standardbibliothek (tiktoken optional). Python >= 3.9.

v1.0.3 (ID01-GO 2026-12-16): Token exakt zaehlen, sonst 1 Token je Byte. Bytes/3,3 entfaellt.
v1.0.4 (ND-20261216-1834): TOC-Drive-ID aus NEXUS_TOC_DRIVE_ID statt im Code (oeffentliches Repo).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SSOT_DEFAULT = Path(os.environ.get(
    "NEXUS_SSOT_ROOT", r"G:\Meine Ablage\_developement\LLM-LOCAL-SSOT"))
TOC_REL = "WORK/_TOC_STEUERDATEIEN.md"
# v1.0.4: TOC-Drive-ID nicht im oeffentlichen Repo; lokal per Umgebungsvariable setzen.
TOC_DRIVE_ID = os.environ.get("NEXUS_TOC_DRIVE_ID", "UNSET_NEXUS_TOC_DRIVE_ID")
LOG_REL = "LLM-HISTORY-LOG/nexus_canon_log.jsonl"   # Annahme lokaler Pfad, per --log aenderbar
BUDGETS = (54_000, 128_000, 256_000, 400_000, 1_000_000)
THRESHOLDS = (0.60, 0.75, 0.85)
CANON_DEFAULT = Path(__file__).with_name("nexus_canon.json")   # PR-geprueft, nicht in WORK
SKIP_PARTS = ("_ALT", "_ARCHIVE", "_SUPERSEDED_", "_DUPLICATE", ".git", "node_modules")

DEFAULT_CANON: list[dict[str, Any]] = [
    {"key": "agbs", "name": "_AGBS.md", "path": "WORK/_AGBS.md",
     "drive_id": "10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg", "version": "v007.4", "load": "ALWAYS"},
    {"key": "manifest", "name": "00_NEXUS_MANIFEST", "drive_id": "1POfiQCWHDU_7iVMj_A2X3mxNvEjR5Lvn",
     "path": "00_NEXUS_MANIFEST__CURRENT__2026-09-28.md", "version": "ROLES-v1.4", "load": "ON_DEMAND"},
    {"key": "baseline", "name": "00_NEXUS_BASELINE r3", "drive_id": "1pU3N_82s_6tkgEqQYdobHmyaYh8bu9cz",
     "path": "00_NEXUS_BASELINE_INSTRUCTIONS__CURRENT__2026-11-27_r3.md", "version": "r3", "load": "ON_DEMAND"},
    {"key": "troubleshooting", "name": "_TROUBLESHOOTING.md", "path": "WORK/_TROUBLESHOOTING.md",
     "drive_id": "1OXKmuSPdXTwwy3AfECQR4hRm1iNu_4JR", "version": "v001", "load": "ON_BLOCKER"},
]

try:
    import tiktoken
    _ENC = tiktoken.get_encoding("o200k_base")
    TOKEN_METHOD = "gezaehlt mit o200k_base"
except Exception:  # offline oder nicht installiert
    _ENC = None
    TOKEN_METHOD = "Obergrenze 1 Tok je Byte"
CLEANUP_EXACT = {"_AGBS.md", "_FRONTMATTER.md", "_TROUBLESHOOTING.md", "_TOC_STEUERDATEIEN.md"}
CLEANUP_PREFIX = ("00_NEXUS_MANIFEST__", "00_NEXUS_BASELINE_INSTRUCTIONS__")


@dataclass
class Status:
    key: str
    exists: bool
    size: int | None
    sha256: str | None
    tokens: int | None
    hash_ok: bool
    released: bool

    has_ref: bool = False

    @property
    def active(self) -> bool:
        """ACTIVE = released AND hash_ok (ID01-Vorgabe 2026-12-15)."""
        return self.released and self.hash_ok

    @property
    def status(self) -> str:
        if not self.exists:
            return "MISSING"
        if not self.has_ref:
            return "HASH_REFERENCE_MISSING"
        if not self.hash_ok:
            return "HASH_MISMATCH"
        return "ACTIVE" if self.released else "NOT_RELEASED"


def now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def count_tokens(data: bytes) -> int:
    """Exakt mit o200k_base, sonst sichere Obergrenze 1 Token je UTF-8-Byte."""
    if _ENC is None:
        return len(data)
    return len(_ENC.encode(data.decode("utf-8", "replace"), disallowed_special=()))


def read_canon(canon_path: Path) -> list[dict[str, Any]]:
    """Kanon aus Repo-JSON (Review per PR). Fehlt die Datei -> Defaults ohne Hash (fail closed)."""
    if not canon_path.is_file():
        return json.loads(json.dumps(DEFAULT_CANON))
    data = json.loads(canon_path.read_text(encoding="utf-8"))
    keys = sorted(e["key"] for e in data)
    if keys != sorted(e["key"] for e in DEFAULT_CANON):
        raise ValueError(f"CANON_INVALID: Schluessel {keys}")
    return data


def save_json(canon_path: Path, canon: list[dict[str, Any]]) -> None:
    canon_path.write_text(json.dumps(canon, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def evaluate(root: Path, entry: dict[str, Any]) -> Status:
    p = root / entry["path"]
    if not p.is_file():
        return Status(entry["key"], False, None, None, None, False, bool(entry.get("released")))
    size = p.stat().st_size
    sha = sha256_file(p)
    approved = entry.get("approved_sha256")
    return Status(entry["key"], True, size, sha, count_tokens(p.read_bytes()),
                  bool(approved) and sha == approved, bool(entry.get("released")), bool(approved))


def last_toc_sha(log: Path) -> str | None:
    if not log.is_file():
        return None
    last = None
    for line in log.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            last = rec.get("toc_sha256", last)
    return last


def tamper_state(toc: Path, log: Path) -> str:
    """OK | NO_BASELINE | TOC_MISSING | TOC_TAMPERED."""
    if not toc.is_file():
        return "TOC_MISSING"
    ref = last_toc_sha(log)
    if ref is None:
        return "NO_BASELINE"
    return "OK" if sha256_file(toc) == ref else "TOC_TAMPERED"


def append_log(log: Path, record: dict[str, Any]) -> None:
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def budget_lines(start_tokens: int) -> list[str]:
    rows = ["| Budget | 60 % | 75 % | 85 % | Start-Last |", "|---:|---:|---:|---:|---:|"]
    for b in BUDGETS:
        t = [f"{round(b * x / 1000, 1)}k" for x in THRESHOLDS]
        rows.append(f"| {b // 1000}K | {t[0]} | {t[1]} | {t[2]} | {start_tokens / b:.1%} |")
    return rows


def render_toc(canon: list[dict[str, Any]], stats: list[Status], toc_version: str, toc_tokens: int = 0) -> str:
    """v1.0.2 F2: Startlast = TOC + ALWAYS (TOC-Groesse aus Vorlauf)."""
    by = {s.key: s for s in stats}
    start = toc_tokens + sum(by[e["key"]].tokens or 0 for e in canon if e["load"] == "ALWAYS")
    lines = ["---", "name: _TOC_STEUERDATEIEN", f"version: {toc_version}",
             f"drive_id: {TOC_DRIVE_ID}", f"timestamp: \"{now()}\"", "generator: tools/nexus_canon.py",
             "regel: \"ACTIVE = released AND hash_ok; Verweis nur per Drive-ID\"",
             f"all_active: {str(all(s.active for s in stats)).lower()}", "---",
             "# Kanonische Steuerdateien", "",
             "| Datei | Drive-ID | Ver | Bytes | Tok | SHA-256 (Ist) | released | ACTIVE | Status | Laden |",
             "|---|---|---|---:|---:|---|---|---|---|---|"]
    for e in canon:
        s = by[e["key"]]
        lines.append(f"| {e['name']} | {e['drive_id']} | {e['version']} | {s.size} | {s.tokens} | "
                     f"{s.sha256 or 'null'} | {s.released} | {s.active} | {s.status} | {e['load']} |")
    lines += ["", "Laden: TOC + ALWAYS beim Start; ON_DEMAND bei Rollen-/MUST-Bezug; ON_BLOCKER bei Blockern.", "",
              f"## Budget (Startlast TOC+ALWAYS ~{start} Tok, {TOKEN_METHOD})", *budget_lines(start), "",
              "Token-Regel (ID01 2026-12-16): exakt mit dem Tokenizer des Zielmodells zaehlen; "
              "sonst 1 Token je UTF-8-Byte als Obergrenze. Bytes/3,3 nicht mehr verwenden.", "",
              "## Checkpoint", "Resume-MD + unveraenderte Drive-ID/SHA-Verweise; Governance, Rechenwerte, "
              "Hashes nie zusammenfassen.", "",
              "Referenz-Hashes + released: tools/nexus_canon.json im Repo (PR-Review). "
              "Gate: ACTIVE = released AND hash_ok; sonst BOOTSTRAP_BLOCKED.", "#EOF", ""]
    return "\n".join(lines)


def write_in_place(path: Path, text: str, alt_dir: Path) -> dict[str, Any]:
    """Alte Fassung nach _ALT kopieren, dann Inhalt in derselben Datei ersetzen.

    Gleiche Datei (gleiche File-ID/inode) -> Drive for Desktop behaelt die Drive-ID.
    st_ino == 0 (Dateisystem ohne File-ID) -> UNVERIFIABLE.
    """
    data = text.encode("utf-8")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return {"mode": "CREATED", "id_check": "NEW_FILE", "alt": None}
    alt_dir.mkdir(parents=True, exist_ok=True)
    alt = alt_dir / f"{dt.datetime.now():%y_%m_%d_%H%M%S_%f}_{path.name}"   # v1.0.2 F1: eindeutig
    shutil.copy2(path, alt)
    ino_before = path.stat().st_ino
    with path.open("r+b") as f:
        f.seek(0)
        f.write(data)
        f.truncate()
        f.flush()
        os.fsync(f.fileno())
    ino_after = path.stat().st_ino
    if ino_before == 0:
        check = "UNVERIFIABLE"
    else:
        check = "STABLE" if ino_before == ino_after else "ID_CHANGED"
    if path.read_bytes() != data:
        raise IOError("READBACK_FAIL: " + str(path))
    return {"mode": "IN_PLACE", "id_check": check, "alt": str(alt)}


def save_canon(root: Path, toc: Path, log: Path, canon: list[dict[str, Any]], actor: str, action: str) -> int:
    """TOC aus Kanon rendern, in place schreiben, Log-Zeile anhaengen."""
    stats = [evaluate(root, e) for e in canon]
    tamper = tamper_state(toc, log)
    version = f"v1.{dt.datetime.now():%y%m%d%H%M}"
    draft = render_toc(canon, stats, version)
    text = render_toc(canon, stats, version, count_tokens(draft.encode("utf-8")))
    res = write_in_place(toc, text, toc.parent / "_ALT")
    append_log(log, {"ts": now(), "actor": actor, "action": action, "toc_version": version,
                     "toc_sha256": sha256_file(toc), "tamper_before": tamper, **res,
                     "files": {s.key: {"sha256": s.sha256, "active": s.active} for s in stats}})
    print(json.dumps({"toc": str(toc), "tamper_before": tamper, **res}, indent=1))
    return 1 if res["id_check"] == "ID_CHANGED" else 0


def cmd_check(root: Path, toc: Path, log: Path, cp: Path) -> int:
    canon = read_canon(cp)
    stats = [evaluate(root, e) for e in canon]
    out = {"tamper": tamper_state(toc, log), "all_active": all(s.active for s in stats),
           "files": [{**s.__dict__, "active": s.active, "status": s.status} for s in stats]}
    print(json.dumps(out, indent=1))
    return 0 if out["all_active"] and out["tamper"] in ("OK", "NO_BASELINE") else 2


def cmd_freeze(root: Path, toc: Path, log: Path, cp: Path, actor: str) -> int:
    """Ist-Hashes als Referenz-Kandidaten in Repo-JSON; released=false bis ID01."""
    canon = read_canon(cp)
    for e in canon:
        p = root / e["path"]
        if not p.is_file():
            print(f"FREEZE_BLOCKED: fehlt {p}", file=sys.stderr)
            return 2
        new = sha256_file(p)
        if e.get("approved_sha256") != new:
            e.update(approved_sha256=new, released=False, frozen_by=actor, frozen_at=now())
    save_json(cp, canon)
    return save_canon(root, toc, log, canon, actor, "freeze")


def cmd_release(root: Path, toc: Path, log: Path, cp: Path, actor: str, key: str) -> int:
    if actor != "ID01":
        print("RELEASE_DENIED: nur ID01", file=sys.stderr)
        return 2
    canon = read_canon(cp)
    for e in canon:
        if key in ("all", e["key"]):
            if not e.get("approved_sha256"):
                print(f"RELEASE_BLOCKED: {e['key']} nicht gefroren", file=sys.stderr)
                return 2
            e.update(released=True, released_by=actor, released_at=now())
    save_json(cp, canon)
    return save_canon(root, toc, log, canon, actor, f"release:{key}")


def is_candidate(p: Path) -> bool:
    if any(part.startswith(SKIP_PARTS) or part in SKIP_PARTS for part in p.parts):
        return False
    return p.name in CLEANUP_EXACT or p.name.startswith(CLEANUP_PREFIX)


def in_git_repo(p: Path, stop: Path) -> bool:
    """Dateien in Git-Arbeitskopien nie umbenennen (wuerde Repo-Vertraege brechen)."""
    for parent in p.parents:
        if (parent / ".git").exists():
            return True
        if parent == stop:
            return False
    return False


def plan_cleanup(root: Path, scan: Path, toc: Path, cp: Path) -> list[dict[str, Any]]:
    canon = read_canon(cp)
    keep = {(root / e["path"]).resolve() for e in canon} | {toc.resolve()}
    canon_sha = {sha256_file(root / e["path"]) for e in canon if (root / e["path"]).is_file()}
    plan = []
    for p in sorted(scan.rglob("*.md")):
        if not p.is_file() or p.resolve() in keep or not is_candidate(p.relative_to(scan)):
            continue
        if in_git_repo(p, scan):
            continue
        sha = sha256_file(p)
        prefix = "_DUPLICATE_" if sha in canon_sha else "_SUPERSEDED_"
        plan.append({"src": str(p), "dst": str(p.with_name(prefix + p.name)), "sha256": sha,
                     "size": p.stat().st_size, "reason": "hash==kanon" if prefix == "_DUPLICATE_" else "hash!=kanon"})
    return plan


def cmd_cleanup(root: Path, scan: Path, toc: Path, log: Path, cp: Path, actor: str, apply: bool) -> int:
    plan = plan_cleanup(root, scan, toc, cp)
    done = 0
    for item in plan:
        if apply and not Path(item["dst"]).exists():
            os.rename(item["src"], item["dst"])   # Umbenennen im selben Ordner: Drive-ID bleibt
            item["applied"] = True
            done += 1
    append_log(log, {"ts": now(), "actor": actor, "action": "cleanup" + (":apply" if apply else ":dry"),
                     "candidates": len(plan), "renamed": done})
    print(json.dumps({"apply": apply, "candidates": len(plan), "renamed": done, "plan": plan}, indent=1))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "freeze", "release", "write-toc", "cleanup"])
    ap.add_argument("--root", type=Path, default=SSOT_DEFAULT, help="LLM-LOCAL-SSOT")
    ap.add_argument("--log", type=Path, help=f"Default <root>/{LOG_REL}")
    ap.add_argument("--scan", type=Path, help="Cleanup-Suchwurzel, Default = <root>/..")
    ap.add_argument("--by", default="ID06", help="Rollen-ID des Ausfuehrenden")
    ap.add_argument("--key", default="all")
    ap.add_argument("--apply", action="store_true", help="cleanup wirklich umbenennen")
    ap.add_argument("--canon", type=Path, default=CANON_DEFAULT, help="Referenz-JSON (Repo)")
    a = ap.parse_args(argv)
    root = a.root
    toc, log, cp = root / TOC_REL, a.log or root / LOG_REL, a.canon
    if a.command == "check":
        return cmd_check(root, toc, log, cp)
    if a.command == "freeze":
        return cmd_freeze(root, toc, log, cp, a.by)
    if a.command == "release":
        return cmd_release(root, toc, log, cp, a.by, a.key)
    if a.command == "write-toc":
        if TOC_DRIVE_ID.startswith("UNSET"):  # v1.0.4: nie eine TOC ohne echte Drive-ID schreiben
            print("BOOTSTRAP_BLOCKED: NEXUS_TOC_DRIVE_ID nicht gesetzt", file=sys.stderr)
            return 2
        return save_canon(root, toc, log, read_canon(cp), a.by, "write-toc")
    return cmd_cleanup(root, a.scan or root.parent, toc, log, cp, a.by, a.apply)


if __name__ == "__main__":
    sys.exit(main())
