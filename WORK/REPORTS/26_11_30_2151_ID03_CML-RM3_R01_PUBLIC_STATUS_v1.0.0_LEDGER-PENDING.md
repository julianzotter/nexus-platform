---
name: 26_11_30_2151_ID03_CML-RM3_R01_PUBLIC_STATUS_v1.0.0_LEDGER-PENDING.md
version: "1.0.0"
role_id: ID03
timestamp: "2026-11-30T21:51:10+01:00"
run_id: CML-RM3-ID03-20261130T215110
workorder_key: CML-RM3
status: PARTIAL
registration_status: REGISTRATION_PENDING
ledger_number: null
review_status: REVIEW_PENDING
release_status: NO_RELEASE
classification: PUBLIC_SAFE
---
# CML-RM3 R01 — technical status projection
One bounded historical evidence check, not a fresh target-runtime execution. Scheduled monitor run [46383587294](https://github.com/julianzotter/nexus-platform/actions/runs/46383587294), attempt 1, succeeded. Twelve local integrity assertions passed, including original archive/receipt byte consistency, registry identity and digest, and internal snapshot digest checks. Consumer ACK not observed. No full R01 cycle established; three correlated cycles, CAS/replay and independent review remain required.
Separate scheduled poll [46339095307](https://github.com/julianzotter/nexus-platform/actions/runs/46339095307) succeeded. Separate delivery [46385865595](https://github.com/julianzotter/nexus-platform/actions/runs/46385865595) recorded CAS COMMITTED/HTTP_412; different parent, no replay proof. Historical scheduler evidence remains FAIL/STALE; current workflow-list retrieval unavailable.
[#189](https://github.com/julianzotter/nexus-platform/pull/189): merged, exact-head CI [46421719483](https://github.com/julianzotter/nexus-platform/actions/runs/46421719483) passed; acceptance thresholds unchanged, independent review pending. Direct unittest invocation precedes declaration of new test class; use discovery/pytest.
R02: #190 exact-head CI passed; Windows/MCP/Sites/host startup NOT_TESTED. WIKI-02: #184 exact-head CI failure, target runtime not tested. R03: registry authority/conflict gate blocked; no allocation or rename. R04 production blocked by R01/R02.
Existing #73/#55/#158/#182/#183 cover next actions. Reviewer and external schedule receipts unverified. No new issue, scheduler, merge or release. Governance and authorized registry writer gates remain open.
