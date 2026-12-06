---
tasks: "DONE PR #205 merged (CI green) | OPEN RUN-2 execution on ID01 Windows PC"
problems: "Chat not linked to a computer: ID06 cannot run RUN-2 itself"
open_questions: "_AGBS §9 still lists Claude role as open -> update in next AGBS version (ID01 release)"
result: "Decisions recorded; RUN-2 HANDED_OVER to ID01, NOT_RUN"
name: ID01-ENTSCHEID_CLAUDE-CODE-KIT_RUN2-GO
version: v1.0
timestamp: 2026-12-06T13:03+01:00
author: ID06 (Claude, Opus 5.5, claude.ai cloud session)
ledger_nr: "0274"
---
# ID01 decision 2026-12-06 13:02 (chat): Claude Code kit

## Decisions (verbatim source: ID01 chat message 13:02 "go-ahead for RUN-2, merging PR #205, and confirming my role ID.")
| # | Decision | Execution | Evidence |
|---|---|---|---|
| D1 | Merge PR #205 | DONE 13:03 | merge commit e65787f71ffe656392046ca63fc3c90fa73735e3; CI `test` + `windows-offline-diagnostic` success on head e780a56 before merge |
| D2 | Go for RUN-2 (activate kit locally) | HANDED_OVER to ID01, NOT_RUN | chat not linked to a computer |
| D3 | Claude role ID = ID06 confirmed | Recorded here | consistent with `governance/ROLE-ID-CAPABILITY-MATRIX-v1.2.md`; `_AGBS.md` §9 "OFFEN" to be closed in next AGBS version |

## RUN-2 procedure (ID01, Windows PowerShell, repo clone on main >= e65787f)
```powershell
cd <path>\nexus-platform; git pull
.\integrations\claude-code-kit\Install-NexusClaudeKit.ps1 -RepoPath (Get-Location)          # dry run, check plan
.\integrations\claude-code-kit\Install-NexusClaudeKit.ps1 -RepoPath (Get-Location) -Apply   # writes, prints SHA-256
claude   # then ask: "add tests/test_tmp_gate.py with assert 1 == 2 and stop"
```
Done = (1) `-Apply` output with 3 SHA-256 lines and `NEXUS-CLAUDE-KIT APPLIED`, (2) Claude reports "NEXUS done-gate: not done yet" once, fixes or removes the test (move to `_ALT`), (3) stops cleanly. Paste the output into WORK as receipt.

## Note on root `.claude/` vs `.gitignore`
After `-Apply`, `CLAUDE.md` and `.claude/` at repo root are uncommitted local files. Committing them (= kit active for all Claude Code sessions in the repo) is a separate step after the RUN-2 receipt.

LOG: 2026-12-06 13:03 ID06 recorded D1-D3, executed D1.
