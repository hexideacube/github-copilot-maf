import asyncio

from agent_framework.github import GitHubCopilotAgent
from demo_guard import section

# 취약점이 포함된 Flask API
VULN_API = '''
from flask import Flask, request, jsonify, render_template_string
import sqlite3, subprocess, pickle, base64

app = Flask(__name__)
SECRET_KEY = "hardcoded_secret_12345"
DEBUG = True

@app.route("/user")
def get_user():
    name = request.args.get("name")
    db = sqlite3.connect("prod.db")
    return jsonify(
        db.execute(f"SELECT * FROM users WHERE name='{name}'").fetchone()
    )

@app.route("/search")
def search():
    q = request.args.get("q")
    return render_template_string(f"<h1>{q}</h1>")

@app.route("/exec")
def run_cmd():
    cmd = request.args.get("cmd")
    return subprocess.check_output(cmd, shell=True)

@app.route("/load")
def load():
    data = request.args.get("data")
    return str(pickle.loads(base64.b64decode(data)))

@app.route("/file")
def read_file():
    return open(request.args.get("path")).read()

@app.route("/admin")
def admin():
    db = sqlite3.connect("prod.db")
    return jsonify(db.execute("SELECT * FROM users").fetchall())
'''


async def run_scenario():
    agent = GitHubCopilotAgent(
        default_options={"instructions": "OWASP 기준으로 웹 API를 감사합니다."}
    )

    async with agent:
        session = agent.create_session()

        section("취약점 스캔")
        print(await agent.run(
            f"다음 Flask 앱을 감사해줘. OWASP Top 10에 매핑해줘:\n\n```python\n{VULN_API}\n```",
            session=session,
        ))

        section("공격 예시")
        print(await agent.run(
            "가장 심각한 3개 취약점의 curl 예시를 보여줘.",
            session=session,
        ))

        section("패치")
        print(await agent.run(
            "취약점을 수정한 코드를 작성하고, 각 수정에 짧은 주석을 달아줘.",
            session=session,
        ))

        section("보안 테스트")
        print(await agent.run(
            "패치된 API의 pytest 보안 테스트를 작성해줘.",
            session=session,
        ))


if __name__ == "__main__":
    asyncio.run(run_scenario())
