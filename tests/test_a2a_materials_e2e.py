"""End-to-end A2A v1.0 suite: frontend gateway -> MATERIAL-BOSS -> material MoE experts and back.

Every agent runs as its own HTTP server (official a2a-sdk, JSON-RPC binding). The tests check discovery,
the JSON-RPC wire format, task lifecycle, context propagation, message/data flow, the source gate,
degraded operation and the Markdown download/upload roundtrip.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import uuid
from pathlib import Path

import pytest

try:
    import httpx
    from tools.a2a_materials import knowledge
    from tools.a2a_materials.server import start_cluster
except ImportError as exc:  # dependency gate: never silently skip in CI
    if os.environ.get("CI") == "true" or os.environ.get("GITHUB_ACTIONS") == "true":
        raise
    pytest.skip(f"a2a-sdk[http-server] not installed: {exc}", allow_module_level=True)

ROOT = Path(__file__).resolve().parents[1]
CURTAIN = ("Welche kreislauffähigen Low-Carbon-Schichten für eine vorgehängte Holztafelbau-Außenwand "
           "(Curtainwall) aus Stroh-Einblasdämmung, Lehmtrockenbauplatten und Vollholz-Ständern mit OSB "
           "innen und MDF außen? Bitte mit WUFI-Bauphysik und Ökobilanz.")
EXPECTED = {"STROH", "LEHM", "HOLZ", "BAUPHYSIK", "PREFAB", "LCA"}
HEADERS = {"A2A-Version": "1.0"}


def rpc(url: str, method: str, params: dict) -> dict:
    body = {"jsonrpc": "2.0", "id": str(uuid.uuid4()), "method": method, "params": params}
    return httpx.post(url + "/a2a", json=body, headers=HEADERS, timeout=30).json()


def chat(gateway: str, text: str, context_id: str | None = None) -> dict:
    resp = httpx.post(gateway + "/api/chat", json={"text": text, "contextId": context_id}, timeout=60)
    assert resp.status_code == 200, resp.text
    return resp.json()


@pytest.fixture(scope="module")
def cluster() -> dict:
    return start_cluster()


@pytest.fixture(scope="module")
def curtain(cluster: dict) -> dict:
    return chat(cluster["gateway"], CURTAIN)


def test_every_agent_publishes_a_v1_agent_card(cluster: dict) -> None:
    for url in [cluster["boss"], *cluster["experts"].values()]:
        c = httpx.get(url + "/.well-known/agent-card.json", timeout=10).json()
        iface = c["supportedInterfaces"][0]
        assert (iface["protocolBinding"], iface["protocolVersion"]) == ("JSONRPC", "1.0")
        assert iface["url"] == url + "/a2a"
        assert c["skills"] and c["name"]


def test_expert_answers_raw_jsonrpc_send_message(cluster: dict) -> None:
    msg = {"role": "ROLE_USER", "messageId": str(uuid.uuid4()), "parts": [{"text": "Lehmplatte Brandschutz"}]}
    task = rpc(cluster["experts"]["LEHM"], "SendMessage", {"message": msg})["result"]["task"]
    assert task["status"]["state"] == "TASK_STATE_COMPLETED"
    assert task["history"][0]["parts"][0]["text"] == "Lehmplatte Brandschutz"
    data = next(p["data"] for p in task["artifacts"][0]["parts"] if "data" in p)
    assert data["expert"] == "LEHM" and all(c["source"] for c in data["claims"])


def test_unknown_jsonrpc_method_is_a_protocol_error(cluster: dict) -> None:
    assert rpc(cluster["boss"], "NoSuchMethod", {})["error"]["code"] == -32601


def test_frontend_boss_experts_flow_and_context(cluster: dict, curtain: dict) -> None:
    assert curtain["state"] == "TASK_STATE_COMPLETED"
    trace = curtain["data"]["trace"]
    assert {t["expert"] for t in trace} == EXPECTED
    for row in trace:
        assert row["state"] == "TASK_STATE_COMPLETED" and row["context_id"] == curtain["contextId"]
        task = rpc(cluster["experts"][row["expert"]], "GetTask", {"id": row["task_id"]})["result"]
        assert task["status"]["state"] == "TASK_STATE_COMPLETED"
        assert curtain["taskId"] in task["history"][0]["referenceTaskIds"]
    boss = rpc(cluster["boss"], "GetTask", {"id": curtain["taskId"]})["result"]
    assert boss["status"]["state"] == "TASK_STATE_COMPLETED" and boss["contextId"] == curtain["contextId"]


def test_boss_answer_contains_no_invented_claims(curtain: dict) -> None:
    pack = {c["id"]: c for e in knowledge.load().values() for c in e.claims}
    delivered = {c["id"] for t in curtain["data"]["trace"] for c in t["claims"]}
    cited = set(re.findall(r"\[([A-Z]{2}-\d{2})\]", curtain["markdown"]))
    assert cited and cited <= delivered <= set(pack)
    facts, _, rest = curtain["markdown"].partition("### Offene Punkte")
    for cid in cited:
        assert (cid in facts) == (pack[cid]["status"] in knowledge.FACT_STATUSES), cid
    assert "### Quellen" in rest and "EN 15026" in rest


def test_signal_matrix_routes_and_asks_back(cluster: dict) -> None:
    experts = knowledge.load()
    assert [r["expert"] for r in knowledge.route("Lehmputz für die Innenwand", experts)] == ["LEHM"]
    rules = {r["expert"]: r["rule"] for r in knowledge.route(CURTAIN, experts)}
    assert rules["BAUPHYSIK"] and rules["LCA"] and rules["PREFAB"]
    assert chat(cluster["gateway"], "Guten Morgen")["state"] == "TASK_STATE_INPUT_REQUIRED"


def test_knowledge_gate_rejects_claim_without_source() -> None:
    bad = {"experts": {"X": {"signals": ["x"], "claims": [{"id": "X-01", "status": "NORM_REFERENCE", "text": "t", "source": " "}]}}}
    with pytest.raises(knowledge.KnowledgeError, match="NO_SOURCE_NO_CLAIM"):
        knowledge.validate(bad)


def test_unreachable_expert_is_reported_not_invented() -> None:
    degraded = start_cluster(skip=("STROH",))
    result = chat(degraded["gateway"], CURTAIN)
    rows = {t["expert"]: t for t in result["data"]["trace"]}
    assert rows["STROH"]["state"] == "UNREACHABLE" and not rows["STROH"]["claims"]
    assert all(r["state"] == "TASK_STATE_COMPLETED" for k, r in rows.items() if k != "STROH")
    assert "[BLK] Keine Antwort" in result["markdown"] and "[ST-" not in result["markdown"]


def test_markdown_download_upload_roundtrip_continues_context(cluster: dict, curtain: dict) -> None:
    gw, cid = cluster["gateway"], curtain["contextId"]
    md = httpx.get(gw + "/api/export", params={"contextId": cid}, timeout=10).text
    assert md.startswith("---\nschema: nexus.a2a_materials.conversation/1.0") and f"context_id: {cid}" in md
    tampered = httpx.post(gw + "/api/import", content=md.replace("EN 15026", "EN 99999").encode(), timeout=10)
    assert tampered.status_code == 422
    restored = httpx.post(gw + "/api/import", content=md.encode(), timeout=10).json()
    assert restored["contextId"] == cid and [t["role"] for t in restored["turns"]][:2] == ["user", "boss"]
    follow = chat(gw, "Und welche EPD-Daten braucht die Ökobilanz?", cid)
    assert follow["contextId"] == cid and "LCA" in {t["expert"] for t in follow["data"]["trace"]}


def sse_events(url: str, method: str, params: dict) -> list[dict]:
    body = {"jsonrpc": "2.0", "id": str(uuid.uuid4()), "method": method, "params": params}
    hdr = {**HEADERS, "Accept": "text/event-stream"}
    with httpx.stream("POST", url + "/a2a", json=body, headers=hdr, timeout=60) as resp:
        assert resp.headers["content-type"].startswith("text/event-stream")
        return [json.loads(line[5:])["result"] for line in resp.iter_lines() if line.startswith("data:")]


def test_streaming_reports_live_progress_per_expert(cluster: dict) -> None:
    msg = {"role": "ROLE_USER", "messageId": str(uuid.uuid4()), "parts": [{"text": CURTAIN}]}
    events = sse_events(cluster["boss"], "SendStreamingMessage", {"message": msg})
    assert "task" in events[0]
    status = [e["statusUpdate"]["status"] for e in events if "statusUpdate" in e]
    texts = [s.get("message", {}).get("parts", [{}])[0].get("text", "") for s in status]
    assert any(t.startswith("Experten angefragt:") for t in texts)
    assert sorted(t.split(":")[0] for t in texts if re.search(r"\(\d/6\)$", t)) == sorted(EXPECTED)
    assert [e["artifactUpdate"]["artifact"]["name"] for e in events if "artifactUpdate" in e] == ["boss-answer"]
    assert status[-1]["state"] == "TASK_STATE_COMPLETED" and "statusUpdate" in events[-1]


def test_v03_clients_are_served_on_the_same_endpoint(cluster: dict) -> None:
    msg = {"kind": "message", "role": "user", "messageId": str(uuid.uuid4()), "parts": [{"kind": "text", "text": "Lehmputz"}]}
    body = {"jsonrpc": "2.0", "id": 1, "method": "message/send", "params": {"message": msg}}
    task = httpx.post(cluster["experts"]["LEHM"] + "/a2a", json=body, timeout=30).json()["result"]
    assert (task["kind"], task["status"]["state"]) == ("task", "completed")


def test_cancel_and_unknown_task_are_protocol_errors(cluster: dict) -> None:
    lehm = cluster["experts"]["LEHM"]
    msg = {"role": "ROLE_USER", "messageId": str(uuid.uuid4()), "parts": [{"text": "Lehm"}]}
    tid = rpc(lehm, "SendMessage", {"message": msg})["result"]["task"]["id"]
    assert rpc(lehm, "CancelTask", {"id": tid})["error"]["code"] == -32002  # completed is terminal
    assert rpc(lehm, "GetTask", {"id": "no-such-task"})["error"]["code"] == -32001


def test_evidence_classes_are_derived_never_claimed(curtain: dict) -> None:
    claims = [c for row in curtain["data"]["trace"] for c in row["claims"]]
    assert {c["evidence"] for c in claims} <= {"CHK", "HYP"}  # no byte-verified source linked yet
    assert all(c["evidence"] == knowledge.EVIDENCE_BY_STATUS[c["status"]] for c in claims)
    assert "Evidenz VER" not in curtain["markdown"] and "Evidenz CHK" in curtain["markdown"]
    base = {"id": "X-1", "status": "NORM_REFERENCE", "tags": [], "text": "t", "source": "EN 1"}
    assert knowledge.evidence({**base, "source_sha256": "a" * 64, "locator": "S. 3, Tab. 2"}) == "VER"
    with pytest.raises(knowledge.KnowledgeError, match="VER needs"):
        knowledge.validate({"experts": {"X": {"signals": ["x"], "claims": [{**base, "locator": "S. 3"}]}}})


def test_browser_ui_end_to_end(cluster: dict, tmp_path: Path) -> None:
    node = shutil.which("node")
    probe = subprocess.run([node or "node", "-e", "require('playwright')"], capture_output=True) if node else None
    if not probe or probe.returncode != 0:
        pytest.skip("Node Playwright not available (UI check runs where it is installed)")
    script = ROOT / "tools" / "a2a_materials" / "ui_e2e.cjs"
    res = subprocess.run([node, str(script), cluster["gateway"], CURTAIN, str(tmp_path)],
                         capture_output=True, text=True, timeout=120)
    assert res.returncode == 0, res.stdout + res.stderr
    report = json.loads(res.stdout.strip().splitlines()[-1])
    assert report["traceRows"] == len(EXPECTED) and report["expertSections"] >= len(EXPECTED)
    assert report["downloadStartsWithFrontMatter"] and report["restoredMessages"] == 2
    assert report["consoleErrors"] == [] and report["mangledStates"] is False
