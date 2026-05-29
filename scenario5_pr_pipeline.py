from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

from agent_framework.github import GitHubCopilotAgent

from demo_workflow import run_sequential_workflow

PR_CODE = """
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
"""

AGENT_LABELS = {
    "triage": "Triage",
    "security": "Security",
    "fix": "Fix",
    "review": "Review",
}


def _load_change_input() -> tuple[str, str]:
    """config/scenario1.env 또는 샘플 코드에서 리뷰 입력 로드."""
    try:
        from config.loader import Scenario1Config

        cfg = Scenario1Config.load()
        repo = cfg.github_repo.strip()
        pr = cfg.pr_number.strip()
        if repo and repo != "your-org/your-repo" and pr:
            result = subprocess.run(
                ["gh", "pr", "diff", pr, "--repo", repo],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            if result.returncode == 0 and result.stdout.strip():
                print(f"입력: GitHub PR #{pr} ({repo})\n")
                return "GitHub PR diff", result.stdout
            print(f"gh pr diff 실패, 샘플 코드 사용: {result.stderr.strip()}\n")
    except Exception as exc:
        print(f"PR 로드 생략, 샘플 코드 사용: {exc}\n")

    print("입력: 내장 샘플 PR 코드\n")
    return "샘플 PR 코드", PR_CODE


def _save_output(text: str) -> None:
    try:
        from config.loader import Scenario1Config

        cfg = Scenario1Config.load()
        if not cfg.output_file:
            return
        path = Path(cfg.output_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"\n결과 저장: {path}")
    except Exception:
        pass


def _build_agents() -> list[GitHubCopilotAgent]:
    return [
        GitHubCopilotAgent(
            name="triage",
            default_options={
                "instructions": (
                    "PR diff를 보고 변경 범위와 리뷰 우선순위를 bullet로 정리합니다."
                ),
            },
        ),
        GitHubCopilotAgent(
            name="security",
            default_options={
                "instructions": (
                    "OWASP 관점에서 취약점을 심각도별로 나열합니다."
                ),
            },
        ),
        GitHubCopilotAgent(
            name="fix",
            default_options={
                "instructions": (
                    "bcrypt, 파라미터 바인딩, 에러 처리를 포함한 수정 코드를 제시합니다."
                ),
            },
        ),
        GitHubCopilotAgent(
            name="review",
            default_options={
                "instructions": (
                    "이전 분석을 바탕으로 Markdown PR 코멘트를 작성합니다."
                ),
            },
        ),
    ]


async def run_scenario():
    source_label, change_text = _load_change_input()
    prompt = (
        f"다음 {source_label}를 리뷰 파이프라인에 전달합니다.\n\n"
        f"```\n{change_text.strip()}\n```"
    )

    result = await run_sequential_workflow(
        _build_agents(),
        prompt,
        labels=AGENT_LABELS,
        output_from="all",
    )

    if result is not None and hasattr(result, "get_outputs"):
        outputs = result.get_outputs()
        if outputs:
            last = outputs[-1]
            text = last.text if hasattr(last, "text") else str(last)
            _save_output(text)


if __name__ == "__main__":
    asyncio.run(run_scenario())
