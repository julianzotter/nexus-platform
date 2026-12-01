# CML-RM3 R01 status — 2026-12-01
Role ID03. MATERIAL_DELTA / REGISTRATION_PENDING / NO_RELEASE.
- R01 transport verified: monitor 46548107472, delivery 46548196959, artifact 15440110690; ZIP SHA256 and receipt and registry match, CRC PASS, both payload sidecars match. Consumer ACK NOT_OBSERVED. Scheduler runtime FAIL, 19/168 monitor and 19/336 poller, 0/3 complete correlated scheduled cycles. CAS/replay not retested.
- Mixed-revision evidence in delivered package: evidence.json observed 2026-11-17 vs monitor report 2026-12-01. Integrity does not imply freshness; actual consumer NOT_TESTED. Existing #158.
- #195 merged into review branch only, zero submitted reviews; exact-head CI success. #190 code CI pass; Windows/MCP/Sites NOT_TESTED. #185 dry-run only; #180 merged; historical ledger migration pending. #186 preview only.
- Reviewer ACKs ID02/ID05 pending, ID04 scoped document review via relay; no external task ID/first scheduled run verified; ID06 author evidence, ID07 review pending. Existing #73/#55/#158/#182/#183 remain open. No new ticket, merge or release. Next: actual schedule chain, real target runtime, authorized ledger migration.
