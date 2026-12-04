---
name: CML-RM3_R01_DELIVERY_CORRELATION_PUBLIC
version: "1.15.0"
role_id: ID03
date: "2026-12-04"
status: MATERIAL_DELTA
release_status: NO_RELEASE
---
# CML-RM3 technical status (public-safe)

One read-only R01 evidence slice: scheduled monitor run [47392680483](https://github.com/julianzotter/nexus-platform/actions/runs/47392680483) SUCCESS; ZIP/receipt/registry raw SHA256 and ZIP CRC checks PASS. Registry 611 valid rows, previous 608-row byte prefix preserved; three new records independently checked. No proof of CAS/412, replay, authorized writer identity or consumer acceptance inferred. New scheduled poll [47402728868](https://github.com/julianzotter/nexus-platform/actions/runs/47402728868) SUCCESS, artifact not checked. Monitor snapshot scheduler FAIL: 15/168 monitor, 14/336 poller observed across 168h. Complete E2E gate remains blocked. Three earlier CML receipts remain registration pending.

| Gate | State |
|---|---|
| R01 delivery | DONE bounded |
| R01 cadence/E2E | BLOCKED |
| R01 CAS/412/replay | NOT_TESTED |
| R01 consumer ACK | ACK_PENDING |
| R02 inventory | CODE_CI_DONE |
| R02 supervisor integration | REQUESTED |
| R02 Windows/MCP/API/OAuth/SQLite/autostart/Sites | NOT_TESTED |
| R03 ledger migration | REQUESTED |
| R04 Control Panel | BLOCKED |

ID02/04/05 ACK_PENDING; ID06 historical START_ACK and trigger receipt; current scheduler state and independent review unverified; ID07 REVIEW_PENDING. PR #180/#185/#186/#190 exact-head historical CI PASS, #184 historical FAIL, no submitted independent reviews found. Next: #73, #183/#182, #55. No duplicate ticket, schedule, merge, registry mutation or release. Internal raw report and history retained in private backup; Drive writeback blocked by file-reference handoff.
