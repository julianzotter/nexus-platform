"""MCP-Hub (MCP-lite, JSON-RPC 2.0 über HTTP): tools/list und tools/call.
Start: uvicorn mcp_hub.server:app --port 8800
Bewusst NICHT als Tool exponiert: skill approve (Human-Gate bleibt beim Menschen).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from core import db, semantic, skills, stack

TOOLS = {
    "kb_index": {"fn": lambda: db.index_folder(), "description": "Markdown-Ordner indexieren (Hash-IDs, Chunks)",
                 "params": {}},
    "kb_search": {"fn": lambda query, k=5: db.search(query, k), "description": "FTS5-Suche mit Chunk-Zitaten",
                  "params": {"query": "string", "k": "int"}},
    "skill_list": {"fn": lambda: skills.scan(), "description": "Skills + Freigabestatus", "params": {}},
    "stack_check": {"fn": lambda selected: stack.check(selected), "description": "Stack-Konsistenz prüfen",
                    "params": {"selected": "string[]"}},
    "cable_golden": {"fn": lambda q=2.0, L=100.0, f=10.0: semantic.golden(q, L, f),
                     "description": "Golden-Fall Parabelseil mit 3 Nachweisebenen", "params": {"q": "float", "L": "float", "f": "float"}},
}


class RpcRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: int | str | None = None
    method: str
    params: dict = {}


app = FastAPI(title="NEXUS MCP-Hub")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])


@app.post("/mcp")
def rpc(req: RpcRequest):
    if req.method == "tools/list":
        return {"jsonrpc": "2.0", "id": req.id,
                "result": [{"name": n, "description": t["description"], "params": t["params"]} for n, t in TOOLS.items()]}
    if req.method == "tools/call":
        name, args = req.params.get("name"), req.params.get("arguments", {})
        if name not in TOOLS:
            return {"jsonrpc": "2.0", "id": req.id, "error": {"code": -32601, "message": f"Unbekanntes Tool {name}"}}
        try:
            return {"jsonrpc": "2.0", "id": req.id, "result": TOOLS[name]["fn"](**args)}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": req.id, "error": {"code": -32000, "message": str(e)}}
    return {"jsonrpc": "2.0", "id": req.id, "error": {"code": -32601, "message": "Methode unbekannt"}}
