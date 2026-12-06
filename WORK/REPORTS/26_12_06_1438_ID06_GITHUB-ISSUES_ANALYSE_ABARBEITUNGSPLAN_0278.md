---
tasks: "DONE full read of 23 open issues + comments, PR/CI state check | OPEN ID01 decisions D1-D4, then runs H1-H8"
problems: "Repo is PUBLIC (AGBS says private); 0/3 E2E receipts #191; registry writes REGISTRATION_PENDING everywhere; many issues stale or superseded"
open_questions: "D1 repo visibility; D2 #191 baseline + acceptance; D3 close list; D4 AGBS v007.3 release"
result: "Analysis complete; plan proposed; nothing closed or changed on GitHub"
name: GITHUB-ISSUES_ANALYSE_ABARBEITUNGSPLAN
version: v1.0
timestamp: 2026-12-06T14:38+01:00
author: ID06 (Claude, Opus 5.5, claude.ai cloud session)
ledger_nr: "0278"
source: "GitHub REST julianzotter/nexus-platform, read 2026-12-06 14:35-14:40 CET: 23 open issues (bodies + all comments, 136 KB), 0 open PRs, workflow runs"
---
# GitHub issues nexus-platform: analysis and work plan

## 1 Key findings (checked live)
| # | Finding | Evidence | Consequence |
|---|---|---|---|
| F1 | **Repository is public** (`private:false`); `_AGBS` treats it as private; WORK/P205/governance texts are public | REST `repos/…` 14:40; first raised as N3 in #153 (27.11.), never decided | Security P0, ID01 decision |
| F2 | **OAuth/Delivery repaired**: `nexus-delivery` green since 30.11.; 14/14 today incl. "Check Drive credentials" + "Deliver and verify raw bytes" | Actions runs 30.11.-06.12. | OAuth blocker text in #73/#122/#151 is stale |
| F3 | All referenced PRs are merged (#140 #144 #152 #154 #157 #159 #184 #186 #187 #192 #194 #195); 0 open PRs | REST pulls | Remaining open items are reviews, ACKs, E2E receipts, decisions, not code |
| F4 | 9 issues from Oct/early Nov are superseded (#38, #50-#55, #58, #122) | Q1-Q4 ACK and survey moved into #145 SELF-EVAL; #122 into #145 | Close with link |
| F5 | Registry append still `REGISTRATION_BLOCKED_UNSAFE_APPEND` (#86); single writer per `_AGBS` §6.6 = Claude/ID06 | #86, #102, all reports 0272-0278 | Every report stays REGISTRATION_PENDING |
| F6 | Only real engineering deliverable is #191 (P205 FT matrix), 0/3 E2E receipts, B1-B5 open, YAML defect in WO metadata | #191 comment 01.12. | Highest business priority |
| F7 | Pattern: issues are dispatch logs, not tasks (no assignee, no labels except #191, no done criteria, ACK chains) | all | Hygiene + `done:` field (RUN-3) |

## 2 Issue matrix
| Issue | Open remainder | Owner | Action | Prio |
|---|---|---|---|---|
| #191 P205 engineering matrix | B1 source rev/hash + YAML fix; B2 baseline/acceptance; B3 correction batches; B4 reviews; B5 watcher receipts; R4a-f | ID01 (B2), ID06 (B1/B3/B5), ID03/04 (B4) | RUN H3 after D2 | P0 |
| #73 Control Tower | implementation merged; OAuth fixed (F2); remainder = E2E receipts 0/3 | ID03 | close with summary; remainder -> #191 B5 | P1 close |
| #86 Registry registration | CAS writer + plan; OAuth now OK | ID06 (single writer) | RUN H4 registry CAS | P1 |
| #145 Self-eval | ID06 START_ACK + SELF_EVAL (also ID04/05/07/08) | ID06 | RUN H2 (evidence: RUN-2 0272-0277) | P1 |
| #52 ID06 Q1-Q4 ACK | superseded by #145 | ID06 | ACK + close in H2 | P1 close |
| #151 ID02<->ID03 sync | OAuth part solved; **T13 bug** (loadData overwrites WORK lists) open | ID06 fix, ID02 review | RUN H5 | P1 |
| #183 ID06 review CML | static review local_stack/inventory, tests | ID06 | RUN H6 | P2 |
| #153 Signal matrix | PR #154 merged; A5-A9, B1-B4, N1 open; N3 = F1 | ID04/07 review | park after D1 | P2 |
| #158 Site->HTML | PR #159 merged; ID06 ACK + browser E2E open | ID06 | small run or close as partial | P3 |
| #141 Sync Inspector | PRs merged; browser E2E open | ID03 | merge into #151, close | P3 close |
| #148/#149 Norm ontology EC0/HBV | golden dataset merged; ID02 blind run + ID01 implementation release | ID02, ID01 | after P205 | P2 |
| #182 ID04 review CML | external runtime | ID04 via ID03 | park | P3 |
| #124 Roles v1.2 | Manifest §4 done; `_AGBS` §9 -> v007.3 draft | ID01 | close after D4 | P2 close |
| #102 DeepSeek harness | Windows live NOT_RUN | ID01/ID07 | park | P3 |
| #122 capability audit | superseded by #145, OAuth solved | — | close | close |
| #38, #50, #51, #53, #54, #55, #58 | superseded (#145) / stale (#58 Nov 2) | — | close with link | close |

## 3 ID01 decisions (block everything else)
- **D1** Repository visibility: keep public (then move WORK/P205/governance out) or make private.
- **D2** #191 B2: working baseline (e.g. S1 after full recalc, #187) + acceptance criteria + deadline.
- **D3** Close list: #38 #50 #51 #52 #53 #54 #55 #58 #73 #122 #141 (with summary comments).
- **D4** Release `_AGBS_v007.3` (Claude = ID06), then apply with `id06_a_agbs_replace.py`.

## 4 Work plan (one goal per run, token-sized)
| Run | Goal | Done = | Budget | Needs |
|---|---|---|---|---|
| H1 | Issue hygiene: close D3 list with summary comment, labels P0-P3, owner line per open issue | 11 closed, 12 labelled, report | ~25k | D3 |
| H2 | ID06 START_ACK + SELF_EVAL in #145, ACK #52 | comment with evidence links 0272-0277 | ~15k | — |
| H3 | #191 B1: source revision/hash, YAML repair, inputs list | B1 checked with hashes, report | ~80k | D2, WORK access |
| H4 | #86 registry CAS append (single writer ID06) incl. REGISTRATION_PENDING 0272-0278 | dry-run plan + independent review, then apply + readback | 2 x ~60k | ID01 go |
| H5 | #151 T13 loadData fix + regression test | test red->green, PR | ~40k | — |
| H6 | #183 review local_stack/inventory | findings + tests, PR | ~60k | — |
| H7 | RUN-3 `done:` field + lint (concept 0272) | lint green, CI report-only | ~40k | — |
| H8 | 6 known failures on ID01 PC as WOs (RFEM SDK, encoding, sqlite, hash, acb) | 1 WO each with `done:` | ~20k | H7 |

Order: D1-D4 -> H2 -> H1 -> H3 -> H4 -> H5 -> H7 -> H8 -> H6. External reviews (#148, #153, #182) dispatched by ID03 in parallel.

LOG: 2026-12-06 14:38 ID06 analysis v1.0. No GitHub change made.
