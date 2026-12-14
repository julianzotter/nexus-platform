"""Rebuild the public-safe c't Knowledge Orbit from its reviewed snapshot.

Standard library only. No network, private-source lookup or data refresh.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent


def safe_json(value: Any) -> str:
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return text.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def load_public_data(path: Path) -> dict[str, Any]:
    raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    if data.get("meta", {}).get("edition") != "PUBLIC_SAFE_REVIEW_COPY":
        raise ValueError("Input must be the reviewed PUBLIC_SAFE_REVIEW_COPY snapshot")
    if not isinstance(data.get("records"), list):
        raise ValueError("Missing records array")
    text = json.dumps(data, ensure_ascii=False)
    if re.search(r"https?://(?:drive|docs)\.google\.com/|gdrive:", text, re.I):
        raise ValueError("Private provider references must not enter the public build")
    return data


def render_html(data: dict[str, Any], source_dir: Path) -> str:
    html = (source_dir / "index.template.html").read_text(encoding="utf-8")
    payloads = {
        "/*__STYLES__*/": (source_dir / "styles.css").read_text(encoding="utf-8"),
        "/*__DATA__*/": safe_json(data),
        "/*__ORBIT__*/": (source_dir / "orbit.js").read_text(encoding="utf-8"),
        "/*__APP__*/": (source_dir / "app.js").read_text(encoding="utf-8"),
    }
    for marker, payload in payloads.items():
        if html.count(marker) != 1:
            raise ValueError(f"Build marker not unique: {marker}")
        html = html.replace(marker, payload)
    if re.search(r"/\*__[A-Z]+__\*/", html):
        raise ValueError("Unresolved build marker")
    return html


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    default_data = ROOT / "knowledge-index.json"
    if not default_data.exists():
        default_data = ROOT / "knowledge-index.json.gz"
    parser.add_argument("--data", type=Path, default=default_data)
    
    parser.add_argument("--src", type=Path, default=ROOT / "src")
    parser.add_argument("--output", type=Path, default=ROOT / "index.html")
    args = parser.parse_args()
    data = load_public_data(args.data)
    raw = render_html(data, args.src).encode("utf-8")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(raw)
    print(json.dumps({"file": args.output.name, "bytes": len(raw),
                      "sha256": hashlib.sha256(raw).hexdigest(),
                      "records": len(data["records"]),
                      "scope": "PUBLIC_SAFE_REVIEW_SNAPSHOT_NOT_DEPLOYMENT"}))


if __name__ == "__main__":
    main()
