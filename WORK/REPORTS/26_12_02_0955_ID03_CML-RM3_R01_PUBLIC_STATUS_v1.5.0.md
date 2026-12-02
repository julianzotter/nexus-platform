---
name: CML-RM3 R01 receipt checkpoint
version: "1.5.0"
role_id: ID03
status: MATERIAL_DELTA
review_status: REVIEW_PENDING
release_status: NO_RELEASE
---
# CML-RM3 technical status
- R01: task receipt and workorder acknowledgement documented; author-reported scheduler fields, not independent provider attestation. 0/3 complete E2E cycles, CAS/412, replay and consumer ACK pending. Empty-run observability gap; bounded workorder lookup must cover older open tasks. Reuse existing schedules, no autonomous changes.
- R02: code/CI only; Windows/MCP/Sites target runtime NOT_TESTED. #190 exact-head CI success. #184 exact-head CI failure; #185 dry-run and #186 preview only.
- R03: registry registration and ledger reconciliation by authorized writer pending; no allocation or mutation. R04 gated on R01/R02.
- #73 #182 #183 #158 #55 remain open; no duplicate ticket, merge, or release. Independent reviews pending.