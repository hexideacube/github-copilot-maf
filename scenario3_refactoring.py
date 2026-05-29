import asyncio

from agent_framework.github import GitHubCopilotAgent
from demo_guard import section

# 구식 스타일 레거시 코드
LEGACY = '''
import csv, json, os
DATA = []; ERRORS = []; PROCESSED = 0; TOTAL = 0
OUTPUT_DIR = "/tmp/output"

def load_data(filename):
    global DATA, TOTAL
    f = open(filename, "r")
    DATA = list(csv.reader(f)); f.close(); TOTAL = len(DATA)

def validate_row(row):
    if len(row) < 5: return False
    if row[0] == "" or row[0] == None: return False
    try: int(row[2])
    except: return False
    return True

def validate_user_row(row):
    if len(row) < 5: return False
    if row[0] == "" or row[0] == None: return False
    try: int(row[2])
    except: return False
    if not "@" in row[4]: return False
    return True

def process_all():
    global PROCESSED, ERRORS
    for i in range(len(DATA)):
        row = DATA[i]
        if validate_row(row):
            try:
                result = {"id": int(row[0]), "name": row[1].strip()}
                f = open(OUTPUT_DIR + "/" + str(result["id"]) + ".json", "w")
                json.dump(result, f); f.close()
                PROCESSED = PROCESSED + 1
            except Exception as e:
                ERRORS.append(str(e))
'''


async def run_scenario():
    agent = GitHubCopilotAgent(
        default_options={"instructions": "레거시 Python 코드를 현대화합니다."}
    )

    async with agent:
        session = agent.create_session()

        section("진단")
        print(await agent.run(
            f"다음 코드의 문제를 심각도별로 분류해줘:\n\n```python\n{LEGACY}\n```",
            session=session,
        ))

        section("계획")
        print(await agent.run(
            "리팩토링 단계를 순서대로 정리해줘.",
            session=session,
        ))

        section("리팩토링")
        print(await agent.run(
            "타입 힌트, pathlib을 쓰고 전역 변수 없이 다시 작성해줘.",
            session=session,
        ))

        section("전후 비교")
        print(await agent.run(
            "변경 전후를 짧은 Markdown 표로 요약해줘.",
            session=session,
        ))


if __name__ == "__main__":
    asyncio.run(run_scenario())
