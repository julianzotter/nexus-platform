"""A2A v1.0 agents (official a2a-sdk): one executor per material expert and the MATERIAL-BOSS."""
from __future__ import annotations

import uuid

from a2a.client import ClientConfig, create_client
from a2a.helpers.proto_helpers import new_data_part, new_task_from_user_message, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.tasks import TaskUpdater
from a2a.types import (AgentCapabilities, AgentCard, AgentInterface, AgentSkill, Message, Part,
                       Role, SendMessageRequest, TaskState)
from google.protobuf.json_format import MessageToDict

from .knowledge import FACT_STATUSES, Expert, select_claims  # noqa: F401 (FACT_STATUSES re-exported)

PROTOCOL = "1.0"


def card(name: str, description: str, url: str, skill_id: str, tags: list[str]) -> AgentCard:
    """Agent Card for discovery at /.well-known/agent-card.json (JSON-RPC binding)."""
    return AgentCard(
        name=name, description=description, version="0.1.0",
        supported_interfaces=[AgentInterface(url=url + "/a2a", protocol_binding="JSONRPC", protocol_version=PROTOCOL)],
        capabilities=AgentCapabilities(streaming=True, push_notifications=False),
        default_input_modes=["text/plain"], default_output_modes=["application/json", "text/markdown"],
        skills=[AgentSkill(id=skill_id, name=name, description=description, tags=tags)])


async def _start(ctx: RequestContext, queue) -> TaskUpdater:
    task = ctx.current_task or new_task_from_user_message(ctx.message)
    if not ctx.current_task:
        await queue.enqueue_event(task)
    updater = TaskUpdater(queue, task.id, task.context_id)
    await updater.start_work()
    return updater


class ExpertExecutor(AgentExecutor):
    """Deterministic expert: answers only with claims from its source-bound knowledge pack."""

    def __init__(self, expert: Expert) -> None:
        self.expert = expert

    async def execute(self, context: RequestContext, event_queue) -> None:
        updater = await _start(context, event_queue)
        query = context.get_user_input()
        claims = select_claims(self.expert, query)
        payload = {"expert": self.expert.key, "name": self.expert.name, "query": query, "claims": claims}
        lines = [f"- [{c['id']}] {c['text']} (Quelle: {c['source']}; Status: {c['status']}; Evidenz: {c['evidence']})" for c in claims]
        await updater.add_artifact([new_data_part(payload), new_text_part("\n".join(lines))], name=f"{self.expert.key}-answer")
        await updater.complete()

    async def cancel(self, context: RequestContext, event_queue) -> None:
        updater = TaskUpdater(event_queue, context.task_id, context.context_id)
        await updater.cancel()


async def ask_expert(url: str, key: str, query: str, context_id: str, ref_task: str) -> dict:
    """One A2A SendMessage to an expert; returns a trace row with the expert's data artifact."""
    row = {"expert": key, "url": url, "task_id": None, "context_id": None, "state": "UNREACHABLE", "claims": []}
    try:
        client = await create_client(url, ClientConfig(streaming=False))
        msg = Message(role=Role.ROLE_USER, parts=[Part(text=query)], message_id=str(uuid.uuid4()),
                      context_id=context_id, reference_task_ids=[ref_task])
        async for resp in client.send_message(SendMessageRequest(message=msg)):
            task = resp.task
            row.update(task_id=task.id, context_id=task.context_id, state=TaskState.Name(task.status.state))
            for art in task.artifacts:
                for part in art.parts:
                    if part.HasField("data"):
                        row["claims"] = MessageToDict(part.data).get("claims", [])
    except Exception as exc:  # network/protocol failure is reported, never hidden
        row["error"] = type(exc).__name__
    return row
