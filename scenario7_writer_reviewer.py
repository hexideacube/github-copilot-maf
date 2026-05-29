from __future__ import annotations

import asyncio
import os

from agent_framework.github import GitHubCopilotAgent

from demo_workflow import run_sequential_workflow

AGENT_LABELS = {
    "writer": "Writer",
    "reviewer": "Reviewer",
}

TASK = (
    "FastAPI 파일 업로드 API(/upload)를 설계해줘. "
    "jpg/png/pdf/docx, 최대 10MB, 인증 필수, /uploads 저장 후 URL 반환."
)


def _azure_configured() -> bool:
    return bool(
        os.environ.get("AZURE_OPENAI_ENDPOINT", "").strip()
        and os.environ.get("AZURE_OPENAI_API_KEY", "").strip()
    )


def _build_writer():
    instructions = "FastAPI API 설계 초안을 작성합니다."

    if _azure_configured():
        try:
            from settings import build_agent

            return build_agent(instructions)
        except Exception as exc:
            print(f"Azure 사용 불가, Copilot 사용: {exc}")

    return GitHubCopilotAgent(
        name="writer",
        default_options={"instructions": instructions},
    )


def _build_reviewer() -> GitHubCopilotAgent:
    return GitHubCopilotAgent(
        name="reviewer",
        default_options={
            "instructions": "Writer 출력을 보안·테스트 관점에서 짧게 검토합니다.",
        },
    )


async def run_scenario():
    agents = [_build_writer(), _build_reviewer()]
    await run_sequential_workflow(
        agents,
        TASK,
        labels=AGENT_LABELS,
        output_from="all",
    )


if __name__ == "__main__":
    asyncio.run(run_scenario())
