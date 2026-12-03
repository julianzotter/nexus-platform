---
name: CML-RM3 R02 CI evidence refinement
version: "1.9.0"
role_id: ID03
status: EVIDENCE_REFINED
classification: PUBLIC_SAFE
review_status: REVIEW_PENDING
release_status: NO_RELEASE
---
# R02 / WIKI-02 CI provenance
Historical PR #184 head 122f688220f2b3af1c42efb1c8e109a157ee89cc: CI run 46394375089 failed only the generated design-gallery manifest comparison (four missing HTML entries). Hosted Windows offline diagnostics passed; not target runtime. PR #194 changed only the generated manifest, CI 46545994663 PASS; main f6551d57553c14239079cec1c61980c67542620c push CI 46698016265 PASS. Preserve historical failure, do not imply original head was rerun. No current operational acceptance or independent review; actual Windows/MV3/MCP NOT_TESTED. R01 full E2E BLOCKED; R02 integration REQUESTED (#183); R03 authorized writer migration REQUESTED (#55); R04 production BLOCKED. No new ticket, schedule, merge, or release.
