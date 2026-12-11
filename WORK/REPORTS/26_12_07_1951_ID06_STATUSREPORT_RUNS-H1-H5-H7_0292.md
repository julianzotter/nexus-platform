---
tasks: "DONE bootstrap (_AGBS v007.3 active), H1 labels + owner lines, H5 T13 fix (PR #223), H7 done:-lint (PR #223) | OPEN H3 (#191 B1), H4 (#86 CAS), H6 (#183), H8; review of PR #223 by ID02"
problems: "PR #223 CI first run red (PyYAML missing in CI) -> fixed 2889078; ledger 0280/0281 held by open PR #221 -> this report skips to 0282; Control Panel receipt not read (no access path in cloud session)"
open_questions: "D2 deadline #191 (ID01); merge order #220/#223 (both edit app.js, different hunks)"
result: "3 of the 8 planned runs closed (H1, H5, H7); H2 was already done 06.12.; no merge, no release"
name: STATUSREPORT_RUNS-H1-H5-H7
version: v1.0
timestamp: 2026-12-07T19:51+01:00
author: ID06 (Claude, claude.ai cloud session, Claude Code)
ledger_nr: "0282"
registration_status: REGISTRATION_PENDING
source: "plan 0278, decisions 0279; GitHub REST julianzotter/nexus-platform read 2026-12-07; Drive WORK read 2026-12-07"
---
# Runs H1, H5, H7 (plan 0278), 2026-12-07

## 0 BOOTSTRAP_ACK
| Item | Value | Evidence |
|---|---|---|
| Role / runtime | ID06 · Claude Code cloud session · model ID see session (not in repo per policy) | session |
| `_AGBS.md` (canonical, gdrive:10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg) | **v007.3 active**, raw-byte readback sha256 `4476b6fb396a…6b50` = repo mirror `governance/current/_AGBS.md` | Drive download 07.12., `sha256sum` |
| WORK `Folder.md` | read (gdrive:1nDjF78dq3l8PGpXsauzBz1bzHescDSwv, modified 2026-11-16, policy 0.4.0-pilot) | Drive read 07.12. |
| Control Panel receipt | NOT_READ (no authenticated path from this session) | — |
| Drive connector | read PASS; create PASS (this report); content update of foreign files: not available | Drive tools |
| GitHub | REST read/write PASS (labels, comments, PR) | API responses below |

Delta since 0279: the activation of v007.3 in `_AGBS.md` (0279 "PENDING: ID01 runs T01 script") is now verified by readback.

## 1 Run results
| Run | Goal | Done criterion (0278) | Result | Evidence |
|---|---|---|---|---|
| H2 | ID06 START_ACK + SELF_EVAL #145 | comment with evidence | **already DONE 06.12.** (no new action) | #145 comment 2026-12-06 13:46Z |
| H1 | Issue hygiene | 11 closed, 12 labelled, owner line | **DONE**: 11 closed on 06.12. (0279); labels P1–P3 created; 11 open issues labelled (#191 P0 existing); 11 owner/next comments | comments 7492692060 … 7492696451 |
| H5 | #151 T13 `loadData` fix + regression test | red → green, PR | **DONE (author-tested)**, PR #223 | see §2 |
| H7 | RUN-3 `done:` field + lint, CI report-only | lint tests green, lint output attached | **DONE (author-tested)**, PR #223 | see §3 |
| H3 | #191 B1 | — | NOT_RUN (needs P205 inputs in WORK; next run) | — |
| H4 | #86 registry CAS | — | NOT_RUN (needs ID01 go) | — |
| H6, H8 | — | — | NOT_RUN | — |

## 2 H5 · T13 (#151)
- Cause: `loadData` set `state.data = raw` on every new `control-data.json` hash; orders/reports overlaid from WORK were replaced and the stale static report rendered.
- Fix (`apps/control-panel/site/app.js`): `mergeStatic()` keeps a list that carries a WORK overlay (identity check against the last static payload); `applyWorkLists()` validated entry point; order count follows the displayed list; publication line names kept WORK lists.
- Red → green with the ID03 harness from #151 (only environment shims added for `freshness.js`/`uicommand.js`, which `app.js` needs since 01eda7a):
  - unfixed `app.js` (HEAD d254412): `"actual":["STATIC-2","STATIC-2"],"stale_report_rendered":true`, exit 1
  - fixed: `"actual":["WORK-NEW","WORK-NEW"],"stale_report_rendered":false`, exit 0
- Committed test `apps/control-panel/site/tests/t13-loaddata.test.mjs`: 3/3 pass (ID03 scenario, API path, control case without overlay); CI step added.

## 3 H7 · `done:` lint
- `tools/wo_done_lint.py` v1.0.0: WO frontmatter needs `done:` = non-empty list of `{check, command}`. Report-only (_AGBS §7), `--strict`, `--changed-since REF`, `--json`. WO detection: file name token `WO`/`WORKORDER` or frontmatter `name: WO-…`; `WORK/REPORTS` excluded.
- `work-orders/_WO_TEMPLATE.md` (PASS). `tests/test_wo_done_lint.py` 12/12 pass.
- Lint output on current tree:

| Status | File | Problems |
|---|---|---|
| FAIL | `WORK/26_11_24_2344_ID05_WO-SYSTEM-EVAL-OPTIMIERUNG_0242.md` | NO_DONE |
| FAIL | `WORK/26_12_01_1439_ID03_WO-GPT-MIGRATION-MANAGER_LEDGER-PENDING.md` | NO_DONE |
| FAIL | `WORK/26_12_01_1445_ID05_WO_GPT-MIGRATION-MANAGER_v1.0.0_LEDGER-PENDING.md` | NO_DONE |
| PASS | `work-orders/_WO_TEMPLATE.md` | – |

## 4 Checks on this revision (cloud sandbox)
- `python -m pytest -q tests` → 590 passed, 2 failed, 2 skipped; the 2 failures are `test_data_dashboard` (known shallow-clone failures, kit CLAUDE.md).
- `node --test apps/control-panel/site/tests/t13-loaddata.test.mjs` → 3/3.
- `check_ui_surfaces.py` PASS (11) · `report_ledger.py check` OK · `naming_gate` 0 violations.
- GitHub CI PR #223: first run FAIL (`ModuleNotFoundError: yaml`) → fixed in 2889078; rerun result is recorded in the PR, not here.

## 5 Open / next
| Next | Owner | Needs |
|---|---|---|
| Independent review PR #223 (author ≠ reviewer, AGENTS.md §8) | ID02 | — |
| Merge order PR #220 / #223 (both edit `app.js`, separate hunks) | ID01 | — |
| Ledger: PR #221 holds 0280/0281; this branch skips to 0282 → both append to `report-ledger.jsonl`, merge = keep both lines | ID01 at merge | — |
| H3 #191 B1 source revision/hash + YAML repair | ID06 | P205 inputs in WORK, D2 deadline (ID01) |
| H4 #86 CAS registry append | ID06 | ID01 go |
| Add `done:` to the 3 failing WOs | WO authors ID03/ID05 | — |

LOG: 2026-12-07 19:51 ID06 v1.0. No merge, no release, no deletion.
