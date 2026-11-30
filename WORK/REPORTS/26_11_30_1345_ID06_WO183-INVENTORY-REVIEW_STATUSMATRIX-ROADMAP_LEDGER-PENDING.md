---
name: 26_11_30_1345_ID06_WO183-INVENTORY-REVIEW_STATUSMATRIX-ROADMAP_LEDGER-PENDING
description: ID06 run 1 of #183 (successor of WO122) – review of read_only_refresh.py + fixes + isolated tests; task/status/rating matrix; NEXT-TRUE-RUNS roadmap
version: v1.0
status: AUTHOR_TESTED / INDEPENDENT_REVIEW_PENDING / REGISTRATION_PENDING / NO_RELEASE
timestamp: "2026-11-30T13:45+01:00"
agent_id: ID06
agent_name: Claude (technical reviewer)
runtime: claude.ai cloud session (Linux container, Python 3.13.18) + Drive connector + gh REST
model_id: claude-opus-5-5
auftrag: "ID01 2026-11-30 13:42 WEITER/NEXT-RUN/GO-AHEAD-WITH-IMPLEMENTATION; 13:43 matrix + roadmap"
base_commit: 9c245c788c026c6df7528cc1640f5051ff09a1ba
tasks_erledigt: ["#183 T1 static review", "#183 T3 isolated tests (13)", "fixes P1-P7", "#183 T2 compatibility check (static)"]
tasks_offen: ["#183 T3 live Windows run", "#183 T4 monitor + panel API spec", "WO122 P1/P2/P3/P4/P6", "ledger number"]
probleme: ["ledger main=0254 vs PR #180 0255-0269 + Drive 0270 → no allocation possible", "no live Windows/G: evidence"]
offene_fragen: ["Who merges #180 (ledger)?", "Install inventory as 2nd scheduled task or as supervisor job?"]
---

# ID06 · #183 Run 1 · Inventory review + matrix + roadmap

## 0 Decision note
- "WEITER/GO-AHEAD" interpreted as: continue WO122 (#122) via its current successor **#183** (same scope: inventory, Windows, MCP, SQLite, E2E; recipient ID06). Plausible assumption, no explicit statement.
- Roles v1.2 (AGENTS.md, 2026-11-24): ID02 = ChatGPT Business, ID03 = ChatGPT Private. **Finding F1 from review 26_11_24_2118 is therefore partly obsolete** (label "ID02_CHATGPT-BUSINESS" valid since v1.2).

## 1 Review `local_stack/inventory/read_only_refresh.py` (ID03 pilot)
| # | Severity | Finding | Evidence | Fix |
|---|---|---|---|---|
| P1 | HIGH | `is_symlink()` outside try → a single unreadable file (EACCES) aborts the whole run | test_partial_scan (RED) | lstat inside try, `S_ISREG` |
| P2 | HIGH | Whole run = 1 transaction; exception → rollback, run vanishes without a trace | test_crash (RED) | per-source commit, run=FAILED + error |
| P3 | HIGH | Continuous loop without try → first DB/IO error stops the agent permanently | static | loop catches sqlite3.Error, continues |
| P4 | HIGH | No single-instance guard (2 launches → lock contention, 15 s, crash) | test_single_instance (RED) | OS-advisory lock file, exit 4 |
| P5 | MED | RUNNING row invisible until run end → panel cannot see "running"/"stalled" | test_running_row (RED) | commit RUNNING immediately |
| P6 | LOW | Off-by-one: exactly max_files → PARTIAL | test_exactly_max (RED) | check before insert |
| P7 | MED | Launcher fixed to refresh.example.json → host paths only by editing the repo file | static | `-ConfigPath`, `refresh.local.json` (gitignored) |
| P8 | LOW | Connection never closed (leak per cycle) | static | `con.close()` in finally |
| P9 | LOW | SCHEMA unused, no migration | static | user_version=2, additive ALTER |
| O1 | MED open | Windows junctions (`is_symlink` false) → possible loops/duplicates under %USERPROFILE% | not testable on Linux | Run 2: test on Windows |
| O2 | LOW open | No full-file hash (by design: path/size/mtime) – content changes with identical mtime undetected | design | accept or document |

Exit codes new: 0 OK · 2 PARTIAL/UNAVAILABLE · 3 FAILED · 4 ALREADY_RUNNING.

## 2 Compatibility (#183 T2, static)
- `Install-NexusLocal.ps1` registers only `NEXUS-LocalStack`; inventory launcher installs nothing → **no duplicate task**.
- `nexus_local/supervisor.py`: no inventory job → no double scan.
- DB `%LOCALAPPDATA%\NEXUS\inventory\` separate from bridge DB → no lock conflict.
- Status: **PASS (static)**, live check open.

## 3 Test evidence (isolated, Linux)
| Run | Code | Result |
|---|---|---|
| Baseline | main 9c245c7 (sha256 bc542e89…) | 8 pass / **5 fail** (P1,P2,P4,P5,P6) |
| After fix | read_only_refresh.py sha256 a6f14b0b… | **13/13 pass** |
| Regression | tests/test_local_stack.py | 46/46 pass |
| Full suite | tests/ | 522 pass, 2 fail = `test_data_dashboard` (fails on main too, shallow clone/history) |
- Test file: `tests/test_inventory_refresh.py` sha256 89f5ad59…
- Covered: first scan, delta, idempotency, unavailable mount, partial, max/overflow, DB in source, mode guard, source unchanged (read-only), crash→FAILED, single instance, RUNNING visibility.
- **Not covered:** live Windows, G: mount (Drive for desktop), junctions, real DB lock 15 s, restart after reboot.
- Own fixes = author tests, **not an independent review** (ID03/ID07 required).

## 4 TASKS · STATUS · COMPLETION · RATING
Rating: ✅ done+evidence · 🟡 partial · ❌ open · ⛔ blocked

| ID | Task | Owner | Status | % | Rating | Evidence / gap |
|---|---|---|---|---|---|---|
| WO122-P1 | Bootstrap/START_ACK ID02–ID08 | ID02 | ❌ | 0 | ⛔ | no ACK matrix |
| WO122-P2 | Capability matrix per runtime | ID02/ID06 | 🟡 | 20 | 🟡 | only ID06 runtime implicitly proven (Drive/GH write) |
| WO122-P3 | 3× E2E (order→ACK→write→hash→ledger→PR→review) | ID06 | 🟡 | 30 | 🟡 | write+PR proven; ACK/ledger missing |
| WO122-P4 | OAuth/sync repair | ID01 | 🟡 | 60 | 🟡 | #181: "refresh successful again" (not independently tested by ID06) |
| WO122-P5 | Governance/register single writer | ID06 | ⛔ | 40 | ⛔ | ledger fork main↔#180 |
| WO122-P6 | Local inventory Windows | ID06/ID03 | 🟡 | 45 | 🟡 | code+tests ✅, live ❌ |
| #183-T1 | Static review inventory | ID06 | ✅ | 100 | ✅ | §1 |
| #183-T2 | Compatibility installer/supervisor | ID06 | 🟡 | 70 | 🟡 | static PASS, live open |
| #183-T3 | Isolated tests | ID06 | 🟡 | 75 | 🟡 | 13/13 Linux; Windows open |
| #183-T4 | Monitor + panel API spec | ID06 | ❌ | 0 | ❌ | Run 3 |
| R-X1 | OAuth re-auth | ID01 | 🟡 | – | 🟡 | per #181 |
| R-X2 | WO owner/assignee + delivery | ID01 | ❌ | 0 | ⛔ | #122/#183 without assignee |
| R-X6 | Ledger entries ID06 reports | ID06 | ⛔ | 0 | ⛔ | depends on #180 merge |
| **Total** | | | | **≈38 %** | 🟡 | |

## 5 NEXT-TRUE-RUNS (prioritised, 1 run = 1 token window)
| Prio | Run | Content | Precondition | Acceptance (binary) |
|---|---|---|---|---|
| 1 | R2 Ledger unblock | Review+merge #180, then allocate numbers for 26_11_24_2118 + this report, rename (move-only) | ID01 merge approval #180 | `report_ledger.py check` OK, 0 duplicates |
| 2 | R3 Independent review | ID03/ID07 review PR (this fix) | PR open | review comment PASS/FAIL per P1–P9 |
| 3 | R4 Windows live | `Start-NexusInventory.ps1 -Once` on PC1+PC2 with refresh.local.json; junction test | ID01 starts it locally (or device bridge with Windows shell) | 2 run IDs, sources status, DB rows, stdout as receipt |
| 4 | R5 Monitor/panel API spec (#183-T4) | Endpoints `/health`, `/inventory/age`, `/runs/last`, `/wo/status`, stalled rule (RUNNING > 2×interval) | R4 data | spec + schema + read-only test |
| 5 | R6 Scheduler integration | inventory as supervisor job **or** 2nd task – one only | ID01 decision (open question) | exactly 1 task/job, 3 scheduled cycles evidenced |
| 6 | R7 E2E ×3 | WO→ACK→exec→Drive write→readback SHA→ledger→PR→review→ID01 gate | R2, R6 | 3 complete chains |
| 7 | R8 ACK matrix ID02–ID08 | START_ACK per role, capability receipt | delivery path per agent | matrix without UNVERIFIED for active roles |

## 6 Filing
- GitHub: branch `id06/inventory-refresh-v0.2` + PR, comment #183
- Drive WORK: this file (ID in chat log)
- Verification: SHA-256 local; Drive size vs. local
- Report log: LLM-HISTORY-LOG **not updated** (open) · Ledger: PENDING (see R2)

LOG: 2026-11-30T13:45+01:00 · ID06 · #183 Run 1 · AUTHOR_TESTED · REGISTRATION_PENDING
