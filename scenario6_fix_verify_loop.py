from __future__ import annotations

import asyncio
import os
import tempfile

from agent_framework.github import GitHubCopilotAgent

from demo_workflow import auto_approve_permission, run_sequential_workflow

SAMPLE_MODULE = """
def divide(a, b):
    return a / b


def flatten(nested):
    result = []
    for item in nested:
        if isinstance(item, list):
            result.extend(flatten(item))
        else:
            result.append(item)
    return result


def word_count(text):
    words = text.split(" ")
    return len([w for w in words if w])
"""

SAMPLE_TEST = """
import pytest
from sample_module import divide, flatten, word_count


def test_divide_basic():
    assert divide(10, 2) == 5.0


def test_flatten():
    assert flatten([1, [2, [3, 4]], 5]) == [1, 2, 3, 4, 5]


def test_word_count():
    assert word_count("hello world") == 2
    assert word_count("  spaces  ") == 2
"""

AGENT_LABELS = {
    "implementer": "Implementer",
    "tester": "Tester",
    "reviewer": "Reviewer",
}


def _setup_workdir() -> str:
    workdir = tempfile.mkdtemp(prefix="fix_verify_")
    with open(os.path.join(workdir, "sample_module.py"), "w", encoding="utf-8") as f:
        f.write(SAMPLE_MODULE)
    with open(os.path.join(workdir, "test_sample.py"), "w", encoding="utf-8") as f:
        f.write(SAMPLE_TEST)
    print(f"작업 디렉터리: {workdir}\n")
    return workdir


def _build_agents(workdir: str) -> list[GitHubCopilotAgent]:
    permission_opts = {"on_permission_request": auto_approve_permission}
    base = (
        f"작업 디렉터리는 {workdir}입니다. "
        "파일을 읽고 수정한 뒤 pytest를 실행할 수 있습니다. 한국어로 답합니다."
    )

    return [
        GitHubCopilotAgent(
            name="implementer",
            default_options={
                "instructions": (
                    f"{base} sample_module.py의 버그를 찾아 수정하고 저장하세요. "
                    "divide(10,0), word_count 공백 처리 등을 확인하세요."
                ),
                **permission_opts,
            },
        ),
        GitHubCopilotAgent(
            name="tester",
            default_options={
                "instructions": (
                    f"{base} cd {workdir} && pytest test_sample.py -v 를 실행하고 "
                    "실패 원인을 요약하세요."
                ),
                **permission_opts,
            },
        ),
        GitHubCopilotAgent(
            name="reviewer",
            default_options={
                "instructions": (
                    f"{base} 수정·테스트 결과를 검토하고 "
                    "통과 여부, 남은 이슈, 후속 작업을 bullet 3~5개로 정리하세요."
                ),
            },
        ),
    ]


async def run_scenario():
    workdir = _setup_workdir()
    prompt = (
        f"{workdir}의 sample_module.py와 test_sample.py에 버그가 있습니다. "
        "수정 후 pytest로 검증하고 결과를 정리해주세요."
    )

    await run_sequential_workflow(
        _build_agents(workdir),
        prompt,
        labels=AGENT_LABELS,
        output_from="all",
    )


if __name__ == "__main__":
    asyncio.run(run_scenario())
