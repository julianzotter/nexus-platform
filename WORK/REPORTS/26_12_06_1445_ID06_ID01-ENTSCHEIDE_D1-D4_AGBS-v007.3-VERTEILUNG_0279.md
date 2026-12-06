---
tasks: "DONE D1 recorded, D3 executed (11 issues closed), D4 v007.3 released + distributed, D2 baseline/acceptance set | OPEN activate v007.3 in _AGBS.md (ID01 script on G:), ACK per ID"
problems: "Drive connector cannot replace _AGBS.md content (file not created by connector) -> T01 script on ID01 PC"
open_questions: "D2 deadline for #191 (not given); ID01 may amend D2 criteria"
result: "Decisions recorded; v007.3 FREIGEGEBEN_ID01, in WORK + archive + repo mirror; activation in _AGBS.md PENDING"
name: ID01-ENTSCHEIDE_D1-D4_AGBS-v007.3-VERTEILUNG
version: v1.0
timestamp: 2026-12-06T14:45+01:00
author: ID06 (Claude, Opus 5.5, claude.ai cloud session)
ledger_nr: "0279"
recipients: [ID01, ID02, ID03, ID04, ID05, ID06, ID07, ID08]
---
# ID01 decisions 2026-12-06 14:44 and distribution of _AGBS v007.3

Source: ID01 chat message 2026-12-06 14:44 on plan 0278.

## Decisions
| # | Decision (ID01) | Execution |
|---|---|---|
| D1 | Repository `julianzotter/nexus-platform` **stays public** | Recorded. Consequence for all IDs: no secrets, no confidential project data, no private links in the repo, issues or PRs; internal content stays in Drive WORK |
| D2 | "Set baseline and acceptance criteria" for #191 B2 | Set by ID06 on this instruction, see below; ID01 may amend |
| D3 | Close list approved | 11 issues closed with summary comment: #38 #50 #51 #52 #53 #54 #55 #58 #73 #122 #141 |
| D4 | Adjust `_AGBS` v007.3 and distribute to all IDs and relevant folders | Released and distributed, see below |

## D2: #191 working baseline and acceptance criteria (B2)
Note: ID01 gave no values; ID06 set the most plausible ones from #187 and #191. Deadline: not given, ID01 to set.

**Baseline (frozen):** stage S1 after Excel full recalculation (PR #187): `26_11_30_1335_FT_Träger_Matrix_26.02_Vers-D-S1_ID06_RECALC.xlsx`, SHA-256 `597be87459ab13a0547d9dc440f0bf3bb97c8329e0fbb481722850be3935c8e4`, ID06 code v1.1. Any change = new baseline version with new hash; no silent edits.

**Acceptance (binary, each PASS/FAIL with evidence):**
| ID | Criterion | PASS when |
|---|---|---|
| R4a | Inventory | every position in the matrix has a status; status counts reproduced twice by script with identical hash |
| R4b | Structural verification | every position has ULS/SLS checks to EN 1992-1-1 + ÖNORM B 1992-1-1 with η ≤ 1.00, or is on the exception list with reason; no tolerance replaces a normative check |
| R4c | Openings and corbels | every opening and corbel checked (EN 1992-1-1 §6.2 shear, §6.5 strut-and-tie, Annex J.3 corbels) or on the exception list |
| R4d | Quantities | quantity matrix reconciled against plan/LV per position; every Δ explained |
| R4e | Independent review | review by a runtime that is not the author, bound to the artefact SHA-256 |
| R4f | Engineering approval | explicit ID01 approval of the final revision |

**Carried over from S1 (must be resolved, not tolerated):** 26 PASS→FAIL and 12 PASS→TOLERIERT positions (#187): each fixed in a bounded correction batch (B3) or moved to the exception list with reason.

## D4: _AGBS v007.3
| Location | File | Status |
|---|---|---|
| WORK (released text) | `_AGBS_v007.3.md` gdrive:1n4bSAPYR308KvuZdF_ihmm3h1g86_I5L | FREIGEGEBEN_ID01, sha256 4476b6fb… readback match |
| WORK/_ARCHIVE_STEUERDATEIEN | `_AGBS_v007.2.md` gdrive:1ro9ZFyH1nWoDSxcehlSYbDQ3gprMN-4z | snapshot of predecessor, sha256 4e0efb66… readback match |
| WORK/_ARCHIVE_STEUERDATEIEN | `_AGBS_v007.3_ENTWURF.md` gdrive:1-atWvooquT4UJ-2j1V38InO0a2JhcJfP | draft, moved (no delete) |
| GitHub mirror | `governance/current/_AGBS.md` | v007.3, sha256 4476b6fb… |
| **`_AGBS.md` (canonical, gdrive:10TzHQ…)** | content still v007.2 | **PENDING: ID01 runs T01 script on G:** |

Change vs v007.2: §9 Claude = ID06 (Manifest §4, ID01 confirmation 06.12.), §6.6 ledger writer = ID06 (Claude), frontmatter. Nothing else.

Activation (ID01, Windows, after Drive sync of `_AGBS_v007.3.md` to G:):
```
python "G:\Meine Ablage\_developement\LLM-LOCAL-SSOT\WORK\id06_a_agbs_replace.py" "G:\Meine Ablage\_developement\LLM-LOCAL-SSOT\WORK" --src _AGBS_v007.3.md
python "G:\Meine Ablage\_developement\LLM-LOCAL-SSOT\WORK\id06_a_agbs_replace.py" "G:\Meine Ablage\_developement\LLM-LOCAL-SSOT\WORK" --src _AGBS_v007.3.md --apply
```
Expected: `"status": "OK"`, `new_sha256` = 4476b6fb396ae5d3136893bf26cfc6e39b37a7838dafb0b545da3997b96f6b50 (2 warnings about v007.1 constants are cosmetic).

## Distribution to all IDs (ACK required)
Each ID reads `_AGBS.md` after activation (or `_AGBS_v007.3.md` before) at the next start and reports in its START_ACK: role ID, runtime, `_AGBS` version v007.3, sha256 prefix 4476b6fb. Publication in WORK/GitHub is not delivery; missing ACK = not acknowledged.
| ID | Runtime | Channel | ACK |
|---|---|---|---|
| ID02 | ChatGPT Business | WORK + GitHub #145 | PENDING |
| ID03 | ChatGPT Private (Chief Orchestrator) | WORK + GitHub #145 | PENDING |
| ID04 | Gemini | WORK | PENDING |
| ID05 | Perplexity | via ID01 upload | PENDING |
| ID06 | Claude | this report | ACK (author) |
| ID07 | DeepSeek | via ID01 upload (max 15 files, AGBS §2.6) | PENDING |
| ID08 | Ollama (optional) | local | PENDING |

LOG: 2026-12-06 14:45 ID06 executed D1-D4 within its rights.
