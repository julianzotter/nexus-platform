"""Explicit local import/validation commands; never fetches remote magazine data."""

from __future__ import annotations

import argparse
import json
import sys

from .core import ArchiveStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import a local magazine catalogue or mapped PDF pages")
    parser.add_argument("--db", required=True, help="SQLite database to create/update")
    parser.add_argument("--archive-root", help="Allowed root of local PDF files")
    commands = parser.add_subparsers(dest="command", required=True)
    csv_command = commands.add_parser("import-csv", help="Import catalogue metadata (no PDF-page inference)")
    csv_command.add_argument("source")
    pdf_command = commands.add_parser("import-pdf", help="Import explicit page ranges from a schema_version=1 manifest")
    pdf_command.add_argument("manifest")
    json_command = commands.add_parser("import-json", help="Import an explicit JSON array of records")
    json_command.add_argument("source")
    commands.add_parser("verify", help="Check SQLite, foreign keys and FTS5 content agreement")
    commands.add_parser("stats", help="Read current coverage statistics")
    args = parser.parse_args(argv)
    try:
        with ArchiveStore(args.db, args.archive_root, readonly=args.command == "stats") as store:
            if args.command == "import-csv":
                result = store.import_csv(args.source)
            elif args.command == "import-pdf":
                result = store.import_pdf_manifest(args.manifest)
            elif args.command == "import-json":
                from pathlib import Path
                path = Path(args.source)
                result = store.import_records(json.loads(path.read_text(encoding="utf-8-sig")), path.name)
            elif args.command == "verify":
                result = store.verify_integrity()
            else:
                result = store.get_statistics()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, PermissionError, FileNotFoundError, UnicodeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
