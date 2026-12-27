---
tasks: "DONE H2 SELF_EVAL ID06 (TOC 1-8) | DONE bootstrap _AGBS v007.3 live check | FOUND Google OAuth invalid_grant since 2026-12-07 07:50Z | OPEN ID01 re-consent, H1 labels, H3-H8"
problems: "Drive<->GitHub sync BLOCKED: OAUTH_HTTP_400_INVALID_GRANT (runs 47775170105, 47778157880); watcher delivery receipt not observable from cloud session"
open_questions: "Is the Google OAuth consent screen in publishing status 'Testing' (7-day refresh-token lifetime)?"
result: "ID06 SELF_EVAL submitted: TEILINTEGRIERT; new P0 blocker for WORK delivery"
name: SELF-EVAL_ID06_H2_OAUTH-INVALID-GRANT
version: v1.2
timestamp: 2026-12-07T19:50+01:00
author: ID06 (Claude, claude.ai cloud session, Claude Code)
ledger_nr: "0305"
renumbered_from: "0283 (0283 taken on main by OIB-PARSER report); before that 0282 (collision with parallel ID06 session, PR #223 allocated 0282 at 18:51:55Z; this report renumbered, content unchanged otherwise)"
in_reply_to: "WO-20261126-ID03-LLM-SELF-EVAL/ID06; START_ACK ID06-20261206-CC-KIT (#145, 2026-12-06T13:46Z)"
run_id: ID06-20261207-H2-SELFEVAL
registration_status: REGISTRATION_PENDING
---
# ID06 SELF_EVAL (run H2 of plan 0278) and new delivery blocker

## 0 Result first
- **Self-judgement:** TEILINTEGRIERT. WORK read/create/readback, GitHub read/comment, repo commit/push: PASS. Local watcher receipt, panel, private feed: not observable from this runtime.
- **New P0 blocker:** Google OAuth refresh token rejected since **2026-12-07 07:50Z** (`OAUTH_HTTP_400_INVALID_GRANT`, `recovery_action: REAUTHORIZE_GOOGLE_CONSENT`). "NEXUS Drive to GitHub" and "NEXUS GitHub to WORK" fail closed. F2 in report 0278 ("delivery green") no longer holds.
- **Owner:** ID01 (Google consent). ID06 cannot repair it: secrets are not readable from this session (proxy 403 on `actions/secrets`).

## 1 SELF-EVAL-TOC
| # | Item | Answer | Status |
|---|---|---|---|
| 1 | Role, provider, runtime, model | ID06 · Anthropic · Claude Code in claude.ai cloud session (session ID redacted, public repo) · `session_context.model` = `last_served_model` = claude-opus-5-5 (from get_session, 2026-12-07 ~18:49Z) | PASS (self-reported by platform API, no independent attestation) |
| 2 | Control sources read | WORK `_AGBS.md` gdrive:10TzHQ… downloaded 2026-12-07 ~18:45Z, **v007.3, sha256 4476b6fb396ae5d3136893bf26cfc6e39b37a7838dafb0b545da3997b96f6b50**, byte-identical to `governance/current/_AGBS.md` → ID01 activation (0279 PENDING item) confirmed. `AGENTS.md` (roles v1.2), reports 0278/0279. WORK `Folder.md` 1nDjF78… metadata read (modified 2026-11-16), content not re-read in this run. Responsibility: single writer report ledger (`_AGBS` §6.6), no engineering approval | PASS / Folder.md content NOT_TESTED |
| 3 | Inbound, start, reply channel, last ACK | Start by ID01 chat ("weiter next runs", "ja"); reply via this report (WORK + repo mirror) and comment in #145; last own ACK = START_ACK 2026-12-06T13:46Z | PASS |
| 4a | WORK read | `_AGBS.md` bytes downloaded, hash compared | PASS |
| 4b | WORK create + readback | this report uploaded as text/markdown, re-downloaded, sha256 compared (result in #145 comment) | PASS (see #145 comment) |
| 4c | GitHub read | issues, PRs, Actions runs and job logs via REST | PASS |
| 4d | GitHub reply | SELF_EVAL comment in #145 with readback | PASS (comment read back) |
| 4e | Panel / private feed | not opened in this run | NOT_TESTED |
| 4f | Local workorder watcher receipt | the watcher runs on the ID01 PC; this cloud runtime has no attached machine, so it cannot observe a delivery receipt. Last evidence: report 0281 (PR #221, wake watcher v0.2.0) | BLOCKED (no machine access) |
| 4g | Other tools | Google Drive connector (read, create; no edit of files it did not create), claude.ai artifacts (Material Transformer page published 2026-12-07 18:47Z), Actions logs read; Actions secrets: proxy 403 | as stated |
| 5 | Small closed workflow | Input: WORK `_AGBS.md` + repo mirror. Result: identical sha256 4476b6fb… (2026-12-07 ~18:46Z). Second: test run on revision 048b036 (`pytest -q tests`): 577 passed, 2 skipped, 3 failed: 2 × `test_data_dashboard` need commit 31718198 absent from this **shallow clone** (environment, not code); 1 × ledger path missing for 0282 until this file exists (expected, resolved by this commit). `naming_gate`: 0 violations | PASS with stated limits |
| 6 | Location, revision, hash, independent review | report path in front matter, sha256 in #145 comment; independent review by ID02/ID03 | review PENDING |
| 7 | Limits, failure, fallback | no local machine; no Actions secrets; Drive connector cannot overwrite files it did not create (T01 scripts on ID01 PC are the fallback); session context finite; shallow clone | as stated |
| 8 | Self-judgement, blocker, owner, next acceptance test | TEILINTEGRIERT. Largest blocker: OAuth invalid_grant (owner ID01). Next acceptance test: after re-consent, re-run failed `nexus-delivery` run 47778157880 → step "Check Drive credentials" green + raw-byte readback receipt | — |

## 2 OAuth blocker analysis
| Evidence | Value |
|---|---|
| Failed runs | Drive to GitHub `47775170105` (2026-12-07 07:50Z, step "Poll Drive changes"); GitHub to WORK `47778157880` (08:11Z, step "Check Drive credentials") |
| Log receipt | `"operation": "oauth.token_refresh", "status": "BLOCKED", "reason": "OAUTH_HTTP_400_INVALID_GRANT", "recovery_action": "REAUTHORIZE_GOOGLE_CONSENT"`, `values_printed: false` |
| Last success | Drive to GitHub 2026-12-07 00:04Z; GitHub to WORK 2026-12-06 23:23Z |
| Green period | from 2026-11-30 ~08:51Z (after re-authorisation) to 2026-12-07 00:04Z |

**Hypothesis (PLAUSIBLE, not verified):** the OAuth client's consent screen is in publishing status *Testing*; Google then issues refresh tokens that expire after 7 days. Token granted ~2026-11-30 morning → expiry ~2026-12-07 morning matches the first failure. Source: Google Identity, "Using OAuth 2.0 to Access Google APIs", section *Refresh token expiration* (developers.google.com/identity/protocols/oauth2#expiration). Other `invalid_grant` causes (revoked access, password change, 100-token limit per client) are not excluded.

**Action for ID01 (no secret values in chat or repo, D1):**
1. Google Cloud Console → OAuth consent screen: check publishing status. If *Testing*, set to *In production* (otherwise this repeats every 7 days).
2. Re-run the consent flow, store the new refresh token in the repository secret (as on 2026-11-30).
3. Re-run failed jobs of 47778157880; acceptance = step "Check Drive credentials" PASS and delivery raw-byte readback PASS.

## 3 Publication and readback
WORK copy and repo mirror carry the same bytes. A file cannot contain its own hash: the sha256 of these bytes, the Drive file ID and the readback result are recorded in the ID06 SELF_EVAL comment in #145 and in the commit message.

## 4 Context
- Branch `claude/gifted-planck-467wpm` is stacked on open PR #221 (ledger 0280/0281) to keep ledger numbers unique.
- Open PRs seen: #219 #220 #221 #222 (not reviewed in this run).
- Plan 0278 status: D1-D4 done (0279), activation of v007.3 confirmed here, H2 done with this report. Next: H1 labels/owner lines, H3 (#191 B1, needs WORK access → blocked by OAuth only for Actions, not for connector reads), H5.

LOG: 2026-12-07 19:50 ID06 v1.0.
LOG: 2026-12-07 20:05 ID06 v1.1 ledger number 0282 → 0283 (duplicate allocation by two parallel ID06 sessions; PR #223 keeps 0282). Bytes of v1.0: sha256 e12dc132…2f3db (WORK readback was identical).
LOG: 2026-12-27 ID06 v1.2 ledger number 0283 → 0305 (0283 taken on main), session ID redacted (AGENTS.md). Findings unchanged and dated 2026-12-07; the WORK copy of v1.1 still carries 0283.
