"""Frozen WebUI sources projected through the original registry in a fresh test directory.

This module never opens an existing database or writes the external ledger. Its
output directory contains a private ledger snapshot and must not be published.
Byte identity, a P3 reference and application approval remain separate evidence.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
from contextlib import closing
from pathlib import Path
from typing import Any, TYPE_CHECKING
from urllib.parse import parse_qs, urlparse

from . import ssot

if TYPE_CHECKING:
    import sqlite3

SCOPE = 'ISOLATED_WEBUI_SLICE'
RELEASE = 'NO_RELEASE_GO'
ID_PATTERN = r'[A-Za-z0-9_-]+'
ID_FIELDS = ('provider_file_id', 'drive_id', 'source_id')
URI_FIELDS = ('canonical_uri', 'url', 'path')


def _reference(value: Any, explicit: bool = False, url_only: bool = False) -> str | None:
    if not isinstance(value, str) or not value or value != value.strip():
        return None
    key = re.fullmatch('gdrive:(' + ID_PATTERN + ')', value)
    if key and not url_only:
        return key[1]
    if explicit and not url_only and re.fullmatch(ID_PATTERN, value):
        return value
    try:
        uri = urlparse(value)
    except ValueError:
        return None
    if uri.scheme != 'https' or uri.netloc not in ('drive.google.com', 'docs.google.com'):
        return None
    ids = parse_qs(uri.query, keep_blank_values=True).get('id', [])
    if len(ids) > 1 or (ids and not re.fullmatch(ID_PATTERN, ids[0])):
        return None
    path = re.fullmatch('/file/d/(' + ID_PATTERN + ')/view/?', uri.path)
    if path:
        return path[1] if not ids or ids == [path[1]] else None
    return ids[0] if uri.path == '/open' and len(ids) == 1 else None


def resolve_identity(rows: list[dict[str, Any]], provider_id: str) -> dict[str, Any]:
    """Resolve exact structured references; never infer or allocate an app ID."""
    if not isinstance(provider_id, str) or not re.fullmatch(ID_PATTERN, provider_id):
        raise ValueError('Invalid provider identity')
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError('P3 must contain object rows')
    matches: list[str] = []
    conflict = False
    for row in rows:
        references = {_reference(row.get(k), k in ID_FIELDS) for k in ID_FIELDS + URI_FIELDS}
        references.discard(None)
        if provider_id not in references:
            continue
        row_id = row.get('id')
        malformed = any(row.get(k) not in (None, '') and _reference(row[k], True) is None
                        for k in ID_FIELDS)
        malformed |= any(row.get(k) not in (None, '') and _reference(row[k]) is None
                         for k in ('canonical_uri', 'url'))
        path = row.get('path')
        if isinstance(path, str) and path.lower().startswith(('https:', 'http:', 'gdrive:')):
            malformed |= _reference(path) is None
        if references != {provider_id} or malformed:
            conflict = True
        if not isinstance(row_id, str) or not row_id.strip() or row_id != row_id.strip():
            conflict = True
        else:
            matches.append(row_id)
    if len(matches) > 1:
        conflict = True
    state = 'CONFLICT' if conflict else ('P3_EXACT_REFERENCE' if matches else 'UNRESOLVED')
    return {'state': state, 'p3_ids': sorted(set(matches)), 'canonical_app_id': None}


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON object key')
        result[key] = value
    return result


def _invalid_constant(value: str) -> None:
    raise ValueError('Non-finite JSON value: ' + value)


def _decoder() -> json.JSONDecoder:
    return json.JSONDecoder(object_pairs_hook=_unique_pairs, parse_constant=_invalid_constant)


def parse_p3(raw: bytes) -> list[dict[str, Any]]:
    """Parse JSON or the original const-D HTML inventory without running JavaScript."""
    text = raw.decode('utf-8-sig').strip()
    if text.startswith('['):
        rows = _decoder().decode(text)
    else:
        markers = list(re.finditer(r'\b(?:const|let|var)\s+D\s*=\s*(?=\[)', text))
        if len(markers) != 1:
            raise ValueError('Missing or ambiguous P3 array')
        rows, _ = _decoder().raw_decode(text, markers[0].end())
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError('P3 must contain object rows')
    return rows


def _checked_file(root: Path, entry: Any) -> tuple[Path, bytes]:
    if not isinstance(entry, dict):
        raise ValueError('Invalid frozen-source entry')
    relative = entry.get('path')
    size, digest = entry.get('size_bytes'), entry.get('sha256')
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError('Frozen paths must be relative to the manifest')
    if type(size) is not int or size < 0 or not isinstance(digest, str):
        raise ValueError('Invalid frozen-source size or checksum')
    if not re.fullmatch('[a-f0-9]{64}', digest):
        raise ValueError('A complete lowercase SHA-256 is required')
    path = (root / relative).resolve()
    raw = ssot.stable_read(path)
    if len(raw) != size or ssot.sha(raw) != digest:
        raise ValueError('Frozen-source bytes do not match size and SHA-256')
    return path, raw


def _source_row(source: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, str]:
    provider_id = source.get('provider_file_id')
    if source.get('provider') != 'gdrive' or not isinstance(provider_id, str):
        raise ValueError('Unsupported or missing provider identity')
    if not re.fullmatch(ID_PATTERN, provider_id):
        raise ValueError('Invalid provider identity')
    uri, title = source.get('source_url'), source.get('title')
    if _reference(uri, url_only=True) != provider_id or not isinstance(title, str) or not title.strip():
        raise ValueError('Source title or original URI is invalid')
    keyvalues = source.get('reported_keyvalues', '')
    if not isinstance(keyvalues, str):
        raise ValueError('reported_keyvalues must be text')
    identity = resolve_identity(rows, provider_id)
    if identity['state'] == 'CONFLICT':
        raise ValueError('Conflicting P3 identity')
    return {'source_id': 'gdrive:' + provider_id, 'title': title, 'priority': 'P3',
            'url': uri, 'domain': 'WEBUI', 'provider': 'gdrive',
            'provider_file_id': provider_id, 'hash_reported': source['sha256'],
            'hash_scope': 'Dateibytes', 'size_bytes': str(source['size_bytes']),
            'reported_keyvalues': keyvalues, 'identity_state': identity['state'],
            'p3_ids': ssot.pack(identity['p3_ids']), 'canonical_app_id': '',
            'bytes_verified': 'true', 'engineering_released': 'false',
            'review_pending': 'true', 'release': RELEASE, 'scope': SCOPE}


def _validate(manifest_path: Path) -> tuple[dict[str, Any], bytes, list[dict[str, str]], bytes, int]:
    raw = ssot.stable_read(manifest_path)
    manifest = _decoder().decode(raw.decode('utf-8-sig'))
    if not isinstance(manifest, dict) or type(manifest.get('schema_version')) is not int:
        raise ValueError('Invalid manifest schema')
    if (manifest.get('schema_version'), manifest.get('scope'), manifest.get('release')) != (1, SCOPE, RELEASE):
        raise ValueError('Manifest schema, isolation or release constraint failed')
    sources = manifest.get('sources')
    if not isinstance(sources, list) or not sources:
        raise ValueError('At least one frozen source is required')
    root = manifest_path.resolve().parent
    _, p3_raw = _checked_file(root, manifest.get('p3'))
    _, ledger_raw = _checked_file(root, manifest.get('ledger'))
    if not list(ssot.records(ledger_raw)):
        raise ValueError('A nonempty frozen ledger is required')
    p3_rows = parse_p3(p3_raw)
    rows = []
    for source in sources:
        _checked_file(root, source)
        rows.append(_source_row(source, p3_rows))
    if len({row['source_id'] for row in rows}) != len(rows):
        raise ValueError('Duplicate source identity')
    return manifest, raw, sorted(rows, key=lambda row: row['source_id']), ledger_raw, len(p3_rows)


def _write(path: Path, raw: bytes) -> None:
    with path.open('xb') as stream:
        stream.write(raw)
    if ssot.stable_read(path) != raw:
        raise ValueError('Output readback mismatch')


def _write_inputs(folder: Path, rows: list[dict[str, str]], ledger_raw: bytes) -> None:
    folder.mkdir(mode=0o700)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    values = {'sources.csv': stream.getvalue(), 'directories.csv': 'record_id,name,path\n',
              'gpts.csv': 'Bereich;GPT-ID;GPT-Name\n', 'modules.json': '{"modules":[],"cards":[]}',
              'benchmark.csv': 'case_id,case_title\n'}
    for name, value in values.items():
        _write(folder / name, value.encode('utf-8'))
    _write(folder / 'file-registry.jsonl', ledger_raw)


def _projection(db: sqlite3.Connection) -> dict[str, Any]:
    records = []
    for ident, title, uri, payload in db.execute(
            "SELECT ident,title,uri,payload FROM objects WHERE kind='source' ORDER BY ident"):
        row = json.loads(payload)
        records.append({'artifact_key': ident, 'source_id': ident, 'title': title,
                        'source_uri': uri, 'provider': row['provider'],
                        'provider_file_id': row['provider_file_id'],
                        'sha256': row['hash_reported'], 'size_bytes': int(row['size_bytes']),
                        'reported_keyvalues': row['reported_keyvalues'],
                        'identity_state': row['identity_state'], 'p3_ids': json.loads(row['p3_ids']),
                        'canonical_app_id': None, 'bytes_verified': row['bytes_verified'] == 'true',
                        'engineering_released': False, 'review_pending': True,
                        'release': RELEASE})
    return {'schema_version': 1, 'scope': SCOPE, 'release': RELEASE, 'records': records}


def _logical_sha(db: sqlite3.Connection) -> str:
    statements = {
        'objects': 'SELECT kind,ident,title,priority,domain,uri,payload,digest FROM objects ORDER BY kind,ident',
        'history': 'SELECT * FROM history ORDER BY kind,ident,run',
        'ledger': 'SELECT * FROM ledger ORDER BY line',
        'edges': 'SELECT * FROM edges ORDER BY kind,ident,line,reason',
        'facets': 'SELECT * FROM facets ORDER BY kind,ident,relation,target',
        'search_index': 'SELECT * FROM search_index ORDER BY kind,ident',
    }
    return ssot.sha(ssot.pack({name: db.execute(sql).fetchall()
                              for name, sql in statements.items()}).encode('utf-8'))


def _run_core(dest: Path, rows: list[dict[str, str]], ledger_raw: bytes) -> tuple[dict[str, Any], dict[str, Any]]:
    folder = dest / 'input'
    _write_inputs(folder, rows, ledger_raw)
    with closing(ssot.connect(dest / 'core.sqlite', write=True)) as db:
        first = ssot.ingest(db, folder, folder / 'file-registry.jsonl')
        first_verify = ssot.verify(db)
        repeat = ssot.ingest(db, folder, folder / 'file-registry.jsonl')
        verified = ssot.verify(db)
        if first != 'IMPORTED' or repeat != 'UNCHANGED' or first_verify != verified:
            raise ValueError('Core idempotency failed')
        projection = _projection(db)
        searches = {row['source_id']: ssot.search(db, row['source_id']) for row in rows}
        if any(not any(hit[1] == key for hit in hits) for key, hits in searches.items()):
            raise ValueError('Core source retrieval failed')
        evidence = {'core_import': first, 'repeat_import': repeat, 'core_verify': verified,
                    'comparison': ssot.comparison(db), 'search_results': searches,
                    'logical_state_sha256': _logical_sha(db), 'ledger_records': verified['ledger']}
    return projection, evidence


def build(manifest_path: Path, dest: Path) -> dict[str, Any]:
    """Verify all inputs, then build only in a previously nonexistent directory."""
    manifest_path, dest = Path(manifest_path), Path(dest)
    if dest.exists() or dest.is_symlink():
        raise FileExistsError('Refusing to reuse an existing output or database directory')
    manifest, raw, rows, ledger_raw, p3_count = _validate(manifest_path)
    dest.mkdir(parents=False, mode=0o700, exist_ok=False)
    context = {'schema_version': 1, 'scope': SCOPE, 'release': RELEASE,
               'manifest_sha256': ssot.sha(raw), 'manifest': manifest,
               'source_inventory_scope': 'Only explicitly frozen sources; other inventories are empty test scope'}
    _write(dest / 'context_lock.json', ssot.pack(context).encode('utf-8'))
    projection, evidence = _run_core(dest, rows, ledger_raw)
    projection_raw = ssot.pack(projection).encode('utf-8')
    _write(dest / 'projection.json', projection_raw)
    if ssot.stable_read(manifest_path) != raw:
        raise ValueError('Manifest changed during build')
    for entry in [manifest['p3'], manifest['ledger'], *manifest['sources']]:
        _checked_file(manifest_path.resolve().parent, entry)
    evidence.update(schema_version=1, scope=SCOPE, release=RELEASE, source_count=len(rows),
                    p3_row_count=p3_count, projection_sha256=ssot.sha(projection_raw),
                    core_db_sha256=ssot.sha(ssot.stable_read(dest / 'core.sqlite')),
                    input_bytes_unchanged=True, production_import=False,
                    engineering_released=False, review_pending=True)
    _write(dest / 'evidence.json', ssot.pack(evidence).encode('utf-8'))
    return evidence


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('dest', type=Path)
    args = parser.parse_args()
    print(ssot.pack(build(args.manifest, args.dest)))


if __name__ == '__main__':
    main()
