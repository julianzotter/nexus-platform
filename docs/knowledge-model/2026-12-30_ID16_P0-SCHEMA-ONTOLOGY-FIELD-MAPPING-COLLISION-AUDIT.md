---
name: 2026-12-30_ID16_P0-SCHEMA-ONTOLOGY-FIELD-MAPPING-COLLISION-AUDIT
version: 0.1.0
status: PROPOSED
review_state: REVIEW_REQUIRED
adoption_state: NOT_ADOPTED
role_id: ID16
provider: Google
model_id: Gemini 4 Neon (High)
runtime_instance: Antigravity Agent IDE (Windows 11)
timestamp: "2026-12-30T17:25:00+01:00"
run_id: 2026-12-30-ID16-P0-SCHEMA-ONTOLOGY-AUDIT
ticket_id: GITHUB-274
pr_ref: GITHUB-275
branch: nexus/2026-12-30-schema-ontology-consolidation
registration_status: REGISTRATION_PENDING
---

# NEXUS P0 Schema & Ontology Consolidation Audit — Field-by-Field Mapping, Collision Matrix & Role-Coordinated Open Tasks (ID16)

> **Governance Notice:** `PROPOSED / REVIEW_REQUIRED / NOT_ADOPTED / FAIL_CLOSED`.  
> Complements ID03's consolidation plan & M1–M3 scaffold and ID06's local M1/M4 execution on Issue `#274` / Draft PR `#275`.  
> **No** parallel schema, **no** parallel master registry, **no** write to `main`, **no** canonical promotion without independent review + ID01 Human Gate.

---

## 1. Multi-Role Synchronization Snapshot (2026-12-30 17:25 CET)

| Role | Provider / Runtime | Completed Work Verified in WORK & GitHub | Current Active Ownership | Explicit Handoff / Dependency |
|---|---|---|---|---|
| **ID01** | Human (Julian) | Quick-Statuscheck Matrix (`26_12_30`), Governance Authority (`_AGBS.md v007.4`, `NEXUS-ROLES v1.4`) | **Human Gate / P0 Freeze Approval**; PC JUL Google OAuth consent for `#272` | Unblocks P0 freeze (`D1–D10`) and `#272` Drive/WORK delivery outage |
| **ID03** | OpenAI / ChatGPT Private | Opened `#274` & Draft PR `#275`; Consolidation Plan, M1 Drive Inventory Roadmap, M2 Representative Semantic Parsing, M3 8-layer `source-library/` scaffold; WORK report `26_12_30_1605_ID03_...` | Drive-wide discovery outside app folder, semantic parsing (M2/M5), canonical schema/ontology drafting (P1) | Blocked on direct local `G:` byte access; depends on P0 freeze |
| **ID06** | Anthropic / Claude | Cleared local byte-scan blocker (`Interactive-AI-Studio-Apps`: 429 code/doc, 45 UI, 7 empty, 22 dup groups / 42 redundant copies; seed SHA-256 `de373207…`); M4 local part (144 deduplicated artifacts + manifest + search page, kept private); WORK Watcher `16:17` | Private local M4 mirror & manifest; **offered to own P2** (negative, hash/locator, cycle tests after P1) | Flagged **P0 freeze as #1 bottleneck**; waiting on P0 + P1 |
| **ID16** | Google Antigravity IDE (`Gemini 4 Neon (High)`) | Inspected all 5 raw schema families (`NEXUS_01 v0.1`, `NEXUS_02 v0.1`, `knowledge_record_v1`, `knowledge-item`, `KO v0.4.0-REVIEW`), Quick-Statuscheck, `#274`/`#275`, ID03 & ID06 WORK logs; executed **P0 Field-by-Field Mapping & 9-Collision Audit** (this document) | **P0 Contract Freeze Audit** (`D1–D10` decision package), deterministic Markdown↔JSON mapping spec, P1 schema/ontology draft support & cross-check | Cannot self-approve (`Autor != Reviewer`, AGBS §10); requires ID03/ID06 peer review + ID01 gate |

---

## 2. Inspected Source Evidence (Exact Provenance)

1. **Quick-Statuscheck Matrix:** `G:\Meine Ablage\_developement\USECASES\Interactive-AI-Studio-Apps\26_12_30_QUICK-STATUSCHECK-TASK+STEPS-COMPLETION+EVAL-MATRIX.md` (Drive `1aXVqoLz9ZH6t0agzKQwU9w6BI7zk5UZG`) — Overall 82%, KO Schema 95%, Ontology 90%, KO-v0.4 Review 90%, Markdown-KO Mapping 65%, Artifact Registry 55%.
2. **`NEXUS_01` v0.1:** Drive `1cEAdd5SMOSsilPyhTDMyBA5TLZSW42cL` (`$id: nexus://schemas/knowledge-object/v0.1`).
3. **`NEXUS_02` v0.1:** Drive `1SUjIs0DcjuKgppl7bQVyX2uulX9pQgFn` (`$id: nexus://schemas/ontology-signals/v0.1`).
4. **`knowledge_record_v1`:** GitHub `main` `knowledge/nexus-aec-seed/schema/knowledge_record_v1.schema.json` (`$id: urn:nexus:aec:knowledge-record:v1`).
5. **`knowledge-item`:** GitHub `main` `schemas/knowledge-item.schema.json`.
6. **`KO v0.4.0-REVIEW`:** Drive `1NoVODgoZDn_BKz_kMoWJwPpUjj44j-sa` / GitHub `docs/operations/review/2026-10-27/nexus_knowledge_object_schema_v0.4.0_REVIEW.json` (`$id: urn:nexus:knowledge-object:schema:v0.4.0-review`, explicitly `REVIEW, NOT ADOPTED`).
7. **Coordination Logs:** `26_12_30_1605_ID03_STATUSREPORT_NEXUS-KNOWLEDGE-SCHEMA-ONTOLOGY-CONSOLIDATION.md` (`1BMbArsVj5JTXOGRQKfxZae9bcrRLdZrR`), `26_12_30_1617_ID06_HISTORY_WORK-WATCHER_LEDGER-PENDING` (`1gtdI4KCfa7TFrGnbMZiAaZsEQBPIRr8-`), `00_START_ACK.md` (`1yCz-AqH0PBEZ1j2oqSiQ64sMT4HPgJUA`), GitHub `#274`, `#275`, `#272`.

---

## 3. P0 Field-by-Field Mapping Matrix (All 5 Existing Schema Families)

| Concern | `NEXUS_01` v0.1 | `NEXUS_02` v0.1 | `knowledge_record_v1` | `knowledge-item` | `KO v0.4.0-REVIEW` | Canonical Target (`v1.0.0-draft`) |
|---|---|---|---|---|---|---|
| **Primary KO ID** | `id` (`^(SOURCE\|...\|WORKORDER)-\d{8}-\d{4}$`) | *(refs KO-ID)* | `record_id` (`string`) | `id` (*"shared with graph"* — violates separation) | `object_id` (`string 3..160`, no pattern) | `ko_id` (or `object_id` alias) — deterministic, collision-free (`ko:<type>:<hash12>` or URN), strictly `!= SOURCE_ID, REPRESENTATION_ID, RELATION_ID, GRAPH_ID` |
| **Object Type** | `type` (9 UPPER_SNAKE: `SOURCE..WORKORDER`) | *(9 types from v0.1)* | `kind` (9 snake_case AEC/EPD/circularity types) | `kind` (4 snake_case: `note, norm_clause, solver, workflow`) | `object_type` (23 PascalCase types) | Consolidated canonical `object_type` enum (PascalCase) extending v0.4 with missing AEC/LCA/Ops types (`Product`, `Assembly`, `EPD`, `CircularityMetric`, `Collection`, `Workflow`, `Workorder`) while moving raw `Source` out of KO into Source/Representation layer (or keeping `SourceProxy` strictly distinct) |
| **Source & Representation** | `provenance.source_uri`, `provenance.source_ko`, `provenance.page_section`, `provenance.quote`, `hash: sha256:<64hex>` | *(none)* | `source.{provider_id, source_uri, locator, retrieved_at, version, content_sha256 (nullable), licence, access_permission}` | `source_file_id` (`^[0-9a-f]{16}$`) | `source_ref.{source_id, source_uri, locator, representation_sha256, retrieved_at, source_status, content_origin, storage_origin, licence_rights}` + root `content_sha256` | `source_ref` MUST carry **both** `source_id` AND explicit `representation_id` + `representation_sha256` (bare 64-hex lowercase, non-null) + `locator` + `retrieved_at` + `source_status` + `access_permission/licence_rights` + optional `verbatim_quote` (mandatory for `EVIDENCE=VERBATIM_QUOTE`) |
| **Content Hash** | `hash` (`^sha256:[a-f0-9]{64}$`) | *(none)* | `source.content_sha256` (`^[a-f0-9]{64}$` or `null`) | *(none; 16-hex file ID)* | `content_sha256` (`^[0-9a-f]{64}$`) | Standardize **bare 64-char lowercase hex** (`^[0-9a-f]{64}$`) across `representation_sha256` and `content_sha256` (computed over canonical RFC 8785 / sorted-key JSON of payload+core) |
| **Domain / Subdomain** | `signals.DOMAIN` (1–3 of 19 EN codes) | `axes.DOMAIN` (19 EN codes: `EC0_BASIS..LAW_TAX`) | `scope.{country, federal_state, edition, national_annex, effective_date, binding_status}` | `norm.{standard, edition, national_annex, clause}` | `domain_id` (5 DE) + `subdomain_id` (18 DE) + `tech_path[]` + `concept_ids[]` | Decouple **Semantic Taxonomy** (`domain_id` + `subdomain_id` + `tech_path[]` + `concept_ids[]`, expanded for `lca_epd`, `circularity_reuse`, `fire_engineering`, `building_physics`, `geotechnics`, `bim_cad`, `ai_llm_ops`) from **Jurisdiction/Norm Scope** (`norm_profile` + `jurisdiction_scope`) |
| **Operational Signals & Value** | `signals` `$ref` → `NEXUS_02` | `VALUE` (`HAFTUNG..FE_FORTBILDUNG`), `SIGNAL` (13), `CAPABILITY` (8), `hashtags[5]`, `R01–R06`, `resolver_tiebreaker` | *(none)* | *(none)* | **MISSING** (`concept_ids[]` only) | Re-introduce dedicated `classification` / `routing` block (separate from semantic domain): `value_tier` (`HAFTUNG..FE_FORTBILDUNG`), `signals[]`, `capabilities[]`, normalized `labels[]` / `aliases[]` — preserving `R01–R06` & `resolver_tiebreaker` |
| **Governance & Lifecycle** | `status` (7) + `canon: bool` + `provenance.verified` | `MATURITY` (7) + `EVIDENCE` (6) | `evidence_status` (6) + `engineering_release` (`NOT_RELEASED\|ID01_APPROVED`) | `status` (3) + `engineering_result: bool` + `signoff.{reviewer, decision, decided_at, result_version, evidence_id}` | `governance.{document_state(5), development_state(7), evidence_state(5), test_state(5), human_gate(4), approval_evidence_ref}` | Keep `v0.4` 5-axis governance **PLUS**: (a) `ingestion_stage` (`DISCOVERED→EXTRACTED→CLASSIFIED→SOURCE_LINKED→REVIEWED→REGISTERED→ADOPTED`), (b) `signoff_result_version` (MUST equal `version` when `human_gate=GRANTED` — prevents stale approvals!), (c) `canon: bool` (only `true` if `development_state=ADOPTED` & `human_gate=GRANTED`) |
| **Audit & Actor Role** | `provenance.captured_by` (`HUMAN, CLA, COD, GPT, GEM, ...`) | *(none)* | `source.provider_id` | `signoff.reviewer` | `audit.{created_at, actor_role_id: ^(ID0[1-8]\|UNVERIFIED)$, executor_instance, provider, model_version, run_id, ticket_id, validator_version, input_manifest_sha256}` | **CRITICAL FIX:** Widen `actor_role_id` regex from `ID0[1-8]` to `^(ID[0-9]{2}\|HUMAN\|SCRIPT\|UNVERIFIED)$` (fixes `ID16` Antigravity & NEXUS-ROLES v1.4 incompatibility!) |
| **Relations / Graph** | `relations[]`: `{rel (10), target, note}` | 10 predicates w/ `from`, `to`, `card`, `inverse` | `relations[]`: untyped `{predicate, target_id}` | *(none)* | `relations[]`: `{predicate (21), target_id, verification_state, evidence_locator, evidence_source_id, applicability_scope}` | First-class `RelationAssertion` contract with `relation_id`, `subject_id`, `predicate` (unified canonical enum), `object_id`, `verification_state`, `evidence_source_id`, `evidence_locator`, `applicability_scope`, `asserted_at`, `asserted_by`, plus external ontology `domain/range/cardinality/inverse/acyclic` rules |
| **Typed Payloads** | 9 typed `$defs` (`SOURCE..COLLECTION`) | *(none)* | `properties[]` (22 AEC/EPD/Circularity metrics, EN 15804 stages `A1-A3..D`, `declared_unit`) | `norm` only | Only 4/23 typed (`Formula, Parameter, Verification, Solver`); **19/23 untyped `object`** | Define strict typed `$defs` payloads for all high-priority AEC types (`StandardClause`, `Formula`, `Parameter`, `Material`, `EPD`, `StructuralElement`, `Connection`, `Calculation`, `Verification`, `Result`, `Solver`, `Decision`, `Collection`) absorbing `record_v1` EPD stages & `v0.1` component/solver contracts |

---

## 4. Critical Semantic & Structural Collisions Detected (C1–C9)

| ID | Collision / Defect | Concrete Schema Evidence | Severity | Recommended P0 Resolution |
|---|---|---|---|---|
| **C1** | **Role-ID Regex Bug blocks `ID16` & Roles v1.4** | `KO v0.4` `audit.actor_role_id` enforces `^(ID0[1-8]\|UNVERIFIED)$` — rejects `ID16` (Antigravity) and any role `> ID08`. `v0.1` uses legacy 3-letter codes (`CLA, GPT, GEM`). | **CRITICAL (Blocker)** | Change pattern to `^(ID[0-9]{2}\|HUMAN\|SCRIPT\|UNVERIFIED)$`; add legacy alias table (`CLA→ID06`, `GPT→ID03`, `GEM→ID02`, `AGY→ID16`, `HUMAN→ID01`). |
| **C2** | **Missing `representation_id` & Hash Format Drift** | `v0.4` separates `source_id` and `representation_sha256` but has **no `representation_id` field**. Hash syntax clashes: `sha256:<64hex>` (`v0.1`) vs `<64hex>` (`v0.4`, `record_v1`) vs 16-hex (`knowledge-item`) vs `null` allowed (`record_v1`). | **CRITICAL** | Require non-null `representation_id` + bare 64-hex `representation_sha256` + `content_sha256`; prohibit `null` hash on any `>= EXTRACTED` KO. |
| **C3** | **Lost Verbatim Quote Grounding in `v0.4`** | `v0.1` enforces `provenance.quote` ("Fehlt Zitat → status max. DRAFT"). `v0.4` has `locator` but dropped `quote`. | **HIGH** | Add `verbatim_quote` (or `quote_hash` for licensed norms where verbatim redistribution is restricted) to `source_ref`; enforce via rule R01/R02. |
| **C4** | **Lost Liability Gate (`VALUE=HAFTUNG`), `R01–R06`, Tie-Breaker & Stale-Approval Guard** | `NEXUS_02` has `VALUE=HAFTUNG` (R04: Human Gate before EXPORT), `R01–R06`, and `resolver_tiebreaker`; `knowledge-item` has `signoff.result_version == version`. **All four were dropped in `v0.4`.** | **CRITICAL (Safety)** | Reinstate `value_tier` (`HAFTUNG..FE_FORTBILDUNG`), `result_version_bound` on `approval`, `canon` boolean (gated by `ADOPTED` + `GRANTED`), and declarative `R01–R06` + `resolver_tiebreaker` in ontology contract. |
| **C5** | **Relation Predicate Split & Missing Edge Identity** | `v0.1` (10 predicates: `CITES`, `VALIDATES`, `USES_SOLVER`) vs `v0.4` (21 predicates: `REFERENCES`, `VERIFIED_BY`, `USES`, `OVERRIDES`, `IS_A`, `PART_OF`, `PRODUCES`). Neither has `relation_id` + `subject_id` + `asserted_by/at`; `v0.4` lacks `from/to/cardinality/inverse`. | **CRITICAL** | Freeze unified canonical predicate set (~18–20 predicates) with explicit legacy mapping (`CITES→REFERENCES`, `VALIDATES→VERIFIES` / inverse `VERIFIED_BY`, `USES_SOLVER→USES_SOLVER` subtype of `USES`), `relation_id`, `subject_id`, `from/to/cardinality/inverse/acyclic` rules. |
| **C6** | **Object-Type Taxonomy Gap & `Source` Conflation** | `v0.1` (9) vs `record_v1` (9) vs `knowledge-item` (4) vs `v0.4` (23). `v0.4` omits `EPD`, `CircularityMetric`, `Product`, `Assembly`, `Collection`, `Workflow`, `Workorder`, and non-FEM `Model` (CAD/BIM/Parametric), while still including `Source` as a KO type. | **HIGH** | Freeze canonical taxonomy separating **Entity Layer** (`Source`, `Representation`) from **KO Types** (v0.4 core + `EPD`, `CircularityMetric`, `Product`, `Assembly`, `Model`, `Collection`, `Workflow`), with lossless mapping table for all 4 legacy enums. |
| **C7** | **Domain/Subdomain Language & Coverage Gap** | `NEXUS_02` uses 19 EN Eurocode/AEC/Ops codes (`EC0..EC8`, `HBV_TCC`, `LCA_GWP`, `REUSE_CIRCULAR`, `BIM_CAD`, `AI_LLM_OPS`). `v0.4` uses 5 DE domains + 18 DE subdomains and is **missing** LCA/EPD, Circularity, Fire, Building Physics, Geotechnics, BIM/CAD, AI/LLM Ops. | **HIGH** | Adopt canonical **EN machine slugs** (with DE/EN display labels in ontology dictionary) for `domain_id` + `subdomain_id` covering full AEC + Eurocodes + LCA/Circularity + BIM/CAD + AI/Governance. |
| **C8** | **19 of 23 `v0.4` Object Types Have Untyped Payloads** | `v0.4` only validates `payload` for `Formula`, `Parameter`, `Verification`, `Solver`. `Material` (incl. EN 15804 LCA `A1-A3..D` from `record_v1`), `StandardClause` (NDP), `StructuralElement`, `Calculation`, `Result`, `Decision` are untyped objects. | **HIGH** | Add strict typed `$defs` payload schemas in P1 for all Tier-1 AEC types (at minimum `StandardClause`, `Formula`, `Parameter`, `Material`, `EPD`, `StructuralElement`, `Connection`, `Calculation`, `Verification`, `Result`, `Solver`, `Decision`, `Collection`). |
| **C9** | **Lifecycle Vocabulary Mismatch & Graph-ID Leakage** | Quick-Statuscheck #06 defines `DISCOVERED→EXTRACTED→CLASSIFIED→SOURCE_LINKED→REVIEWED→REGISTERED→ADOPTED`; `v0.4` uses `development_state` (`REFERENCE..ADOPTED`); `v0.1` uses `status` (`DRAFT..RETIRED`); `knowledge-item` says `id` is shared with graph. | **MEDIUM-HIGH** | Separate `ingestion_stage` (pipeline state: `DISCOVERED..REGISTERED`) from `governance.development_state` (`REFERENCE..ADOPTED`) and `document_state` (`DRAFT..HISTORICAL`); strictly ban reusing `KO_ID` as `GRAPH_ID`. |

---

## 5. Proposed Canonical Relation Predicate Mapping (Draft for P0 Freeze)

| Canonical Predicate | Inverse | From (Domain) | To (Range) | Cardinality | Acyclic? | Evidence Required when `CONFIRMED`? | Legacy Mapping |
|---|---|---|---|---|---|---|---|
| `IS_A` | `GENERALIZES` | `*` | same/supertype | `n:m` | **YES** | Optional (ontology) | `v0.4: IS_A` |
| `PART_OF` | `CONTAINS` | `*` | `*` | `n:m` | **YES** | YES | `v0.4: PART_OF`, `v0.1/v0.4: CONTAINS` |
| `DEFINED_BY` | `DEFINES` | `Definition, Parameter, Symbol, Unit, Formula, Material` | `Standard, StandardClause, Document` | `n:m` | NO | **YES** | `v0.4: DEFINED_BY` |
| `DERIVED_FROM` | `BASIS_OF` | `Formula, Material, StructuralElement, Calculation, Result, EPD` | `StandardClause, Formula, Source, Material, Parameter` | `n:m` | **YES** | **YES** | `v0.1/v0.4: DERIVED_FROM` |
| `GOVERNED_BY` | `APPLIES_TO` | `StructuralSystem, StructuralElement, Connection, Calculation, Verification, Model` | `Standard, StandardClause, Requirement, Rule, Formula` | `n:m` | NO | **YES** | `v0.1/v0.4: APPLIES_TO`, `v0.4: GOVERNED_BY` |
| `HAS_PROPERTY` | `PROPERTY_OF` | `Material, Product, Assembly, StructuralElement, EPD` | `Parameter, Quantity` | `1:n` | NO | **YES** | `v0.4: HAS_PROPERTY` |
| `HAS_PARAMETER` | `PARAMETER_OF` | `Formula, Calculation, Verification, Solver, AnalysisModel` | `Parameter, Symbol` | `n:m` | NO | YES | `v0.4: HAS_PARAMETER` |
| `HAS_UNIT` | `UNIT_OF` | `Parameter, Symbol, Formula, Result` | `Unit` | `n:1` | NO | Optional (SI) | `v0.4: HAS_UNIT` |
| `IMPLEMENTS` | `IMPLEMENTED_BY` | `Solver, AnalysisModel, Model, Workflow` | `Formula, StandardClause, Rule, Verification` | `n:m` | NO | **YES** | `v0.1/v0.4: IMPLEMENTS`, `v0.4: IMPLEMENTED_BY` |
| `USES_SOLVER` | `SOLVER_USED_BY` | `Calculation, Verification, StructuralElement, Model, Workorder` | `Solver` | `n:m` | NO | **YES** | `v0.1: USES_SOLVER`, `v0.4: USES` (solver specialization) |
| `USES` | `USED_BY` | `Calculation, AnalysisModel, Workflow, StructuralElement` | `Material, Parameter, Formula, Product, Assembly` | `n:m` | NO | YES | `v0.4: USES` |
| `PRODUCES` | `PRODUCED_BY` | `Solver, Calculation, AnalysisModel` | `Result, Verification, Model, Evidence` | `1:n` | **YES** | **YES** | `v0.4: PRODUCES` |
| `VERIFIES` | `VERIFIED_BY` | `Verification, Solver, Evidence, Collection` | `StructuralElement, Connection, StructuralSystem, Model, Solver, Result` | `n:m` | NO | **YES** | `v0.1: VALIDATES`, `v0.4: VERIFIED_BY` |
| `SUPPORTED_BY` | `SUPPORTS` | `Decision, Verification, Result, Requirement` | `Evidence, Calculation, StandardClause` | `n:m` | NO | **YES** | `v0.4: SUPPORTED_BY` |
| `REFERENCES` | `REFERENCED_BY` | `*` | `Source, Document, Standard, StandardClause` | `n:m` | NO | **YES** | `v0.1: CITES`, `v0.4: REFERENCES` |
| `REQUIRES` | `REQUIRED_BY` | `Requirement, Rule, Verification, Solver, Workorder` | `*` | `n:m` | **YES** | YES | `v0.1/v0.4: REQUIRES` |
| `SUPERSEDES` | `SUPERSEDED_BY` | `*` | same `object_type` | `1:1` (chain) | **YES** | **YES** | `v0.1/v0.4: SUPERSEDES` |
| `OVERRIDES` | `OVERRIDDEN_BY` | `StandardClause (NA/NDP), Decision` | `StandardClause, Rule, Parameter` | `n:m` | **YES** | **YES** (jurisdiction scope mandatory) | `v0.4: OVERRIDES` |
| `CONFLICTS_WITH` | `CONFLICTS_WITH` | `*` | same `object_type` | `n:m` (symmetric) | NO | **YES** | `v0.1/v0.4: CONFLICTS_WITH` |

---

## 6. P0 Decision Freeze Package for ID01 Approval (`D1–D10`)

To unblock **P1 (canonical schema + ontology authoring)** and **P2 (ID06 test suite)**, ID01 approval is requested on these 10 crisp decisions:

- **D1 (Identity Chain):** Freeze 6 distinct IDs: `SOURCE_ID`, `REPRESENTATION_ID`, `EXTRACTION_ID` (trace), `KO_ID`, `RELATION_ID`, `GRAPH_ID` (projection only).
- **D2 (Hash Standard):** Bare 64-char lowercase SHA-256 hex (`^[0-9a-f]{64}$`), non-null on `representation_sha256` and `content_sha256`.
- **D3 (Role-ID Regex):** Widen `audit.actor_role_id` to `^(ID[0-9]{2}|HUMAN|SCRIPT|UNVERIFIED)$` (unblocks `ID16` + NEXUS-ROLES v1.4).
- **D4 (Object-Type Set):** Adopt `v0.4` PascalCase core + add `EPD`, `CircularityMetric`, `Product`, `Assembly`, `Model`, `Collection`, `Workflow`; keep `Source`/`Representation` in dedicated Source layer.
- **D5 (Domain/Subdomain Language):** Freeze canonical **English machine slugs** with bilingual DE/EN ontology labels; include EC0–EC8, HBV/TCC, CLT, Fire, Building Physics, LCA/EPD, Circularity/Reuse, BIM/CAD, FEM/RFEM, AI/LLM-Ops, Governance.
- **D6 (Routing vs Semantics):** Keep `domain_id`/`subdomain_id`/`concept_ids` purely semantic; keep `value_tier` (`HAFTUNG..FE_FORTBILDUNG`), `signals[]`, `capabilities[]`, `labels[]` in a separate `classification_routing` block with `R01–R06` + `resolver_tiebreaker`.
- **D7 (Human-Gate Binding):** Require `approval.result_version == ko.version` when `human_gate == GRANTED` and enforce `VALUE == HAFTUNG` → mandatory Human Gate before export.
- **D8 (Relation Contract):** Promote relations to first-class auditable assertions (`relation_id`, `subject_id`, `predicate`, `object_id`, `verification_state`, `evidence_source_id`, `evidence_locator`, `asserted_at`, `asserted_by`) using the unified 19-predicate table in §5.
- **D9 (Markdown↔JSON Mapping):** Define deterministic YAML frontmatter ↔ KO JSON bijective mapping (frontmatter = core metadata + `source_ref` + `classification_routing` + `governance` + `audit`; fenced `json`/`yaml` or body sections = `payload` + `relations`; SHA-256 over canonical JSON).
- **D10 (Legacy Disposition):** Mark `NEXUS_01 v0.1`, `NEXUS_02 v0.1`, `knowledge_record_v1`, `knowledge-item`, and `KO v0.4.0-REVIEW` as `HISTORICAL / REFERENCE` with explicit migration maps once `v1.0.0` passes Golden Slices + ID01 gate (no premature overwrite).

---

## 7. Prioritized Open & Pending Tasks (Reconciled Across ID01 / ID03 / ID06 / ID16)

### Track A — Knowledge Contract (`#274` / `#275`)
| Phase | Task ID | Deliverable | Recommended Owner | Reviewer | Gate / Dependency |
|---|---|---|---|---|---|
| **P0** | `P0.1` | Field-by-field mapping + 9-collision audit + `D1–D10` freeze table | **ID16** (DONE — this draft) | ID03 + ID06 | Ready for review |
| **P0** | `P0.2` | **ID01 Decision Sign-Off on `D1–D10`** (the #1 bottleneck) | **ID01** | — | **Blocks P1** |
| **P1** | `P1.1` | Author canonical `schemas/knowledge_object.v1.0.0.schema.json` (Draft 2020-12) with typed payloads | **ID03 + ID16** | ID06 | After `P0.2` |
| **P1** | `P1.2` | Author canonical `schemas/nexus_ontology_relations.v1.0.0.yaml` (axes, `R01–R06`, 19 predicates, domain/range/inverse/acyclic, aliases, tie-breaker) | **ID03 + ID16** | ID06 | After `P0.2` |
| **P1** | `P1.3` | Author canonical `schemas/relation_assertion.v1.0.0.schema.json` + `source_representation.v1.0.0.schema.json` | **ID16** | ID03 + ID06 | After `P0.2` |
| **P1** | `P1.4` | Author deterministic Markdown/Frontmatter ↔ KO JSON mapping spec + reference converter (closes Quick-Statuscheck #08 from 65% → 95%+) | **ID16** | ID03 | After `P1.1` |
| **P1** | `P1.5` | Legacy compatibility migration maps (`v0.1`, `v0.4`, `record_v1`, `knowledge-item` → `v1.0.0`) | **ID03** | ID16 | After `P1.1` |
| **P2** | `P2.1` | Synthetic valid fixtures + negative tests (duplicate IDs, hash mismatch, missing locator, `ID16` role check, stale approval version, invalid predicate domain/range, cycle checks on acyclic predicates, R01–R06 violations, deterministic replay) | **ID06** *(pre-claimed on PR #275)* | ID16 / ID03 | After `P1.1–P1.3` |
| **P3** | `P3.1` | Semantic-linker candidate relation detector + alias normalization + `CANDIDATE→CONFIRMED/REJECTED` workflow + deterministic Graph projection (reconcile **WO-0023** & **WO-0027**) | **ID03 + ID16** | ID06 | After `P2.1` |
| **P4** | `P4.1` | Golden Slices (25–50 real AEC sources: EC2/EC5 clause, TCC formula, ÖKOBAUDAT EPD/material, component, Python solver/result chain, NA override + conflict/supersession case) | **ID03 + ID06 + ID16** | Independent peer | After `P3.1` |
| **P5** | `P5.1` | Independent review, single-registry reconciliation (**WO-0022**, `file-registry.jsonl`, Artifact Registry #24), and **ID01 Adoption Gate** (`CANON / ADOPTED`) | **ID01** + independent reviewer | — | After `P4.1` |

### Track B — Artifact Inventory, Source Library & Infra Blockers (`M4–M9` + `#272`)
| Milestone | Scope | Owner | Status / Next Action |
|---|---|---|---|
| **Infra `#272`** | Fix Google OAuth `invalid_grant` on automated Drive/WORK GitHub workflows (`DELIVERY_OUTAGE_OVER_24H`) | **ID01 (PC JUL)** | **OPEN / RED** — requires local OAuth re-consent; until green, all agents do explicit dual write-back (WORK + GitHub) |
| **M4 (Remaining)** | Local app folder DONE privately by ID06 (144 deduplicated code/UI artifacts). Still open: Drive-wide folders outside `Interactive-AI-Studio-Apps`, non-code data/doc formats, `source-library/` layers `02–06` | **ID03 (Drive) + ID06 (local) + ID16 (artifact/workspace scan)** | **IN PROGRESS** — build unified Artifact Registry manifest (`artifact_id → physical_path → drive_id → SHA-256 → version → cluster → role → runtime_type → supersedes → canonical_status`, lifting #24 from 55%) |
| **M5–M6** | Recursive semantic parsing (`02_parsed`), reusable component/template extraction (`03_components`, `04_templates`), KO emission (`05_knowledge_objects`) | **ID03 + ID16** | Queued after `P1` + `M4` |
| **M7–M9** | Relation detection & Graph projection (`06_graph`), Golden Slices (`07_tests`), independent review + ID01 adoption (`08_manifests`) | **All roles + ID01 Gate** | Queued after `M6` & `P3` |

---

## 8. Reconciliation Guardrails (Anti-Drift Rules)
- Reconcile with existing Workorders **WO-0022** (`REGISTRY-CONSOLIDATION`), **WO-0023** (`SEMANTIC-LINKER`), and **WO-0027** (`NEXUS-LINT-VALIDATOR`) — **never** spin up a parallel master registry.
- Keep **Issue `#274`** as the single tracking issue and **Draft PR `#275`** (`nexus/2026-12-30-schema-ontology-consolidation`) as the single consolidation branch until `P0–P1` review.
- Every milestone write-back MUST land in **both** `@WORK` (`1HEcfQaf0JlsMPKXlDOz-z6yrVL72ifgP`) and **GitHub `#274`/`#275`** while `#272` remains RED.
#EOF
