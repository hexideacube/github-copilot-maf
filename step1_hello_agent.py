import asyncio

from agent_framework.github import GitHubCopilotAgent


async def main():
    agent = GitHubCopilotAgent(
        default_options={"instructions": "짧게 답하는 Python 코드 리뷰어."}
    )

    async with agent:
        result = await agent.run("Python 리스트 컴프리헨션이란 무엇인가요?")
        print(result)


if __name__ == "__main__":
    asyncio.run(main())
