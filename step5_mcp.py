import asyncio
import os
import tempfile

from agent_framework.github import GitHubCopilotAgent


def auto_approve_permission(request: dict, context: dict) -> dict:
    return {"kind": "approved"}


SAMPLE_MODULE = '''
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
'''

SAMPLE_TEST = '''
import pytest
from sample_module import divide, flatten, word_count


def test_divide_basic():
    assert divide(10, 2) == 5.0


def test_flatten():
    assert flatten([1, [2, [3, 4]], 5]) == [1, 2, 3, 4, 5]


def test_word_count():
    assert word_count("hello world") == 2
    assert word_count("  spaces  ") == 2
'''


def setup_files() -> str:
    tmpdir = tempfile.mkdtemp(prefix="mcp_demo_")
    with open(os.path.join(tmpdir, "sample_module.py"), "w") as f:
        f.write(SAMPLE_MODULE)
    with open(os.path.join(tmpdir, "test_sample.py"), "w") as f:
        f.write(SAMPLE_TEST)
    return tmpdir


async def main():
    workdir = setup_files()

    agent = GitHubCopilotAgent(
        default_options={
            "instructions": (
                f"작업 디렉터리는 {workdir}입니다. "
                "수정 전 파일을 읽고, 변경 후 pytest를 실행하세요."
            ),
            "on_permission_request": auto_approve_permission,
        },
    )

    async with agent:
        session = agent.create_session()

        print("\n[1] 테스트 실행")
        print(await agent.run(
            f"cd {workdir} && pytest test_sample.py -v",
            session=session,
        ))

        print("\n[2] 버그 수정")
        print(await agent.run(
            "sample_module.py 버그를 수정하고 저장해줘.",
            session=session,
        ))

        print("\n[3] 테스트 재실행")
        print(await agent.run(
            "필요하면 테스트를 수정한 뒤 pytest를 다시 실행해줘.",
            session=session,
        ))


if __name__ == "__main__":
    asyncio.run(main())
