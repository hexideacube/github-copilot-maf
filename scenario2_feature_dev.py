import asyncio

from agent_framework.github import GitHubCopilotAgent
from demo_guard import section

TICKET = """
[JIRA-1042] 파일 업로드 API / FastAPI
- jpg, png, pdf, docx 최대 10MB
- /uploads 저장 후 URL 반환
- 인증된 사용자만 업로드
"""


async def run_scenario():
    agent = GitHubCopilotAgent(
        default_options={"instructions": "FastAPI 코드를 작성합니다."}
    )

    async with agent:
        session = agent.create_session()

        section("요구사항 분석")
        print(await agent.run(
            f"다음 티켓을 분석해줘. 엣지 케이스와 보안 이슈도 포함해줘:\n{TICKET}",
            session=session,
        ))

        section("API 설계")
        print(await agent.run(
            "라우트, 스키마, 상태 코드만 설계해줘. 구현은 하지 마.",
            session=session,
        ))

        section("구현")
        print(await agent.run(
            "파일 검증, 인증, 에러 처리를 포함해 업로드 API를 구현해줘.",
            session=session,
        ))

        section("테스트")
        print(await agent.run(
            "용량 초과, 미인증 요청 등 pytest 테스트를 작성해줘.",
            session=session,
        ))

        section("배포 체크리스트")
        print(await agent.run(
            "배포 전 확인할 체크리스트를 작성해줘.",
            session=session,
        ))


if __name__ == "__main__":
    asyncio.run(run_scenario())
