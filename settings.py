import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


def _require(key: str) -> str:
    value = os.environ.get(key, "").strip()
    if not value:
        raise EnvironmentError(f"환경 변수 없음: {key}")
    return value


def build_agent(instructions: str = "Python 개발자."):
    from azure.ai.inference import ChatCompletionsClient
    from azure.core.credentials import AzureKeyCredential
    from agent_framework.azure import AzureAIAgent

    endpoint = _require("AZURE_OPENAI_ENDPOINT").rstrip("/")
    api_key = _require("AZURE_OPENAI_API_KEY")
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

    client = ChatCompletionsClient(
        endpoint=f"{endpoint}/openai/deployments/{deployment}",
        credential=AzureKeyCredential(api_key),
    )

    return AzureAIAgent(
        client=client,
        default_options={"instructions": instructions},
    )


if __name__ == "__main__":
    try:
        build_agent()
        print("ok")
    except EnvironmentError as e:
        print(e)
