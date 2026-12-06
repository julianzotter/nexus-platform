---
tasks: "DONE kit+tests+concept 0272, Drive WORK upload, GitHub branch | OPEN RUN-2..RUN-6 (see concept §5)"
problems: "Install-NexusClaudeKit.ps1 NOT_TESTED (no pwsh in cloud); hook on Windows NOT_TESTED; 2 known shallow-clone test failures"
open_questions: "ID01: activate kit (RUN-2)? merge PR? confirm Claude role ID (_AGBS §9 open vs repo matrix ID06)"
result: "RUN-1 DONE; files FILE_VERIFIED (SHA-256 readback 3/6, byte size 6/6); REGISTRATION_PENDING; REVIEW_PENDING"
name: STATUSREPORT_CLAUDE-CODE-KIT_RUN1
version: v1.0
timestamp: 2026-12-06T13:00+01:00
author: ID06 (Claude, Opus 5.5, claude.ai cloud session; Drive connector; GitHub push)
ledger_nr: "0273"
---
# STATUSREPORT RUN-1: Claude Code kit (talk "Rethinking Claude Code Best Practices")

## START_ACK (combined, AGBS §2 / ID01 2026-11-23)
- Read: `_AGBS.md` gdrive:10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg, content v007.2, read 2026-12-06 ~12:57.
- Read: repo `AGENTS.md` @ 30ea139 (main, 2026-12-05 17:58).
- NOT read: WORK `Folder.md`, Manifest, Baseline, Control Panel receipt (token budget) -> deviation, see below.
- Runtime: claude.ai cloud session (Linux sandbox), model claude-opus-5-5. Drive read VERIFIED, Drive write VERIFIED, GitHub clone/push VERIFIED (this run).

## Done
| Item | Location | Evidence |
|---|---|---|
| Concept 0272 | Drive [17y7lfOHE551Pl-TkWKlAi6R0MOSaCkdO](https://drive.google.com/file/d/17y7lfOHE551Pl-TkWKlAi6R0MOSaCkdO/view) + repo `WORK/REPORTS/` | sha256 3611a86d… readback match |
| Kit folder | Drive [26_12_06_1258_ID06_CLAUDE-CODE-KIT](https://drive.google.com/drive/folders/1lejt4QtFwKFGBBkpInsv0HC-tCIT52J8) | 5 files |
| `CLAUDE.md` | Drive 1A75h2rRFVRjVQW1r2oga832dRnqElewF | 753 B size match |
| `settings.json` | Drive 1iO90PQ1JoGywmZoJXEO8AuumBatNZigI | sha256 e9b66713… readback match |
| `nexus_done_gate.py` | Drive 1ObJnz7ZNfQo6s9RS99ET0rJaJ7N8Pp2b | sha256 6f1d2198… readback match |
| `Install-NexusClaudeKit.ps1` | Drive 108QS6YsjDT_R3JPm90iikgGWscgpNPT4 | 2950 B size match |
| `test_claude_code_kit.py` | Drive 1sw6rarns3-8nM4BHBJj3RxgHKRNxK_N6 | 2750 B size match |
| GitHub | branch `claude/claude-code-kit-261206`, commit 8ff8ee7a3f2dcb89b11f125db212e6a2a0b69141 | pushed with this report |
| Tests | `pytest tests/test_claude_code_kit.py` | 5 passed |
| Full suite (shallow clone) | `pytest -q tests` | 570 passed, 2 failed (test_data_dashboard: needs full history; CI uses fetch-depth 0) |

## Deviations (AGBS §8 test mode, documented)
- Folder.md/Manifest/Baseline not read this run; kit is inactive, nothing in governance changed.
- No entry in `file-registry.jsonl` and LLM-HISTORY-LOG start line yet -> REGISTRATION_PENDING.
- Kit deliberately NOT installed at repo root (would change every agent session): activation = RUN-2.

## Next step
RUN-2 (ID01, Windows): `.\Install-NexusClaudeKit.ps1 -RepoPath <nexus-platform>` (dry run), then `-Apply`; open one Claude Code session, change a `.py` file with a failing test, confirm exit 2 feedback, then green stop. Post receipt (SHA-256 lines) in WORK.

LOG: 2026-12-06 13:00 ID06 RUN-1 closed.
