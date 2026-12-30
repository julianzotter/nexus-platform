"""MATERIAL-BOSS: routes a user question via the signal matrix, delegates A2A tasks, aggregates answers."""
from __future__ import annotations

import asyncio

from a2a.helpers.proto_helpers import new_data_part, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.tasks import TaskUpdater
from a2a.types import TaskState

from .agents import FACT_STATUSES, _start, ask_expert
from .knowledge import Expert, route

HEADER = "## Antwort des MATERIAL-BOSS"
NOTE = ("_Deterministisch und quellengebunden: Aussagen stammen ausschließlich aus den Wissenspaketen der "
        "MoE-Experten (NO_SOURCE_NO_CLAIM). Punkte mit Status TO_VERIFY/USER_PROVIDED sind offene Prüfungen, keine Fakten._")


def compose(query: str, routing: list[dict], trace: list[dict]) -> str:
    """Markdown answer: one section per discipline, open checks, sources and the A2A trace."""
    out = [HEADER, "", f"**Frage:** {query}", "", NOTE, ""]
    open_points, sources = [], set()
    for row in trace:
        out.append(f"### {row['expert']}-Experte")
        if row["state"] != "TASK_STATE_COMPLETED":
            out += [f"- [BLK] Keine Antwort (A2A-Status {row['state']}). Diese Disziplin ist eine Lücke.", ""]
            continue
        for c in row["claims"]:
            sources.add(c["source"])
            line = f"- [{c['id']}] {c['text']} — Quelle: {c['source']} · Evidenz {c.get('evidence', 'HYP')}"
            if c["status"] in FACT_STATUSES:
                out.append(line)
            else:
                open_points.append(f"{line} ({c['status']}, {row['expert']})")
        out.append("")
    out += ["### Offene Punkte / zu prüfen", *(open_points or ["- keine"]), "", "### Quellen",
            *[f"- {s}" for s in sorted(sources)], "", "### A2A-Trace", "",
            "| Experte | Signale | Task | Status |", "|---|---|---|---|"]
    sig = {r["expert"]: ", ".join(r["signals"]) or (r["rule"] or "") for r in routing}
    out += [f"| {t['expert']} | {sig.get(t['expert'], '')} | `{t['task_id']}` | {t['state']} |" for t in trace]
    return "\n".join(out) + "\n"


class BossExecutor(AgentExecutor):
    """Orchestrator agent; experts are reached only through A2A (their Agent Card URLs)."""

    def __init__(self, experts: dict[str, Expert], expert_urls: dict[str, str]) -> None:
        self.experts, self.urls = experts, expert_urls

    async def execute(self, context: RequestContext, event_queue) -> None:
        updater: TaskUpdater = await _start(context, event_queue)
        query = context.get_user_input()
        routing = route(query, self.experts)
        if not routing:
            await updater.add_artifact([new_text_part(f"{HEADER}\n\nKein zuständiger Experte gefunden.")], name="boss-answer")
            await updater.requires_input(updater.new_agent_message([new_text_part("Bitte Material oder Bauteil nennen.")]))
            return
        keys = [r["expert"] for r in routing]
        await updater.update_status(TaskState.TASK_STATE_WORKING, updater.new_agent_message(
            [new_text_part("Experten angefragt: " + ", ".join(keys))]))
        calls = [ask_expert(self.urls[k], k, query, updater.context_id, updater.task_id) for k in keys]
        done: dict[str, dict] = {}
        for fut in asyncio.as_completed(calls):  # stream one progress event per finished expert
            row = await fut
            done[row["expert"]] = row
            await updater.update_status(TaskState.TASK_STATE_WORKING, updater.new_agent_message(
                [new_text_part(f"{row['expert']}: {row['state']} ({len(done)}/{len(keys)})")]))
        trace = [done[k] for k in keys]
        markdown = compose(query, routing, trace)
        data = {"query": query, "routing": routing, "trace": trace}
        await updater.add_artifact([new_text_part(markdown), new_data_part(data)], name="boss-answer")
        await updater.complete()

    async def cancel(self, context: RequestContext, event_queue) -> None:
        await TaskUpdater(event_queue, context.task_id, context.context_id).cancel()
