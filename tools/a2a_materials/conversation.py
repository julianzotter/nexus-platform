"""Markdown conversation export/import (DL/UL button): YAML front matter with a body hash."""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone

SCHEMA = "nexus.a2a_materials.conversation/1.0"
MARK = re.compile(r"^<!-- turn:(user|boss)(?: task=(\S+))? -->$", re.M)


def export_md(context_id: str, turns: list[dict]) -> str:
    body = "".join(f"<!-- turn:{t['role']}{' task=' + t['task_id'] if t.get('task_id') else ''} -->\n"
                   f"{t['text'].rstrip()}\n\n" for t in turns)
    head = ["---", f"schema: {SCHEMA}", f"context_id: {context_id}",
            f"exported_at: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
            f"turns: {len(turns)}", f"body_sha256: {hashlib.sha256(body.encode()).hexdigest()}", "---", ""]
    return "\n".join(head) + body


def import_md(text: str) -> tuple[str, list[dict]]:
    """Parse an exported conversation; fail closed on unknown schema or a changed body."""
    m = re.match(r"^---\n(.*?)\n---\n\n?", text, re.S)
    if not m:
        raise ValueError("missing front matter")
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    if meta.get("schema") != SCHEMA:
        raise ValueError("unknown schema")
    body = text[m.end():]
    if hashlib.sha256(body.encode()).hexdigest() != meta.get("body_sha256"):
        raise ValueError("body_sha256 mismatch")
    marks = list(MARK.finditer(body))
    turns = []
    for i, mk in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        turn = {"role": mk.group(1), "text": body[mk.end():end].strip("\n")}
        if mk.group(2):
            turn["task_id"] = mk.group(2)
        turns.append(turn)
    if len(turns) != int(meta.get("turns", -1)):
        raise ValueError("turn count mismatch")
    return meta["context_id"], turns
