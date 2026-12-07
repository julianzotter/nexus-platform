---
name: WO-YYYYMMDD-ID##-THEMA
version: 0.1.0
ticket_id: null
owner: ID01
role_id: ID##
executor: null
model_id: null
timestamp: "YYYY-MM-DDTHH:MM+01:00"
registration_status: REGISTRATION_PENDING
status: DRAFT
# done: binary acceptance. Every entry = one observable check + the command that proves it.
# The WO is done only when every check passes and the command output is attached to the report.
done:
  - check: "Regression tests for the changed module pass"
    command: "python -m pytest -q tests/test_<module>.py"
  - check: "Report saved in WORK, readback SHA-256 equals local SHA-256"
    command: "sha256sum <local report> ; compare with Drive raw-byte readback"
---
# WO-YYYYMMDD-ID##-THEMA

Goal (one sentence). Scope and boundaries. Inputs with source, revision and hash.
Lint: `python tools/wo_done_lint.py work-orders/<this file>` (concept 0272 #2).
