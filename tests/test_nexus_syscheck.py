"""Behaviour tests: local_stack/windows/nexus_syscheck.py (nur lesend, Secrets nie im Klartext)."""
from __future__ import annotations

import importlib.util
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

MOD = Path(__file__).resolve().parents[1] / "local_stack/windows/nexus_syscheck.py"
spec = importlib.util.spec_from_file_location("nexus_syscheck", MOD)
sc = importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)


def serve(routes: dict):
    class H(BaseHTTPRequestHandler):
        def _send(self):
            code, body = routes.get(self.path, (404, {}))
            raw = json.dumps(body).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(raw)
        do_GET = do_POST = _send

        def log_message(self, *a):
            pass
    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def test_secrets_never_in_report(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-SECRET-VALUE-123")
    status, d = sc.check_env()
    assert d["secrets"]["OPENAI_API_KEY"] == "SET"
    assert "sk-SECRET-VALUE-123" not in json.dumps(d)


def test_env_deviation_flagged(monkeypatch):
    for k, v in sc.OLLAMA_EXPECTED.items():
        monkeypatch.setenv(k, v)
    assert sc.check_env()[0] == "PASS"
    monkeypatch.setenv("OLLAMA_CONTEXT_LENGTH", "262144")
    st, d = sc.check_env()
    assert st == "WARN" and d["abweichung_soll"]["OLLAMA_CONTEXT_LENGTH"]["ist"] == "262144"


def test_ollama_gpu_offload_and_missing(monkeypatch):
    srv = serve({"/api/version": (200, {"version": "0.40.11"}),
                 "/api/tags": (200, {"models": [{"name": "nexus-q35-9b-16k:latest"}, {"name": "nomic-embed-text:latest"}]}),
                 "/api/ps": (200, {"models": [{"name": "qwen3.5:9b", "size": 100, "size_vram": 58, "context_length": 262144}]})})
    try:
        monkeypatch.setattr(sc, "OLLAMA", f"http://127.0.0.1:{srv.server_port}")
        st, d = sc.check_ollama()
    finally:
        srv.shutdown()
    assert st == "WARN" and d["cpu_offload"][0]["gpu_pct"] == 58 and d["missing"] == []


def test_ollama_down_is_fail(monkeypatch):
    monkeypatch.setattr(sc, "OLLAMA", "http://127.0.0.1:9")
    assert sc.check_ollama()[0] == "FAIL"


def test_storage_and_full_run(tmp_path, monkeypatch, capsys):
    work = tmp_path / "LLM-LOCAL-SSOT" / "WORK"; work.mkdir(parents=True)
    (work / "_AGBS.md").write_text("agbs", encoding="utf-8")
    st, d = sc.check_storage(tmp_path)
    assert st == "PASS" and len(d["agbs_sha256"]) == 64
    monkeypatch.setattr(sc, "all_checks", lambda root: [("S01", "System", sc.check_system),
                                                       ("SX", "Boom", lambda: 1 / 0)])
    rc = sc.main(["--out-dir", str(tmp_path / "rep"), "--drive-root", str(tmp_path), "--device", "DEV-TEST"])
    rep = json.loads(next((tmp_path / "rep").glob("syscheck_*.json")).read_text(encoding="utf-8"))
    assert rc == 1 and rep["state"] == "DONE" and rep["device"] == "DEV-TEST"
    assert rep["checks"][1]["status"] == "FAIL" and "ZeroDivisionError" in rep["checks"][1]["detail"]["exception"]
    assert next((tmp_path / "rep").glob("*.json.sha256")).read_text().split()[0] == \
        __import__("hashlib").sha256(next((tmp_path / "rep").glob("syscheck_*.json")).read_bytes()).hexdigest()


def test_model_identity_reports_digest_and_flags_missing_license(monkeypatch):
    tags = {"models": [{"name": "nexus-q35-9b-16k:latest", "digest": "abc", "details": {"quantization_level": "Q4_K_M"}}]}
    routes = {"/api/tags": (200, tags), "/api/show": (200, {"license": "Apache License\nVersion 2.0", "template": "t"})}
    srv = serve(routes)
    try:
        monkeypatch.setattr(sc, "OLLAMA", f"http://127.0.0.1:{srv.server_port}")
        st, d = sc.check_models()
        routes["/api/show"] = (200, {"template": "t"})
        st_missing, d_missing = sc.check_models()
    finally:
        srv.shutdown()
    m = d["models"][0]
    assert st == "PASS" and m["digest"] == "abc" and m["quantization"] == "Q4_K_M"
    assert m["license_first_line"] == "Apache License" and len(m["license_sha256"]) == 64
    assert st_missing == "WARN" and d_missing["ohne_digest_quantisierung_oder_lizenz"] == ["nexus-q35-9b-16k:latest"]


def test_reference_state_lists_bridges_without_leaking_other_fields(tmp_path, monkeypatch):
    monkeypatch.setattr(sc, "runtime_dir", lambda: tmp_path)
    cfg = {"ollama": {"default_model": "m"}, "bridges": [{"name": "a", "src": "x"}, {"name": "b", "enabled": False}], "note": "PRIVATE"}
    (tmp_path / "nexus-local.json").write_text(json.dumps(cfg), encoding="utf-8-sig")
    st, d = sc.check_reference_state(MOD.parents[2])
    assert st == "PASS" and d["default_model"] == "m" and len(d["repo_commit"]) == 40
    assert d["bridges"] == [{"name": "a", "enabled": True}, {"name": "b", "enabled": False}]
    assert "PRIVATE" not in json.dumps(d)


def test_reference_state_without_config_is_not_pass(tmp_path, monkeypatch):
    monkeypatch.setattr(sc, "runtime_dir", lambda: tmp_path)
    assert sc.check_reference_state(MOD.parents[2])[0] == "WARN"
