import asyncio
import ast
import os
from typing import Annotated

from pydantic import Field
from agent_framework.github import GitHubCopilotAgent


def analyze_code(
    code: Annotated[str, Field(description="분석할 Python 코드")],
) -> str:
    """코드 정적 분석."""
    issues = []

    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"문법 오류: {e}"

    # 함수 길이 검사
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            length = node.end_lineno - node.lineno
            if length > 30:
                issues.append(f"{node.name} 함수가 {length}줄입니다")

    # bare except 검사
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append("빈 except 사용")

    lines = len(code.strip().splitlines())
    if issues:
        return f"{lines}줄\n이슈:\n" + "\n".join(f"- {i}" for i in issues)
    return f"{lines}줄, 이슈 없음"


def read_file(path: Annotated[str, Field(description="파일 경로")]) -> str:
    """파일 읽기."""
    if not os.path.exists(path):
        return f"파일 없음: {path}"
    with open(path, encoding="utf-8") as f:
        return f.read()


# 분석 대상 샘플 코드
SAMPLE_CODE = """
import requests

MAX_RETRIES = 3
BASE_URL = "https://api.example.com"

def fetch_user_data(user_id, token, timeout, retry_count, verbose, cache):
    try:
        resp = requests.get(f"{BASE_URL}/users/{user_id}", timeout=timeout)
        return resp.json()
    except:
        return None
"""


async def main():
    agent = GitHubCopilotAgent(
        default_options={"instructions": "Python 코드를 분석합니다."},
        tools=[analyze_code, read_file],
    )

    async with agent:
        result = await agent.run(
            "analyze_code로 다음 코드를 분석하고 개선점을 알려줘:\n\n"
            f"{SAMPLE_CODE}"
        )
        print(result)


if __name__ == "__main__":
    asyncio.run(main())
