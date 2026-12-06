---
tasks: "DONE RUN-2 incl. stuck points SP1-SP5 | OPEN RUN-3 (done: field), 6 known failures as separate WOs, close #52/#145 with ACK"
problems: "6 known failures on ID01 PC (RFEM SDK 2.12.8, encoding, sqlite lock, registry hash, acb tamper); ID06 error: Stop-Process advice ended 2 long-running python processes (05.12 10:59)"
open_questions: "ID01: which services were the 2 stopped processes (restart?); Python 3.12.4+ ACL cause not proven (icacls not run)"
result: "RUN-2 PASS final: new failure -> exit 2, known failures + passing change -> exit 0 (PC, 14:36)"
name: RUN2-NACHTRAG_SP1-SP5_ABSCHLUSS
version: v1.0
timestamp: 2026-12-06T14:36+01:00
author: ID06 (Claude, Opus 5.5, claude.ai cloud session); executor on PC: ID01
ledger_nr: "0277"
supplements: "26_12_06_1313_ID06_RUN2-RECEIPT_CLAUDE-CODE-KIT_0276.md"
---
# RUN-2 addendum: stuck points SP1-SP5 and final gate check

Source: console output pasted by ID01, 13:14-14:36. PC repo main 6fbeefb, hook sha256 9d6bf764… (= main with CRLF, computed by ID06).

## Final gate check (14:36)
| Step | Expected | Result |
|---|---|---|
| New failing test `test_tmp_gate5.py` | exit 2, only this failure | PASS: `1 failed, 551 passed, 1 skipped, 6 deselected` in 83 s, exit=2 |
| Same test passing | exit 0 | PASS: exit=0 |
| Test file | moved, not deleted | PASS: `_ALT\test_tmp_gate5.py` |

## Stuck points
| SP | Symptom on PC | Cause | Fix | PR |
|---|---|---|---|---|
| SP1 | `test_design_gallery` fails | `core.autocrlf` changes SHA-256 of 26 HTML/JS + catalog.json | `.gitattributes -text` + `test_gallery_eol.py`; PC: files moved to `_ALT\crlf_*`, re-checkout -> 8 passed | #210 |
| SP2 | 6 tests fail only on PC | environment (RFEM SDK, encoding, sqlite, registry hash, acb) | `--record-baseline` -> `.claude/nexus_known_failures.txt` (6); hook deselects | #212 |
| SP3 | baseline run silent for minutes, interrupted twice | output captured | live output, ERROR also recorded | #213 |
| SP4 | 72x WinError 5 on `pytest-of-julia` | shared pytest temp locked | own `--basetemp` | #213 |
| SP5 | WinError 5 on own temp folder, also on new subfolder | likely: basetemp created with mode 0o700 (Python 3.12.4+ ACL) refuses children later; not proven | flat folder per run `%TEMP%\nexus-done-gate-<pid>-<epoch>` | #214, #215 |

Independent check: Claude Code (Sonnet 5.5, ID01 PC) confirmed on a clean worktree of main e9a69cd that the 6 failures pre-exist and the gallery test passes.

## Deviations / own errors
- ID06 advised `Stop-Process` for python started before 13:20; this also ended 2 processes from 05.12 10:59 (probably NEXUS services). Restart status UNKNOWN.
- Claude Code (local) regenerated `designs.manifest.js` on ID01 "yes"; restored via `git checkout HEAD --`, nothing committed.
- Temp folders `%TEMP%\nexus-done-gate*` accumulate (no deletion, R1).

## Known failures -> separate work orders (not part of RUN-2)
`test_geometry_engine` x2 (RFEM SDK 2.12.8 vs 2.16.6), `test_panel_uicommand` (Windows encoding), `test_nexus_dsh_preflight` (sqlite WinError 32), `test_knowledge_health` (registry hash), `test_nexus_acb` (tamper test).

LOG: 2026-12-06 14:36 ID06 RUN-2 closed PASS.
