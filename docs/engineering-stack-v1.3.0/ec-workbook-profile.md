# EC Workbook domain profile v1.0.0 (public-safe specification)

Status: PROPOSED / REVIEW_REQUIRED. Extends engineering-stack v1.3.0; no runtime installation or release implied.

- Use Excel as the workbook calculation engine and independent Python as reference; openpyxl is I/O, not recalculation.
- Preserve original workbook, formula graph, named ranges, media and external-link inventory. Recalculate an isolated approved copy with a real calculation engine.
- Canonical units: N, mm, Nmm, MPa. Explicit boundary conversion; reject incompatible units and missing evidence.
- Routes: EC0_LOADS, EC2_RC, EC5_TIMBER_HBV, FEM, WORKBOOK_PARSE, WORKBOOK_VERIFY, BIM_QTO, LCA_EPD, KNOWLEDGE_INGEST, REPORT_WRITEBACK.
- Norm evidence: edition, jurisdiction, applicable national annex, clause/table, applicability, exceptions, source identity and hash. Historical or synthetic inputs cannot establish normative compliance.
- Validation: source gate, unit check, equilibrium, stability, convergence where applicable, independent benchmark, full ULS/SLS coverage. Preserve utilization above 1 as a valid failed engineering check. Distinguish invalid inputs from failed checks.
- Orchestration: exact lookup before hybrid retrieval; MMR only after mandatory source filtering; typed tool calls; bounded refinements; independent review and human approval. External role routing is not internal model MoE.
- Security: no raw project data, licensed standards, credentials or private source pointers in public repositories; local services require explicit authenticated bridge.
- Synthetic fixture: simply supported Euler-Bernoulli beam, q=10 N/mm, L=6000 mm, EI=2e13 Nmm2; R=30000 N each, M=45000000 Nmm, w=8.4375 mm. Analytical benchmark only, no code compliance claim.

The local profile's schema/fixture tests are not evidence of live Excel, MCP, RFEM or production integration. This is a sanitized specification mirror, not byte-identical to the internal profile package.
