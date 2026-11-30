# NEXUS read-only workstation refresh pilot (ID03)

Status: PILOT v0.2 / NOT INSTALLED (ID06 review #183: lock, FAILED-runs, per-source commits; tests/test_inventory_refresh.py). Independent local inventory on each Windows device.
Uses only stdlib, local SQLite (WAL), and read-only metadata scanning.
**Not** an MCP server replacement, OAuth collector, Drive API client or live process detector.

## Start (manual pilot)
From PowerShell in this directory:
```powershell
.\Start-NexusInventory.ps1 -Once
```
The launcher uses `-ConfigPath`, else `refresh.local.json` (gitignored, per host), else refresh.example.json. Exit codes: 0 OK, 2 PARTIAL, 3 FAILED, 4 ALREADY_RUNNING.
Continuous test: `.\Start-NexusInventory.ps1 -IntervalSeconds 900`.
This does **not** install Windows Autostart; integrate with existing NEXUS-LocalStack
after checking scheduled tasks, supervisor ownership and independent review.

## Design
Each host writes to its own `%LOCALAPPDATA%\NEXUS\inventory\nexus_inventory.sqlite`.
The cloud SSOT is read only; do not place SQLite DBs on G: or OneDrive.
Tables: sources, items, runs. Source availability is explicit; partial scans retain
old rows rather than falsely deleting them. Changes use path/size/mtime; no full-file hashing.
Do not treat this inventory as an authorization or secrets audit.
No cross-host SQLite replication or automatic cloud writeback.

## Open issues
- Windows service, PID, port and environment probes require a separate restricted adapter.
- Google Drive API delta tokens require an authenticated, scoped connector.
- SQLite schema migrations, file count limits, symlink policy, tests, logging and
  stale-data UX need independent review before operational rollout.
- Local host ID and event deduplication to be reconciled with existing NEXUS registry.
