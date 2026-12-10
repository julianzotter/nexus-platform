# nexus_l1 · L1-Ingestion + RAG-Gate (MVP v0.1.0)

Deterministische CoT-Ingestion für Norm-PDFs/MD: **Preparse → Structured → Semantic → Index → Gate**. Stdlib, `pypdf` optional. Kein Netz, kein LLM.

```bash
python -m tools.nexus_l1.cli ingest norm.pdf --doc-id EN1995-1-1 --classification internal --informative-annex B
python -m tools.nexus_l1.cli query  data/packages/pkg-<hash> "Bemessungswert Biegefestigkeit kmod"
python -m tools.nexus_l1.cli check  data/packages/pkg-<hash> "γM = 1,25 für BSH" --cite "EN1995-1-1#2.4.1(1)"
```
Exit: 0 ok · 2 BLOCK · 11 Governance · 12 Format. Tests: `pytest tests/test_nexus_l1.py`.
Skills: `skills/knowledge-ingestion` (v0.2.0), `skills/nexus-rag-gate`. Lizenzierte Norm-Volltexte nie committen (`data/` ist gitignored).

## Evaluation (v0.2)
`python -m tools.nexus_l1.evaluate <pkg> tests/gold/nexus_l1/<DOC>.jsonl --min-recall 0.9`
Baseline 2026-12-10 (`tests/gold/nexus_l1/baseline_26_12_10.json`): EN1992-1-1 Recall@5 0.955 / MRR 0.845; OIB-RL2-2023 1.000 / 0.977.
Norm PDFs are not in the repo (licence); gold files hold questions + section IDs only.
Exit 13 = quality gate (>50 % font-encoded pages, OCR required).
