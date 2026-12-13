# NEXUS AnythingSearch Discovery · Delta-Ingest · Domain Taxonomy

This package combines the JUL Discovery skill, Drive Changes API poller, Cloud-Delta-to-SQLite SSOT ingestion, domain taxonomy and source inventory.

## New CLI command
`python scripts/nexus_cli.py delta-ingest --db <shadow.sqlite> --delta-json <report.json> [--source-label ...] [--local-root ...]`

The ingest is transactional and idempotent. Tombstones are stored as pending review; no local deletion is performed. Release gate remains `NO_RELEASE_GO`.

## Maintenance
`run_nexus_maintenance_15m.ps1` accepts `-CloudDeltaJson`; if the report exists, it hashes and ingests it. `register_nexus_scheduler_15m.ps1` passes the path on Install and RunNow. Scheduler installation remains a separate explicit operation.

## Verification
10/10 tests pass in this build environment. PowerShell runtime, JUL installation, live Google Drive Changes API, and scheduler activation were not run here.


## RECOVERED-7 SHA-256 verification (read-only)

`python scripts/verify_recovered_7_originals.py --extracted-dir <folder> --manifest <RECOVERED_7_SHA256SUMS.json> [--out-json <report.json>]`

- Checks each expected filename, exact byte count and raw-byte SHA-256.
- Classifies `MISSING`, `AMBIGUOUS`, `SIZE_MISMATCH`, `HASH_MISMATCH`, and `EXACT_MATCH`.
- Rejects duplicate manifest names and malformed SHA-256 values.
- Writes only the optional report, atomically; source files and manifests are read-only.
- `all_verified=true` is an integrity result only; `release_gate` remains `NO_RELEASE_GO`.
