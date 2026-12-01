#!/usr/bin/env python3
"""ID05_gpt_backup_check.py v1.0.0 - NEXUS GPT-Backup-Pruefung (R4).
Prueft je GPT-Ordner: Pflichtfelder in backup_m1.md, SHA-256 aller Dateien, Secret-Scan.
Schreibt/vergleicht manifest.sha256.json. Nur lesend, ausser --write-manifest.
Aufruf: python ID05_gpt_backup_check.py <GPT-BACKUP-Ordner> [--write-manifest]
"""
import hashlib, json, re, sys, pathlib, datetime

REQ = ["gpt_id", "name", "status", "captured_at", "method"]
SECTIONS = ["## INSTRUCTIONS", "## CONVERSATION_STARTERS", "## KNOWLEDGE_FILES", "## ACTIONS"]
SECRET = re.compile(r"(sk-[A-Za-z0-9]{16,}|api[_-]?key\s*[:=]\s*['\"]?[A-Za-z0-9]{12,}|Bearer\s+[A-Za-z0-9._-]{20,}|password\s*[:=]\s*\S+|client_secret\s*[:=]\s*\S+)", re.I)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def front(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line and not line.lstrip().startswith("#"):
                k, v = line.split(":", 1)
                out[k.strip()] = v.split("#")[0].strip().strip('"')
    return out

def check_gpt(d: pathlib.Path, write=False):
    r = {"dir": d.name, "findings": [], "files": {}}
    b = d / "backup_m1.md"
    if not b.exists():
        r["findings"].append("MISSING backup_m1.md")
        return r
    t = b.read_text(encoding="utf-8", errors="replace")
    fm = front(t)
    for k in REQ:
        if not fm.get(k) or "XXXX" in fm.get(k, ""):
            r["findings"].append(f"EMPTY field {k}")
    for s in SECTIONS:
        if s not in t:
            r["findings"].append(f"MISSING section {s}")
    m = re.search(r"<<<BEGIN_INSTRUCTIONS>>>\n(.*?)\n<<<END_INSTRUCTIONS>>>", t, re.S)
    if not m or len(m.group(1).strip()) < 20 or m.group(1).strip().startswith("<Volltext"):
        r["findings"].append("INSTRUCTIONS empty/placeholder")
    else:
        ih = hashlib.sha256(m.group(1).encode("utf-8")).hexdigest()
        r["instructions_chars"] = len(m.group(1))
        r["sha256_instructions"] = ih
        if fm.get("sha256_instructions") and fm["sha256_instructions"] != ih:
            r["findings"].append("HASH_MISMATCH sha256_instructions")
    for p in sorted(d.rglob("*")):
        if p.is_file() and p.name != "manifest.sha256.json":
            rel = str(p.relative_to(d))
            r["files"][rel] = {"sha256": sha(p), "bytes": p.stat().st_size}
            if p.stat().st_size == 0:
                r["findings"].append(f"EMPTY_FILE {rel}")
            if p.suffix in (".md", ".yaml", ".yml", ".json", ".txt"):
                if SECRET.search(p.read_text(encoding="utf-8", errors="replace")):
                    r["findings"].append(f"SECRET_SUSPECT {rel}")
    kn = d / "knowledge"
    kc = fm.get("knowledge_count", "0")
    if kc.isdigit() and int(kc) > 0:
        n = len([p for p in kn.glob("*") if p.is_file()]) if kn.exists() else 0
        if n < int(kc):
            r["findings"].append(f"KNOWLEDGE_INCOMPLETE {n}/{kc} (missing_original?)")
    mf = d / "manifest.sha256.json"
    if mf.exists():
        old = json.loads(mf.read_text())
        for rel, v in old.get("files", {}).items():
            cur = r["files"].get(rel)
            if not cur:
                r["findings"].append(f"MANIFEST_FILE_MISSING {rel}")
            elif cur["sha256"] != v["sha256"]:
                r["findings"].append(f"HASH_MISMATCH {rel}")
    if write:
        mf.write_text(json.dumps({"generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                                  "tool": "ID05_gpt_backup_check.py v1.0.0", "files": r["files"]}, indent=2))
    r["status"] = "PASS" if not r["findings"] else "FAIL"
    return r

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    root = pathlib.Path(sys.argv[1]); write = "--write-manifest" in sys.argv
    dirs = [root] if (root / "backup_m1.md").exists() else [p for p in sorted(root.iterdir()) if p.is_dir()]
    res = [check_gpt(d, write) for d in dirs]
    summary = {"checked": len(res), "pass": sum(r["status"] == "PASS" for r in res), "results": res}
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    sys.exit(0 if summary["pass"] == summary["checked"] else 1)

if __name__ == "__main__":
    main()
