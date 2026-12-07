# nexus_rag_eval – Retrieval-Abnahme AnythingLLM (T-A8 / T-B5)

Misst hit@k, MRR und Enthaltungsrate über `POST /api/v1/workspace/{slug}/vector-search` – ohne LLM, deterministisch.
Status: Code + Tests (Fake-Server) grün; gegen echte Instanz **NOT_RUN**.

```powershell
$env:ANYTHINGLLM_API_KEY = "<lokal, nie in Drive/WORK>"
python nexus_rag_eval.py --gold gold.example.jsonl --slug nexus-aec-cad --k 5 --min-score 0.25 --out eval.json
```

- Gold-JSONL: `{"q": "...", "expected_source_id": "SRC"}`; Negativfall `"expected_source_id": null`.
- Dokument-`title` beim Import = `source_id|revision` (T-A9), sonst ist keine Zuordnung möglich.
- PASS: hit@k ≥ 0,8 und Enthaltung ≥ 0,9 (Report 0282 §7.3). Exit 0 = PASS, 1 = FAIL, 2 = Key fehlt.
- Feldnamen (`results`, `metadata.title`, `score`) gegen `/api/docs` der installierten Version prüfen.
