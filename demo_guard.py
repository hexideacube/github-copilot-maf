
async def check_connection() -> bool:
    try:
        from agent_framework.github import GitHubCopilotAgent

        agent = GitHubCopilotAgent(default_options={"instructions": "ok"})
        async with agent:
            await agent.run("ping")
        return True
    except Exception as e:
        print(f"Copilot 연결 실패: {e}")
        return False


def section(title: str) -> None:
    print(f"\n[{title}]\n")
