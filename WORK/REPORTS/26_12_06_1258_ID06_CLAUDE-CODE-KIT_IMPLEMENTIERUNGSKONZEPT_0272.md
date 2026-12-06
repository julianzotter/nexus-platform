---
name: CLAUDE-CODE-KIT_IMPLEMENTIERUNGSKONZEPT
description: Implementation concept for Lydia Hallie's six-step Claude Code setup in NEXUS, kit contents, automation analysis of steps 1-4, TRUE-RUN roadmap
version: v1.0
status: REVIEW_PENDING
timestamp: 2026-12-06T12:58+01:00
author: ID06 (Claude, Opus 5.5, claude.ai cloud session + Drive connector + GitHub)
ledger_nr: "0272"
registration_status: REGISTRATION_PENDING
source_talk: "Rethinking Claude Code Best Practices, Lydia Hallie (Anthropic), AI Engineer, Nov 2026, https://www.youtube.com/watch?v=vlfCjWuv4es"
---
# Claude Code kit for NEXUS: implementation concept v1.0

## 1 Goal
Get NEXUS agents out of the loop safely: rules that cannot be undone are enforced by the harness (deny rules, hooks), everything else is left to the model. Talk test: write a hard rule only for what you can't take back.

## 2 Mapping talk -> NEXUS
| # | Talk step | NEXUS today | Kit / action |
|---|---|---|---|
| 01 | Trim CLAUDE.md | Long preferences, `_AGBS.md` v007.2 (~14 kB), duplicate memory files | `CLAUDE.md` 9 lines; audit script (RUN-4) |
| 02 | Define done | Binary release rule in prose | `done:` field in WO template + lint (RUN-3) |
| 03 | Hooks enforce it | Rules in prose only | `nexus_done_gate.py` Stop hook, exit 2 |
| 04 | Separate reviewer | `orchestrator-reviewer-split`, AGENTS.md §8 | Reviewer = fresh session, never the author |
| 05 | One coordinator | `agent-team-orchestrator`, ID03 chief orchestrator | One coordinator session per WO, one session per task |
| 06 | Hands-off | Scheduled tasks, watcher scripts | Auto mode + deny rules (R1) + cloud session for big jobs |

## 3 Kit contents (`integrations/claude-code-kit/`, inactive until installed)
| File | Purpose | Test status |
|---|---|---|
| `CLAUDE.md` | Only what code can't tell: SSOT, ledger, R1, done definition, shallow-clone note; imports `@AGENTS.md` | n/a |
| `.claude/settings.json` | 22 deny rules (R1: rm/delete, force push, mail send, Drive/SharePoint/Dropbox/Notion delete) + Stop hook | VERIFIED (unit test) |
| `.claude/hooks/nexus_done_gate.py` | Stop hook: pytest if `.py` changed, ledger check if reports changed; exit 2 sends output back; `stop_hook_active` guard against loops | VERIFIED Linux (4 tests); Windows NOT_TESTED |
| `Install-NexusClaudeKit.ps1` | Dry run default; `-Apply` copies kit into repo, merges deny rules into `~/.claude/settings.json`, backup to `_ALT`, prints SHA-256 | NOT_TESTED (no pwsh in cloud sandbox) |
| `tests/test_claude_code_kit.py` | Exit codes 0/2, loop guard, settings shape | 5 passed |

Kit stays inactive in `integrations/` on purpose: a root `.claude/settings.json` changes every agent session in the repo. Activation = RUN-2, ID01 decision.

## 4 Automation analysis (local Windows: PowerShell + Python)
| Step | Automatable? | Method | Manual remainder |
|---|---|---|---|
| #1 Trim preferences/AGBs | PARTIAL | `prefs_audit.py`: duplicates (difflib ratio >0.8), ALL-CAPS shouting, code-derivable lines, length budget -> JSON proposal. Inventory of local Claude Code memory dirs `~/.claude/projects/*/memory/*.md` (24 memory dirs, 11 with MEMORY.md; `user-profile-julian-zotter.md` and `project-drive-ablage-rules.md` exist twice). Reuse `honor_memories_to_nexus_work-v3.py` for export. | claude.ai preferences/memory are server-side: no local write API -> ID01 applies. `_AGBS.md` change needs ID01 release + ID06 G: script (T01). |
| #2 `done:` field | FULL | Template update + `tools/wo_done_lint.py` (every new WO in `work-orders/`, WORK has frontmatter `done:` with >=1 measurable check + command); CI step report-only (AGBS §7: validators report, don't block) | Writing good criteria per WO |
| #3 Deny rules + Stop hook | FULL (built) | `Install-NexusClaudeKit.ps1 -Apply`; later chain existing `SCRIPTS/NEXUS_FAST_GATE.ps1` into the hook (reuse; content not yet read) | ID01 go for activation; Windows check that `python` resolves in hook shell |
| #4 Pilot THON-RFEM | PARTIAL | Hook appends each exit-2 event to `runs/stuck-log.jsonl`; `stuck_report.py` aggregates stuck points per WO | Pilot itself needs RFEM 5 COM on Windows PC + engineering judgement; fixes per stuck point |

## 5 Roadmap: TRUE-RUNs (one run = one context window, one goal)
| Run | Goal | Done = | Budget | Owner | Runtime |
|---|---|---|---|---|---|
| RUN-1 | Kit + tests + concept + status report, archived Drive + GitHub | 5 tests green, files in WORK + branch pushed | ~80k tokens | ID06 | cloud session |
| RUN-2 | Activate kit locally | `-Apply` receipt with SHA-256; one Claude Code session where Stop hook fires (exit 2 seen once, then 0) | ~20k | ID01 + ID06 | Windows PC |
| RUN-3 | #2 `done:` template + `wo_done_lint.py` + CI report-only | lint tests green; lint output on current `work-orders/` attached | ~40k | ID06 | cloud |
| RUN-4 | #1 `prefs_audit.py` + memory-dir inventory; AGBS v007.3 trim draft (not activated) | proposal JSON + diff; ID01 decision recorded | ~60k | ID06 -> ID01 | cloud + Windows (memory dirs) |
| RUN-5 | #4 pilot THON-RFEM WO with `done:` + active kit | WO done criteria met or stuck log with <=3 fixes applied | 2-3 sessions x ~100k, coordinator splits tasks | ID06 | Windows (RFEM 5 COM) |
| RUN-6 | Independent review of kit + pilot (AGENTS.md §8) and ID01 release | review report by non-author session; ID01 decision | ~40k | reviewer != ID06 author session | any |

Order rationale: activation (RUN-2) first because RUN-3..5 need the hook to be real; #1 later because its result depends on ID01 decisions, not on code.

## 6 Risks
- Stop hook runs full pytest (~50 s) when `.py` changed; timeout 180 s. If too slow, scope to changed-module tests (RUN-2 measure).
- Deny rule syntax for PowerShell commands (`Bash(Remove-Item:*)`) only bites if Claude Code runs PowerShell via Bash tool; NOT_TESTED.
- Role ID: `_AGBS.md` §9 lists Claude role as open; repo matrix v1.2 lists ID06 = Claude. This report uses ID06.

LOG: 2026-12-06 12:58 ID06 created v1.0, ledger 0272.
