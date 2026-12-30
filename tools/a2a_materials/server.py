"""Frontend gateway + A2A cluster (BOSS and experts on separate ports). Run: python -m tools.a2a_materials.server"""
from __future__ import annotations

import socket
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

import uvicorn
from a2a.client import ClientConfig, create_client
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes.agent_card_routes import create_agent_card_routes
from a2a.server.routes.jsonrpc_routes import create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import Message, Part, Role, SendMessageRequest, TaskState
from google.protobuf.json_format import MessageToDict
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, PlainTextResponse
from starlette.routing import Route

from .agents import ExpertExecutor, card
from .boss import BossExecutor
from .conversation import export_md, import_md
from .knowledge import load

STATIC = Path(__file__).resolve().parent / "static"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def agent_app(executor, agent_card) -> Starlette:
    handler = DefaultRequestHandler(agent_executor=executor, task_store=InMemoryTaskStore(), agent_card=agent_card)
    return Starlette(routes=create_agent_card_routes(agent_card) + create_jsonrpc_routes(handler, "/a2a", enable_v0_3_compat=True))


def serve(app: Starlette, port: int) -> uvicorn.Server:
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=srv.run, daemon=True).start()
    deadline = time.time() + 15
    while not srv.started:
        if time.time() > deadline:
            raise RuntimeError(f"server on {port} did not start")
        time.sleep(0.05)
    return srv


@dataclass
class Gateway:
    """Frontend backend: takes chat input, forwards it to the BOSS over A2A, keeps conversations."""
    boss_url: str
    agent_urls: dict[str, str]
    conversations: dict[str, list[dict]] = field(default_factory=dict)

    async def chat(self, request: Request) -> JSONResponse:
        body = await request.json()
        text = str(body.get("text", "")).strip()
        if not text:
            return JSONResponse({"error": "empty input"}, status_code=400)
        context_id = body.get("contextId") or None
        msg = Message(role=Role.ROLE_USER, parts=[Part(text=text)], message_id=str(uuid.uuid4()))
        if context_id:
            msg.context_id = context_id
        client = await create_client(self.boss_url, ClientConfig(streaming=False))
        task = None
        async for resp in client.send_message(SendMessageRequest(message=msg)):
            task = resp.task
        markdown, data = "", {}
        for art in task.artifacts:
            for part in art.parts:
                if part.HasField("data"):
                    data = MessageToDict(part.data)
                elif part.text:
                    markdown = part.text
        turns = self.conversations.setdefault(task.context_id, [])
        turns += [{"role": "user", "text": text}, {"role": "boss", "text": markdown, "task_id": task.id}]
        return JSONResponse({"contextId": task.context_id, "taskId": task.id,
                             "state": TaskState.Name(task.status.state), "markdown": markdown, "data": data})

    async def export(self, request: Request) -> PlainTextResponse:
        cid = request.query_params.get("contextId", "")
        if cid not in self.conversations:
            return PlainTextResponse("unknown contextId", status_code=404)
        return PlainTextResponse(export_md(cid, self.conversations[cid]), media_type="text/markdown")

    async def import_(self, request: Request) -> JSONResponse:
        try:
            cid, turns = import_md((await request.body()).decode("utf-8"))
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        self.conversations[cid] = turns
        return JSONResponse({"contextId": cid, "turns": turns})

    async def agents(self, request: Request) -> JSONResponse:
        return JSONResponse({"boss": self.boss_url, "experts": self.agent_urls})

    def app(self) -> Starlette:
        return Starlette(routes=[
            Route("/", lambda r: FileResponse(STATIC / "index.html")),
            Route("/api/chat", self.chat, methods=["POST"]), Route("/api/export", self.export),
            Route("/api/import", self.import_, methods=["POST"]), Route("/api/agents", self.agents)])


def start_cluster(skip: tuple[str, ...] = ()) -> dict:
    """Start every expert, the BOSS and the gateway on free localhost ports; `skip` simulates a down expert."""
    experts = load()
    urls, servers = {}, []
    for key, exp in experts.items():
        port = free_port()
        urls[key] = f"http://127.0.0.1:{port}"
        if key not in skip:
            app = agent_app(ExpertExecutor(exp), card(exp.name, exp.description, urls[key], key.lower(), list(exp.signals[:5])))
            servers.append(serve(app, port))
    boss_port = free_port()
    boss_url = f"http://127.0.0.1:{boss_port}"
    boss_card = card("MATERIAL-BOSS", "Orchestriert Material-MoE-Experten über A2A.", boss_url, "boss", ["orchestrator"])
    servers.append(serve(agent_app(BossExecutor(experts, urls), boss_card), boss_port))
    gw = Gateway(boss_url, urls)
    gw_port = free_port()
    servers.append(serve(gw.app(), gw_port))
    return {"gateway": f"http://127.0.0.1:{gw_port}", "boss": boss_url, "experts": urls, "servers": servers, "gw": gw}


if __name__ == "__main__":
    info = start_cluster()
    print(f"NEXUS A2A cluster ready: open {info['gateway']}  (BOSS {info['boss']})")
    threading.Event().wait()
