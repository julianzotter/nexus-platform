---
tasks: "DONE RUN-2 install + hook test on ID01 PC | OPEN merge PR #210 + re-checkout 27 gallery files on Windows; move _ALT/test_tmp_gate.py stays as evidence"
problems: "Stuck point SP1: test_design_gallery fails on Windows (CRLF changes SHA-256 of 26 HTML/JS + catalog.json) -> hook blocks every stop; fix PR #210"
open_questions: "none for RUN-2; next RUN-3 (done: field) after ID01 go"
result: "RUN-2 PASS (3/3 criteria); 1 stuck point found, fix in PR #210 (CI pending at report time)"
name: RUN2-RECEIPT_CLAUDE-CODE-KIT
version: v1.0
timestamp: 2026-12-06T13:13+01:00
author: ID06 (Claude, Opus 5.5, claude.ai cloud session); executor on PC: ID01 + Claude Code v2.1.337 (Sonnet 5.5)
ledger_nr: "0276"
---
# RUN-2 receipt: Claude Code kit on ID01 Windows PC

Source: console output pasted by ID01 in chat, 2026-12-06 13:10-13:13. Repo `C:\Users\julia\nexus-platform`, main 8e1ab8a, Windows PowerShell 5.1, Python 3.12.10.

## Criteria (concept 0272 §5)
| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | `-Apply` prints 3 SHA-256 + APPLIED | PASS | `NEXUS-CLAUDE-KIT APPLIED 26_12_06_131003`; CLAUDE.md 265786ab…, settings.json 571fd6d0…, hook 698788e6… = main 8e1ab8a content with CRLF line endings (computed by ID06). User settings 4 -> 22 deny rules, backup `C:\Users\julia\.claude\_ALT\settings.json.26_12_06_131003` |
| 2 | Hook blocks once ("not done yet") | PASS | `Ran 1 stop hook ... NEXUS done-gate: not done yet. pytest failed` (exit 2); Claude acted on it |
| 3 | Clean stop afterwards | PASS | Claude moved `tests/test_tmp_gate.py` -> `_ALT/` (R1, no delete), stopped at 13:13 via `stop_hook_active` guard, asked ID01 before rewriting a committed file |

## Stuck point SP1 (talk: "fix every point where it gets stuck")
- First failure was `tests/test_design_gallery.py::test_committed_manifest_matches_build` (121 passed, 1 failed in 15.6 s), not the smoke test.
- Cause: `designs.manifest.js` stores SHA-256 of 26 HTML/JS files + `catalog.json`; Windows `core.autocrlf` checks them out with CRLF.
- Wrong fix avoided: running `build_manifest.py` on Windows would commit CRLF hashes. Claude did not run it; ID01 told to decline.
- Fix: PR #210, `.gitattributes` `-text` for the 27 paths + `tests/test_gallery_eol.py` (fails without, passes with).
- After merge on PC: `git pull`, `git checkout HEAD -- <27 paths>`, then `pytest tests/test_design_gallery.py tests/test_gallery_eol.py` -> expected 8 passed.

## Lessons
- Hook with `-x` reports only the first failure; acceptable (blocks until suite green).
- Hook run time on PC ~16 s (full suite), well below 180 s timeout.
- Untracked kit files correctly ignored (PR #209).

LOG: 2026-12-06 13:13 ID06 RUN-2 closed PASS with SP1.
