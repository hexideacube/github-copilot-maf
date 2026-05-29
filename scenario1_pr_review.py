import asyncio

from agent_framework.github import GitHubCopilotAgent
from demo_guard import section

PR_CODE = '''
import hashlib, sqlite3
DB_PATH = "users.db"

def create_user(username, password):
    hashed = hashlib.md5(password.encode()).hexdigest()
    conn = sqlite3.connect(DB_PATH)
    conn.cursor().execute(
        f"INSERT INTO users VALUES ('{username}', '{hashed}')")
    conn.commit(); conn.close()

def authenticate(username, password):
    hashed = hashlib.md5(password.encode()).hexdigest()
    conn = sqlite3.connect(DB_PATH)
    result = conn.cursor().execute(
        f"SELECT * FROM users WHERE username='{username}' AND password='{hashed}'"
    ).fetchone()
    conn.close()
    return result

def get_all_users():
    conn = sqlite3.connect(DB_PATH)
    result = conn.cursor().execute("SELECT * FROM users").fetchall()
    conn.close()
    return result
'''


async def run_scenario():
    agent = GitHubCopilotAgent(
        default_options={"instructions": "보안 중심 Python 코드 리뷰어입니다."}
    )

    async with agent:
        session = agent.create_session()

        section("코드 리뷰")
        print(await agent.run(
            f"다음 PR 코드를 리뷰해줘. 보안 이슈와 버그를 목록으로 정리해줘:\n\n```python\n{PR_CODE}\n```",
            session=session,
        ))

        section("수정")
        print(await agent.run(
            "bcrypt, 파라미터 바인딩, 에러 처리를 포함해 다시 작성해줘.",
            session=session,
        ))

        section("테스트")
        print(await agent.run(
            "수정된 코드의 pytest 테스트를 작성해줘.",
            session=session,
        ))

        section("리뷰 코멘트")
        print(await agent.run(
            "GitHub PR 리뷰 코멘트를 Markdown으로 작성해줘.",
            session=session,
        ))


if __name__ == "__main__":
    asyncio.run(run_scenario())
