---
name: nexus-emerging-workflow-reference
description: "Resolve the versioned Emerging Workflow skill via the authorized registry; reuse existing planning, context, review and panel tooling."
version: 4.1.0
owner: ID01
status: REVIEW_CANDIDATE
runtime: "Verified NEXUS agent runtime"
tools: "Canonical registry, access-point-navigator, nexus-grill-run, agent-team-plan, agent-team-orchestrator, model-effort-router"
---
# Emerging workflow discovery adapter
This is a public-safe reference, not a second implementation or source of truth. Resolve `nexus-emerging-workflow` version 4.1.0 through the authorized internal skill registry and verify its version and SHA-256. If unavailable, report BLOCKED for dependent execution. Do not infer access from this reference.

Reuse `skills/access-point-navigator`, `skills/nexus-grill-run`, `skills/agent-team-plan`, `skills/agent-team-orchestrator`, `skills/model-effort-router`, `mcp_bridge/ctx_router.py` and `tools/run_budget_guard.py`. Compile a bounded DAG, execute actual tools, verify evidence, stop on unresolved critical failures. No new server or watcher is provisioned.

The existing `tools/skill_inventory.py` discovers this reference and `tools/build_control_data.py` projects it into the existing Control Panel. Inventory visibility is not installation, runtime connectivity, independent review, human approval or production release. The canonical skill remains a review candidate until independently reviewed and approved. No private locations, secrets or project data belong in this public projection.
