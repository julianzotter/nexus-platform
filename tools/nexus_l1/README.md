# nexus_l1 · L1-Ingestion + RAG-Gate (MVP v0.1.0)

Deterministische CoT-Ingestion für Norm-PDFs/MD: **Preparse → Structured → Semantic → Index → Gate**. Stdlib, `pypdf` optional. Kein Netz, kein LLM.

```bash
python -m tools.nexus_l1.cli ingest norm.pdf --doc-id EN1995-1-1 --classification internal --informative-annex B
python -m tools.nexus_l1.cli query  data/packages/pkg-<hash> "Bemessungswert Biegefestigkeit kmod"
python -m tools.nexus_l1.cli check  data/packages/pkg-<hash> "γM = 1,25 für BSH" --cite "EN1995-1-1#2.4.1(1)"
```
Exit: 0 ok · 2 BLOCK · 11 Governance · 12 Format. Tests: `pytest tests/test_nexus_l1.py`.
Skills: `skills/knowledge-ingestion` (v0.2.0), `skills/nexus-rag-gate`. Lizenzierte Norm-Volltexte nie committen (`data/` ist gitignored).
