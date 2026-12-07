"""Behaviour tests: integrations/anythingllm/nexus_rag_eval (hit@k, MRR, Enthaltung, HTTP-Vertrag)."""
from __future__ import annotations

import importlib.util
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

MOD = Path(__file__).resolve().parents[1] / "integrations/anythingllm/nexus_rag_eval/nexus_rag_eval.py"
spec = importlib.util.spec_from_file_location("nexus_rag_eval", MOD)
ev = importlib.util.module_from_spec(spec); spec.loader.exec_module(ev)

INDEX = {"modelspace": [("EZDXF-DRAWING|1.4.5", 0.82), ("EZDXF-LAYOUT|1.4.5", 0.51)],
         "basiseinheit": [("EZDXF-LAYOUT|1.4.5", 0.40), ("EZDXF-UNITS|1.4.5", 0.38)],
         "auftraggeber": [("EZDXF-DRAWING|1.4.5", 0.21)]}


def fake(query: str, k: int) -> list[dict]:
    for key, hits in INDEX.items():
        if key in query.lower():
            return [{"metadata": {"title": t}, "score": s} for t, s in hits][:k]
    return []


def test_hit_mrr_and_abstention():
    rows = [{"q": "Zugriff Modelspace?", "expected_source_id": "EZDXF-DRAWING"},
            {"q": "Wo steht die Basiseinheit?", "expected_source_id": "EZDXF-UNITS"},
            {"q": "Wer ist Auftraggeber?", "expected_source_id": None},
            {"q": "Revision P205?", "expected_source_id": None}]
    r = ev.evaluate(rows, fake, k=5, min_score=0.25)
    assert r["hit_at_k"] == 1.0 and abs(r["mrr"] - 0.75) < 1e-9
    assert r["abstain_rate"] == 1.0 and ev.verdict(r) == "PASS"
    r2 = ev.evaluate(rows, fake, k=1, min_score=None)
    assert r2["hit_at_k"] == 0.5 and r2["abstain_rate"] == 0.5 and ev.verdict(r2) == "FAIL"


def test_source_id_and_gold_validation(tmp_path):
    assert ev.source_id({"metadata": {"title": "SRC-1|r3"}}) == "SRC-1"
    assert ev.source_id({}) == ""
    bad = tmp_path / "g.jsonl"; bad.write_text('{"q": "x"}\n', encoding="utf-8")
    try:
        ev.load_gold(bad); assert False
    except ValueError as e:
        assert "line 1" in str(e)
    assert ev.verdict({"hit_at_k": None, "abstain_rate": None}) == "NOT_RUN"


def test_http_contract_against_fake_server(tmp_path, monkeypatch):
    seen = {}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            seen["path"], seen["auth"] = self.path, self.headers.get("Authorization")
            seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            out = json.dumps({"results": [{"metadata": {"title": "EZDXF-DRAWING|1.4.5"}, "score": 0.9}]}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(out)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        gold = tmp_path / "gold.jsonl"
        gold.write_text('{"q": "modelspace", "expected_source_id": "EZDXF-DRAWING"}\n', encoding="utf-8")
        monkeypatch.setenv("ANYTHINGLLM_API_KEY", "dummy")
        rc = ev.main(["--gold", str(gold), "--slug", "nexus-aec-cad", "--k", "5",
                      "--base", f"http://127.0.0.1:{srv.server_port}/api/v1", "--out", str(tmp_path / "e.json")])
    finally:
        srv.shutdown()
    assert rc == 0 and seen["path"] == "/api/v1/workspace/nexus-aec-cad/vector-search"
    assert seen["auth"] == "Bearer dummy" and seen["body"] == {"query": "modelspace", "topN": 5}
    res = json.loads((tmp_path / "e.json").read_text(encoding="utf-8"))
    assert res["verdict"] == "PASS" and len(res["gold_sha256"]) == 64


def test_missing_key_returns_2(tmp_path, monkeypatch):
    monkeypatch.delenv("ANYTHINGLLM_API_KEY", raising=False)
    g = tmp_path / "g.jsonl"; g.write_text("", encoding="utf-8")
    assert ev.main(["--gold", str(g), "--slug", "x"]) == 2
