---
name: CML-RM3 R02 static integration status
version: "1.8.0"
role_id: ID03
run_id: CML-RM3-20261203T0400
status: MATERIAL_DELTA
classification: PUBLIC_SAFE
review_status: REVIEW_PENDING
release_status: NO_RELEASE
---
# R02 static source checkpoint
Exact main f6551d57553c14239079cec1c61980c67542620c. Inventory v0.2 code/CI available (PR #190); live Windows, actual MCP/Sites, SQLite, autostart and cloud API/OAuth inventory NOT_TESTED. Source-only findings, not observed production incidents:
- HIGH: local-only DB placement not fully enforced by load_config; only scanned-source containment is rejected. Require explicit local storage policy and negative fixtures.
- MED: persisted RUNNING row lacks interrupted-run reconciliation on restart; add under existing lock and test process interruption in isolation.
- Existing supervisor wiring lacks explicit inventory task; use existing supervisor and read-only status adapter, no duplicate backend/task.
Sources: local_stack/inventory/read_only_refresh.py lines 152-217; local_stack/nexus_local/wiring.py; local_stack/windows/Install-NexusLocal.ps1; tests/test_inventory_refresh.py.
R01: 0/3 complete correlated scheduled cycles proven; #73. R03: migration REQUESTED, #55. R04 production BLOCKED. WIKI02 historical exact-head CI FAILURE (PR #184); PR #180/#185/#186/#190 exact-head CI SUCCESS; no submitted PR reviews returned for these five. ID02/04/05/07 independent acceptance outstanding; ID06 start ACK does not constitute independent acceptance.
Reuse #183/#182/#73/#158/#55. No new ticket, scheduler, merge, release, registry or permission mutation. Next: isolated regressions plus target-host evidence; independent review and ID01 gate.
