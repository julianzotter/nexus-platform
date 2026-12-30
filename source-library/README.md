# NEXUS Source Library — Architecture v0.1

Status: PROPOSED / SEED

## Layers
- 00_source/ — immutable source references / original bytes
- 01_metadata/ — provider identity, path, version, SHA-256, runtime type, license/access
- 02_parsed/ — deterministic structural/semantic parser outputs
- 03_components/ — extracted reusable UI/code/data components
- 04_templates/ — normalized implementation templates and wrappers
- 05_knowledge_objects/ — atomic semantic Knowledge Objects
- 06_graph/ — relation assertions and graph projections
- 07_tests/ — golden cases, negative cases, regression results
- 08_manifests/ — inventory manifests, lineage, build metadata

## Identity
SOURCE_ID != REPRESENTATION_ID != ARTIFACT_ID != KO_ID != RELATION_ID != GRAPH_ID

## Seed
- current web-dashboard inventory: 139 nodes / 15 clusters
- Drive inventory artifact: 1VWvIErFC4Q2dXwn0rHHupOZQXT8ycLKV
- local seed hash: de37320718a1ca15aafe33ab9a1c646cd710469bd8eded2bad3c990d007686dc

## Initial families
- Control Tower
- Dashboard Registry
- Engineering Workbench
- Material Atlas
- Source / Knowledge Atlas
- Parser / Ingestion
- Master Builder / MOE
- Skills Factory
- FT-Träger / Eurocode / CAD-EZDXF
- GPT migration / expert reconstruction

## Build order
SOURCE -> METADATA -> PARSE -> COMPONENTS -> TEMPLATES -> KNOWLEDGE OBJECTS -> RELATIONS -> GRAPH -> TESTS -> CANONICAL CANDIDATE

## Governance
Read-only discovery first. Legacy artifacts stay preserved. ID01 adoption required before canonical promotion.