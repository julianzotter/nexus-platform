---
tasks: "DONE P1 installer tested, P2 hook tested on Windows CI, P3 Folder.md+Manifest read, P4 AGBS v007.3 draft | OPEN merge PR #207 (ID01), RUN-2 on PC, AGBS v007.3 release+apply"
problems: "Merge of #207 by ID06 denied by session permission policy (not in ID01 approval) -> ID01 merges"
open_questions: "ID01: release _AGBS_v007.3.md text? Folder.md is stale (2026-11-16) - refresh?"
result: "P1 PASS, P2 PASS (CI windows-latest), P3 PARTIAL, P4 DRAFT; REVIEW_PENDING"
name: STATUSREPORT_P1-P4_KIT-TESTS_AGBS-v007.3
version: v1.0
timestamp: 2026-12-06T13:06+01:00
author: ID06 (Claude, Opus 5.5, claude.ai cloud session)
ledger_nr: "0275"
---
# Status P1-P4 (from report 0273)

| # | Item | Result | Evidence |
|---|---|---|---|
| P1 | Installer untested | PASS | `tests/windows/test_install_claude_kit.ps1` (dry run writes nothing, apply copies bytes 1:1, `_ALT` backups, union of deny rules, idempotent, no BOM). Linux pwsh 7.4.6 OK; CI windows-latest: Windows PowerShell 5.1 success, PowerShell 7 success (job 146074988642, head 0f6e58c). Fix: settings written UTF-8 without BOM. PR #207 open. |
| P2 | Hook untested on Windows | PASS | CI step "Claude Code kit Stop hook on Windows Python" success (same job). Real Claude Code session on ID01 PC = RUN-2. |
| P3 | Bootstrap reads missing | PARTIAL | Read 13:04: `Folder.md` 1nDjF78… (status as of 2026-11-16, stale), Manifest 1POfiQ… (§4: ID06 = Claude). NOT read: Baseline, panel receipt. LLM-HISTORY-LOG line + file-registry entries still REGISTRATION_PENDING. |
| P4 | Role ID | DRAFT | Manifest §4 already says ID06 = Claude. `_AGBS_v007.3.md` (Drive 1-atWvooquT4UJ-2j1V38InO0a2JhcJfP, sha256 448a016b…, 14374 B): §9, §6.6, frontmatter changed only. Simulated apply with `id06_a_agbs_replace.py --src _AGBS_v007.3.md`: OK, backup created, hash match (2 cosmetic warnings: expected size/version are v007.1 constants). |

## RUN-2 helper
`Start-NexusRun2.ps1` (Drive 1sOoQpUy42jKaSWZqQhXtts5OJFY5SNnq, sha256 13971473…): finds or clones the repo, `git pull --ff-only`, refuses the old installer, dry run by default, `-Apply` to write. Parse check OK (pwsh). Real run NOT_RUN (ID01 PC).

## ID01 manual steps
1. Merge PR #207.
2. `powershell -ExecutionPolicy Bypass -File .\Start-NexusRun2.ps1` then `... -Apply`; paste output.
3. Release `_AGBS_v007.3.md`; then on G: `python id06_a_agbs_replace.py "G:\Meine Ablage\_developement\LLM-LOCAL-SSOT\WORK" --src _AGBS_v007.3.md --apply`.

LOG: 2026-12-06 13:06 ID06.
