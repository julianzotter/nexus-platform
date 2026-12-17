"""Replay the synthetic evidence and exact decimal comparison."""
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

assets = Path(__file__).resolve().parent
raw = (assets / "synthetic-rule.txt").read_bytes()
chunk = json.loads((assets / "knowledge.jsonl").read_text(encoding="utf-8"))
digest = hashlib.sha256(raw).hexdigest()
if digest != chunk["source_sha256"]:
    raise ValueError("Source hash mismatch")

start = chunk["anchor"]["byte_start"]
end = chunk["anchor"]["byte_end"]
if not 0 <= start < end <= len(raw):
    raise ValueError("Source anchor outside source bytes")
if raw[start:end].decode("utf-8") != chunk["text"]:
    raise ValueError("Source text mismatch")

match = re.fullmatch(r"The sample length shall be at most ([0-9]+\.[0-9]+) (mm)\.", chunk["text"])
if match is None or match.groups() != (chunk["rule"]["limit"], chunk["rule"]["unit"]):
    raise ValueError("Rule metadata does not match the anchored source text")

def check_length(value: str, unit: str) -> str:
    if unit != chunk["rule"]["unit"]:
        return "UNBESTIMMT"
    measurement = Decimal(value)
    if not measurement.is_finite() or measurement < 0:
        return "UNBESTIMMT"
    limit = Decimal(chunk["rule"]["limit"])
    return "PASS" if measurement <= limit else "FAIL"

checks = {
    "below": check_length("12.49", "mm"),
    "edge": check_length("12.50", "mm"),
    "above": check_length("12.51", "mm"),
    "unknown_unit": check_length("12.50", "unknown"),
}
expected = {"below": "PASS", "edge": "PASS", "above": "FAIL", "unknown_unit": "UNBESTIMMT"}
if checks != expected:
    raise ValueError(f"Unexpected comparison results: {checks}")
print(json.dumps({"checks": checks, "chunk_id": chunk["chunk_id"], "source_sha256": digest}, sort_keys=True))
