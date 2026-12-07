---
name: 26_12_07_1405_ID06_STATUSREPORT_NAKOS-PHASE2_0284
description: "ID06 Status NAKOS Control Tower Phase 2: Präzisions-Fixes 1–8, SSOT-Explorer (B1), Frontmatter-Validator + Export-Hub (B2), GitHub Live-Sync (B3) auf main von julianzotter/nexus-aistudio-control-tower"
version: 1.0.0
status: ENTWURF
timestamp: "2026-12-07T14:05+01:00"
tasks_done: [Teil A Fix 1-8 (2f16eaa), B1 SSOT/Registry/Troubleshooting (b284773), B2 Validator/Auto-Repair/Archive-Staging/Export-Hub (d2045a5), B3 GitHub-Sync/Task-to-PR/Local-Audit (ddfd523)]
tasks_open: [Unabhaengiges Review Phase 2 (nicht ID06), NEXUS_ID01_GATE_TOKEN + GITHUB_TOKEN serverseitig setzen, 4 Repos live pruefen, Publish-Entscheid ID01 (Share vs. Cloud Run), Phase-3-Freigabe]
problems: ["4 von 5 Repos aus dieser Session nicht erreichbar (403 Session-Netzwerkscope)", "AI-Studio-Nachricht meldet Phase 2 fertig, GitHub main enthielt bis b284773 nur B1", "_FRONTMATTER_v006 ohne Feldschema"]
open_questions: ["E1 Publish: Cloud Run oder nur Share?", "E2 Wer reviewt Phase 2?", "E3 Phase 3 starten?"]
result_check: "vitest 60/60; tsc 0; eslint 0; next build OK; layout-check (Playwright 1280/1366/1440) 76 PASS / 0 FAIL; Live-Probe /api/github/sync: nexus-platform LIVE, 4 Repos HTTP 403 (NOT_TESTED)"
ts_utc: "2026-12-07T13:05Z"
agent_id: ID06
executor: "Claude (claude.ai Cloud-Session, Linux-Sandbox), gh/git, Google-Drive-Connector"
wo_id: "Chat-Auftrag ID01 2026-12-07 Phase 2 (TEIL A 1-5, TEIL B 1-3), Plan freigegeben inkl. Fix 6-8"
agbs_gelesen: "v007.3 governance/current/_AGBS.md; Baseline 2026-11-27 r3"
ledger_nr: "0284"
persistence: WRITTEN_UNVERIFIED
---
# ID06 · Statusreport NAKOS Control Tower · Phase 2

## TL;DR
- Phase 2 ist auf `main` von `julianzotter/nexus-aistudio-control-tower` umgesetzt: 4 Commits, 60 Unit-Tests und 76 Browser-Checks grün.
- **Nicht abgenommen.** Offen sind ein unabhängiges Review (_AGBS §10), zwei Server-Variablen (`NEXUS_ID01_GATE_TOKEN`, `GITHUB_TOKEN`) und der Live-Test von 4 der 5 Repos.
- Die App schreibt nirgends kanonisch. Jede Schreibaktion erzeugt nur einen Download, einen Audit-Eintrag und den Status `STAGED_LOCAL_DOWNLOAD` bzw. `REGISTRATION_PENDING`.

## 1 Commits (main, Fast-Forward, kein Force-Push)
| Commit | Inhalt |
|---|---|
| `2f16eaa` | Teil A Fix 1–8: ADOPTED-Sperre, Vergabe-Button, Solver-Matrix, Rail 288 px, echte Hashes, Notify-Gate, kein `RELAY_ACCEPTED`, Bridge 8770 |
| `b284773` | B1: SSOT-Explorer, Dual-CSV/Registry-Inspektor (Reconcile nur ID06/ID01), `_TROUBLESHOOTING.md`-Hub (append-only) |
| `d2045a5` | B2: Frontmatter-Validator, Auto-Repair, Archive-Staging, Export-Hub, Bridge-Stubs 501 |
| `ddfd523` | B3: `/api/github/sync`, Task-to-PR-Matrix, Local-Sync-Audit, Rail-Zähler |

## 2 Umsetzung je Auftrag
| Punkt | Umsetzung | Beleg |
|---|---|---|
| A1 MUST-06/130 | `canChangeLifecycle`: Herab- und Hochstufung ADOPTED nur mit `canPromoteAdopted` (ID01); Select ist `disabled` | `tests/rbac.test.ts`; layout-check `lifecycle-lock-*` |
| A2 Vergabe-ID | `canAllocateLedger` = `canReconcileRegistry` oder (Watch-Report und `canAllocateWatchLedger`); Button `disabled` mit `aria-disabled` und `title` | `vergabe-*` |
| A3 Solver-Matrix | `table-fixed`, 4 Spalten, `break-all`; kein H-Scroll bei 1280/1366/1440 | `solver-no-hscroll-*` |
| A4 Rail/Top-Bar | 288 px, Badges `P2`/`P3`, keine Kürzung; Unterstrich für Phase 2/3 synchron | `rail-*`, `topnav-*` |
| A5 Hashes/Typen | 6 Seed-Hashes aus Asset-Bytes (4 waren falsch); `NormativeCitation`, `AecExportFormat` (15) | `tests/seed-hashes.test.ts`, `manifest.test.ts` |
| Fix 6–8 | `/api/notify` nur mit Header-Token (`timingSafeEqual`), ohne Env 403; Status `STAGED_NO_RELAY_IMPLEMENTED`; Bridge `127.0.0.1:8770/healthz` | `tests/notify-route.test.ts` |
| B1 | Baum mit Filter, Auto-Refresh, Browser-Readback (SHA-256 MATCH); CSV-Overflow-Warnung (Ledger-Zeile 0011); Reconcile als JSONL-Download | `ssot-*`, `reconcile-button-*`, `troubleshooting-mirror` |
| B2 | `<input type=file>` und Drag & Drop, 2 MB; Regeln aus _AGBS §4/§7, MUST-26 (Secret-Scan, Wert nie angezeigt), MUST-65; Auto-Repair deterministisch und idempotent, erfindet keine Ledger-Nr./HHMM/Version (leer = WARN); Export md/csv/json/jsonl/html/tex/txt, 10 Phase-3-Formate deaktiviert | `tests/frontmatter.test.ts`, `export-formats.test.ts`; `validator-*` |
| B3 | Allowlist mit 5 Repos (keine Parameter, kein SSRF); Status `LIVE_GITHUB_API`, `NOT_FOUND_OR_PRIVATE`, `RATE_LIMITED`, `ERROR`; Cache 120 s; Token nie in JSON; DEMO_SEED ohne erfundene SHAs; Task↔PR-Verknüpfung nur über expliziten Rückverweis (_AGBS §9a); PowerShell-Audit nur lesend | `tests/github-sync.test.ts`; `github-*` |

## 3 Tests (Revision `ddfd523`)
- `npx vitest run`: **60 passed** (11 Dateien).
- `npx tsc --noEmit`: 0 Fehler. `npx eslint .`: 0 Befunde. `npm run build`: OK (inkl. `prebuild`-Manifest).
- `scripts/layout-check.mjs` (Chromium, 1280/1366/1440 px): **76 PASS / 0 FAIL**.
- Live-Probe `/api/github/sync` (Sandbox, 13:04Z):

| Repo | Ergebnis |
|---|---|
| `nexus-platform` | `LIVE_GITHUB_API` (main, HEAD `d2544123da413d9676df77bf7c72f2ac3457eb49`, 30 Branches, 4 offene PRs) |
| `nexus-light`, `NEXUS-AI-AEC-ENGINEERIN-KNOWLEDGE-GRAPH`, `IDS`, `RFEM_Python_Client` | HTTP 403. Ursache ist der Repository-Scope dieser Session, kein GitHub-Befund. **NOT_TESTED** |

## 4 Abweichungen und Hinweise
1. **Reconcile-Schema:** `nexus-platform/registry/file-registry.jsonl` ist ein Dateiscan-Schema. Die Reconcile- und Archive-Zeilen folgen daher den _AGBS-§6.2-Feldern; unbekannte Felder sind `null`.
2. **`_FRONTMATTER_v006-PROPOSAL`** (REVIEW_REQUIRED_NOT_CURRENT) enthält kein Feldschema. Das Validator-Profil ist aus _AGBS §4/§7 und den Reports 0281/0283 abgeleitet; jede Regel trägt einen Quellen-Locator.
3. **Repo-Name** `NEXUS-AI-AEC-ENGINEERIN-KNOWLEDGE-GRAPH` ist übernommen wie von ID01 genannt. Vermutlich ist es ein Tippfehler für „ENGINEERING“; bitte prüfen.
4. **AI-Studio-Meldung „Phase 2 vollständig implementiert“:** Zum Zeitpunkt der Meldung stand GitHub `main` auf `b284773` (nur B1). B2 und B3 kamen erst mit `d2045a5`/`ddfd523`. Ungesyncte Änderungen in AI Studio können mit `main` kollidieren. Ebenfalls unbelegt sind die Anzeige „Modell: Gemini 4 Carbon“ im START_ACK (Phase-1-Bestand) und „ID03 darf Ledger-IDs vergeben“ (nur Watch-Ledger, Baseline §7).
5. **Veröffentlichung:** „Share“ macht den Code sichtbar. „Publish“ (Cloud Run) macht App und Seeds öffentlich, darunter Auszüge aus _AGBS, Baseline und Ledger. Das entspricht dem ID01-Entscheid `dev_open`, ist aber eine eigene Freigabe. Ohne die beiden Tokens laufen Notify (403) und GitHub (60 Anfragen/h) eingeschränkt, aber sicher.

## 5 Offene Entscheide ID01
- E1 Publish: `CloudRun` | `Share` | `Warten`
- E2 Review Phase 2: `ID02` | `ID03` | `ID07`
- E3 Phase 3: `Start` | `NachReview`
