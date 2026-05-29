import asyncio
import time
from typing import Annotated

from pydantic import Field
from agent_framework.github import GitHubCopilotAgent


def get_code_metrics(code: Annotated[str, Field(description="소스 코드")]) -> str:
    """줄 수, 함수 수, 클래스 수 반환."""
    import ast

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return "문법 오류"

    lines = len(code.strip().splitlines())
    functions = sum(1 for n in ast.walk(tree) if isinstance(n, ast.FunctionDef))
    classes = sum(1 for n in ast.walk(tree) if isinstance(n, ast.ClassDef))
    return f"줄 {lines}, 함수 {functions}, 클래스 {classes}"


REVIEW_TARGET = """
class DataProcessor:
    def __init__(self):
        self.data = []
        self.processed = False

    def load(self, filepath):
        with open(filepath) as f:
            for line in f:
                self.data.append(line.strip())

    def process(self):
        result = []
        for item in self.data:
            if item:
                result.append(item.upper())
        self.data = result
        self.processed = True
        return self.data

    def save(self, filepath):
        if not self.processed:
            raise RuntimeError("call process() first")
        with open(filepath, "w") as f:
            f.write("\\n".join(self.data))
"""


async def main():
    agent = GitHubCopilotAgent(
        default_options={
            "instructions": "개요, 이슈, 개선 제안 순으로 리뷰합니다."
        },
        tools=[get_code_metrics],
    )

    async with agent:
        print("응답: ", end="", flush=True)
        start = time.time()
        chunks = 0

        # stream=True 로 토큰 단위 출력
        async for chunk in agent.run(
            "get_code_metrics로 측정 후 다음 클래스를 리뷰해줘:\n\n" + REVIEW_TARGET,
            stream=True,
        ):
            if chunk.text:
                print(chunk.text, end="", flush=True)
                chunks += 1

        print(f"\n({time.time() - start:.1f}s, {chunks} chunks)")


if __name__ == "__main__":
    asyncio.run(main())
