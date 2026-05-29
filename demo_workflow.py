from __future__ import annotations

import contextlib
from collections.abc import Sequence

from agent_framework import AgentResponse, AgentResponseUpdate
from agent_framework._workflows._events import WorkflowEvent
from agent_framework.github import GitHubCopilotAgent
from agent_framework.orchestrations import SequentialBuilder

from demo_guard import section


def auto_approve_permission(request: dict, context: dict) -> dict:
    return {"kind": "approved"}


def _event_text(data: object) -> str:
    if isinstance(data, (AgentResponse, AgentResponseUpdate)):
        return data.text or ""
    return str(data)


def _agent_label(executor_id: str | None, labels: dict[str, str]) -> str:
    if not executor_id:
        return "에이전트"
    return labels.get(executor_id, executor_id)


def print_workflow_event(
    event: WorkflowEvent,
    labels: dict[str, str] | None = None,
) -> None:
    if event.type not in ("output", "intermediate"):
        return

    labels = labels or {}
    label = _agent_label(event.executor_id, labels)
    section(label)
    print(_event_text(event.data))


async def _enter_agents(agents: Sequence[object], stack: contextlib.AsyncExitStack) -> None:
    for agent in agents:
        if hasattr(agent, "__aenter__"):
            await stack.enter_async_context(agent)


async def run_sequential_workflow(
    agents: Sequence[object],
    prompt: str,
    *,
    labels: dict[str, str] | None = None,
    output_from: str | list | None = "all",
    stream: bool = False,
) -> object | None:
    workflow = SequentialBuilder(
        participants=list(agents),
        output_from=output_from,
    ).build()

    labels = labels or {}

    async with contextlib.AsyncExitStack() as stack:
        await _enter_agents(agents, stack)

        if stream:
            stream_result = workflow.run(prompt, stream=True)
            async for event in stream_result:
                print_workflow_event(event, labels)
            return await stream_result.get_final_response()

        result = await workflow.run(prompt)
        for event in result:
            print_workflow_event(event, labels)
        return result
