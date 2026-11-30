---
name: NEXUS_OFFICE_BRIDGE_SANDBOX_TESTS
version: v0.2.1
agent_id: ID03
runtime: ChatGPT Private Sandbox
timestamp_utc: 2026-11-30T11:01:04.481Z
status: SANDBOX_TESTS_PASS_WINDOWS_E2E_NOT_TESTED
registration_status: PENDING
release_status: NO_RELEASE
source_zip_sha256: 4903157672f16eb08e57782f1400003fba54dfd137eda8315d27349cd03adfa8
test_results_sha256: 72669d6274be4f0c769896ca49a18ce3546653ea79bf5bfdf5909d2a3c52d4c3
---
# NEXUS Office Local Bridge – Sandbox Test Report v0.2.1


## TL;DR
Original v0.2 in isolated sandbox: 11/13 checks PASS. Two failed: project projection expected projects.status, absent from real Office Intelligence schema 0.3.0; Python py_compile subprocess could not create __pycache__ in sandbox (filesystem permission, not syntax error). Patched projection to use actual projects.id,name and status UNBEWERTET. Retested v0.2.1: 18/18 PASS.


## Tested
- Source schema.sql from Drive https://drive.google.com/file/d/1Hbnr2cTqIoS3JYj3It7SOEncIIh90-Kl/view
- Office bridge ZIP original; patched ZIP in Drive WORK https://drive.google.com/file/d/1Pzq-pLeHlcVEuWxaW0k9xBsClcOqaTPk/view
- ZIP CRC; Python compile() in-memory; SQLite 0.3.0; mail, todos and projects projections; calendar remains empty; missing DB and schema mismatch; source DB unchanged; HTTP GET /health, /api/snapshot, /; POST 405; PUT 501; localhost-only bind; 15-second JS poll; PowerShell launcher present.
- Synthetic SQLite fixture only. No personal emails or calendar entries loaded. No source DB writes.
- HTTP server was actually started on a temporary 127.0.0.1 port in sandbox and shut down after test. This does not test 127.0.0.1:8791 on the user's Windows PC.
- No access to user's localhost, MCP processes, Windows Task Scheduler, Docker, 8000, 3000, or 8791 in this sandbox. Windows live E2E NOT_TESTED.
- Existing GitHub LocalStack scripts inspected via connector: local_stack/nexus_local/supervisor.py and local_stack/windows/Test-NexusLocal.ps1. No installation, restarts, or configuration changes.


## Known gaps / gates
1. Local bridge is a read-only HTTP adapter, NOT a verified MCP client. Existing 8000 gateway requires explicit contract/health and auth review before integrating.
2. Office Intelligence schema 0.3.0 has no projects.status field. Patched v0.2.1 displays UNBEWERTET, not a fabricated operational status.
3. Calendar adapter absent; events remain empty. Source freshness is currently a response generation timestamp, not a verified upstream sync time.
4. Security: localhost browser service has no user authentication; limit to trusted workstation; review HTTP Host/origin and secrets before production.
5. Independent ID04/ID06 peer review and Windows E2E required; NO_RELEASE.


## Artifacts / checksums
- v0.2.1 ZIP: SHA256 4903157672f16eb08e57782f1400003fba54dfd137eda8315d27349cd03adfa8
- JSON test evidence: SHA256 72669d6274be4f0c769896ca49a18ce3546653ea79bf5bfdf5909d2a3c52d4c3
- Patched bridge.py: SHA256 e1a323a50ad8b35129a515e8b2fb07ae6d04e882b7309bfc4f6e8e7e350f5c8c


## Governance and source links
AGBs https://drive.google.com/file/d/10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg/view
Manifest https://drive.google.com/file/d/1POfiQCWHDU_7iVMj_A2X3mxNvEjR5Lvn/view
Baseline https://drive.google.com/file/d/1CdwNHr6i8lMG3k8A939kiznLMw8q7J69/view
WORK https://drive.google.com/drive/folders/1HEcfQaf0JlsMPKXlDOz-z6yrVL72ifgP
GitHub https://github.com/julianzotter/nexus-platform