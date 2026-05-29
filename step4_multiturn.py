import asyncio

from agent_framework.github import GitHubCopilotAgent


# 의도적으로 버그가 있는 코드
BUGGY_CODE = '''
def calculate_average(numbers):
    total = 0
    for n in numbers:
        total += n
    return total / len(numbers)


def find_duplicates(items):
    seen = []
    duplicates = []
    for item in items:
        if item in seen:
            duplicates.append(item)
        seen.append(item)
    return duplicates


def parse_config(config_str):
    result = {}
    for line in config_str.split("\\n"):
        key, value = line.split("=")
        result[key.strip()] = value.strip()
    return result
'''


async def main():
    agent = GitHubCopilotAgent(
        default_options={
            "instructions": "코드를 리뷰하고 수정하며 테스트를 작성합니다."
        }
    )

    async with agent:
        session = agent.create_session()

        print("1. 버그")
        print(await agent.run(
            f"다음 코드의 버그를 찾아줘:\n\n```python\n{BUGGY_CODE}\n```",
            session=session,
        ))

        print("\n2. 수정")
        print(await agent.run(
            "버그를 수정한 코드를 작성하고, 수정 이유를 짧게 주석으로 달아줘.",
            session=session,
        ))

        print("\n3. 테스트")
        print(await agent.run(
            "정상·엣지 케이스를 포함한 pytest 테스트를 작성해줘.",
            session=session,
        ))


if __name__ == "__main__":
    asyncio.run(main())
