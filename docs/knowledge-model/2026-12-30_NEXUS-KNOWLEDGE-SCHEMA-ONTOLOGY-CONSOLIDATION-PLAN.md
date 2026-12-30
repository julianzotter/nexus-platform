---
name: 2026-12-30_NEXUS-KNOWLEDGE-SCHEMA-ONTOLOGY-CONSOLIDATION-PLAN
version: 0.1.0
status: PROPOSED
role_id: ID03
executor_instance: ChatGPT Private
ticket_id: GITHUB-274
run_id: 2026-12-30-SCHEMA-ONTOLOGY-AUDIT
source_identity: Drive Quick-Statuscheck + NEXUS schema templates + nexus-platform
---

# NEXUS Knowledge Schema / Ontology Consolidation Plan

## STATUS
- Discovery: COMPLETE for the scoped source set.
- Adoption: NOT_REQUESTED.
- Canonical schema replacement: NOT_DONE.
- Existing registries: NOT_MODIFIED.
- Main branch: unchanged; proposal is on a dedicated branch.

## Evidence

### Quick-status matrix 2026-12-30
- Shared language: 85%.
- Knowledge pipeline: 80%.
- KO schema discovery: 95%.
- Ontology discovery: 90%.
- KO-v0.4 review: 90%.
- KO lifecycle: 90%.
- Source separation: 95%.
- Markdown → KO mapping: 65%.
- Artifact registry: 55%.
- Overall state: 82%.

### Existing schema families
1. NEXUS_01_KNOWLEDGE-OBJECT.schema_v0.1.json
   - Base KO + 9 subtypes.
   - Stable KO ID.
   - Provenance + SHA-256.
   - Signal vector.
   - Legacy relation vocabulary.
2. NEXUS_02_ONTOLOGY-SIGNALS-RELATIONS_v0.1.yaml
   - Axes: DOMAIN, VALUE, SIGNAL, CAPABILITY, MATURITY, EVIDENCE.
   - Consistency rules.
   - Relation domain/range/cardinality/inverse.
   - Resolver tie-breaker.
3. knowledge/nexus-aec-seed/schema/knowledge_record_v1.schema.json
   - JSON Schema Draft 2020-12.
   - Evidence-backed AEC record.
   - Source contract with provider, URI, locator, retrieval time, version and content hash.
   - Scope/jurisdiction/edition.
4. schemas/knowledge-item.schema.json
   - Older compact contract.
   - Stable ID, kind, source_file_id, version, status.
   - Norm profile + engineering-result signoff.
5. nexus_knowledge_object_schema_v0.4.0_REVIEW.json
   - Draft 2020-12.
   - 23 object types.
   - Source/representation separation.
   - Domain/subdomain, norm profile, context.
   - Separate governance/evidence/test/human-gate axes.
   - Relation verification state + evidence locator/source.
   - Explicitly REVIEW / NOT ADOPTED.
   - Strongest current consolidation candidate, but not canonical.

## Key architecture decision
The target identity chain is:
SOURCE → REPRESENTATION → EXTRACTION → KNOWLEDGE_OBJECT → RELATION_ASSERTION → KNOWLEDGE_GRAPH_PROJECTION

Identity layers MUST stay distinct:
- SOURCE_ID = logical origin/source identity.
- REPRESENTATION_ID = concrete file/representation/version/hash identity.
- KO_ID = atomic semantic knowledge-object identity.
- RELATION_ID = individually auditable assertion.
- GRAPH_ID = projection/index identity; not a replacement for source or KO identity.

## Canonical KO target
Required core:
- object_id
- object_type
- title
- version
- source_ref
- content_sha256
- ontology/classification
- governance
- audit
- payload

Mandatory source_ref minimum:
- source_id
- source_uri
- locator
- representation_sha256
- retrieved_at
- source_status

## Classification model
- DOMAIN = semantic/fachliche domain.
- SUBDOMAIN = finer fachliche classification.
- SIGNAL = what the object represents.
- CAPABILITY = what the object can be used for.
- PROJECT = contextual routing dimension.
- MATURITY = development/adoption state.
- EVIDENCE = epistemic/source status.
- LABEL/ALIAS = normalized human/machine vocabulary.
- Do not overload one axis with routing, maturity, evidence and semantics.

## Relation model
Every relation assertion SHOULD contain:
- relation_id
- subject_id
- predicate
- object_id
- verification_state
- evidence_source_id
- evidence_locator
- applicability_scope
- asserted_at
- asserted_by
- validator/reviewer when applicable.

Lifecycle: CANDIDATE → CONFIRMED or CANDIDATE → REJECTED.
CONFIRMED requires source evidence + locator for evidence-bearing relations.

## Pending work
### P0 — Contract freeze
- Map all current schema families field-by-field.
- Detect semantic collisions.
- Freeze source/representation/KO/relation/graph identities.
- Freeze canonical object types.
- Freeze domain/subdomain vocabulary.
- Freeze signal/capability/maturity/evidence axes.
- Freeze relation predicates + inverse + domain/range/cardinality.
- Freeze deterministic ID and hashing rules.

### P1 — Formal contracts
- Create canonical knowledge_object.schema.json Draft 2020-12.
- Create canonical ontology/relations JSON or YAML contract.
- Create deterministic Markdown/frontmatter → KO JSON mapping.
- Define cross-schema references.
- Define compatibility mappings for legacy schemas.
- Mark superseded schemas explicitly HISTORICAL/REFERENCE.

### P2 — Validation
- Synthetic KO fixtures.
- Negative fixtures.
- Duplicate-ID cases.
- Hash mismatch.
- Missing locator.
- Unresolvable relation.
- Invalid relation domain/range.
- Cyclic hierarchy checks.
- Conflicting sources.
- Evidence-state/maturity consistency tests.
- Deterministic serialization/replay.

### P3 — Semantic linker
- Candidate relation detector.
- Ontology label normalization.
- Alias resolution.
- Parent/child resolution.
- Relation verification workflow.
- Source-backed relation evidence.
- Graph projection generator.

### P4 — Golden Slices
- 25–50 representative sources.
- Source → representation → parse → KO → relation → graph.
- At least one normative clause.
- At least one formula.
- At least one material record.
- At least one engineering component.
- At least one solver/result chain.
- At least one conflict/supersession case.

### P5 — Governance
- Independent review.
- Registry reconciliation.
- ID01 adoption.
- Only then CANON/ADOPTED promotion.

## Existing work to reconcile
- Workorder 0022: REGISTRY-CONSOLIDATION.
- Workorder 0023: SEMANTIC-LINKER.
- Workorder 0027: NEXUS-LINT-VALIDATOR.
- Existing file-registry.jsonl.
- Existing knowledge seed validators.
- Existing KO-v0.4 review.
- Existing NEXUS-01/NEXUS-02 templates.
- Do not create a parallel master registry.

## Definition of DONE
- Exactly one canonical KO schema.
- Exactly one canonical ontology/relation contract.
- Legacy schemas mapped and clearly non-canonical.
- Every atomic KO has source identity + representation hash + locator.
- Every confirmed relation is evidence-backed and resolvable.
- Graph projection reproducible from KO + relations.
- Deterministic validation passes.
- Golden Slices pass.
- Independent review complete.
- ID01 adoption documented.
- Registry and aliases updated only after the adoption gate.

## Current status
PROPOSED / REVIEW_REQUIRED
No production release.
No registry replacement.
No canonical promotion.
No write to main.