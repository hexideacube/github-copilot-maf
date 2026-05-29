"""
config/loader.py — 시나리오별 설정 로더
.env.example → .env 복사 후 값을 채우면 자동으로 반영됩니다.
"""

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

# python-dotenv 없이 동작하는 .env 파서

def _load_env_file(path: Path) -> dict:
    """간단한 .env 파일 파서"""
    result = {}
    if not path.exists():
        return result
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        # 따옴표 제거
        if value.startswith('"') and value.endswith('"'):
            value = value[1:-1]
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1]
        result[key] = value
    return result


def _get(env: dict, key: str, default: str = "") -> str:
    """환경 변수 → .env 파일 순서로 값을 가져옴"""
    return os.environ.get(key) or env.get(key) or default


def _bool(val: str) -> bool:
    return val.strip().lower() in ("true", "1", "yes")


CONFIG_DIR = Path(__file__).parent


# 공통 설정

@dataclass
class CommonConfig:
    github_token:    str  = ""
    copilot_model:   str  = "gpt-4o"
    agent_timeout:   int  = 60
    agent_stream:    bool = True
    agent_language:  str  = "ko"
    demo_color:      bool = True
    demo_stream_delay: float = 0.0
    demo_stage_pause:  float = 1.0

    @classmethod
    def load(cls) -> "CommonConfig":
        # 공통 .env 로드 (scenarios/ 루트)
        base = _load_env_file(CONFIG_DIR.parent / ".env")
        base.update(_load_env_file(CONFIG_DIR / ".env.example"))  # 기본값 참조
        return cls(
            github_token      = _get(base, "GITHUB_TOKEN"),
            copilot_model     = _get(base, "COPILOT_MODEL", "gpt-4o"),
            agent_timeout     = int(_get(base, "AGENT_TIMEOUT", "60")),
            agent_stream      = _bool(_get(base, "AGENT_STREAM", "true")),
            agent_language    = _get(base, "AGENT_LANGUAGE", "ko"),
            demo_color        = _bool(_get(base, "DEMO_COLOR", "true")),
            demo_stream_delay = float(_get(base, "DEMO_STREAM_DELAY", "0")),
            demo_stage_pause  = float(_get(base, "DEMO_STAGE_PAUSE", "1")),
        )


# 시나리오 1: PR 코드리뷰

@dataclass
class Scenario1Config:
    github_repo:        str  = ""
    pr_number:          str  = ""
    instructions:       str  = "당신은 시니어 보안 엔지니어이자 Python 코드리뷰 전문가입니다."
    review_focus:       list = field(default_factory=lambda: ["security", "performance"])
    review_language:    str  = "ko"
    comment_style:      str  = "formal"
    severity_threshold: str  = "medium"
    output_file:        str  = "./output/pr_review_result.md"
    stream_review:      bool = False
    stream_fix:         bool = True
    stream_test:        bool = False

    @classmethod
    def load(cls) -> "Scenario1Config":
        env = _load_env_file(CONFIG_DIR / "scenario1.env")
        focus_raw = _get(env, "S1_REVIEW_FOCUS", "security,performance")
        return cls(
            github_repo        = _get(env, "GITHUB_REPO"),
            pr_number          = _get(env, "PR_NUMBER"),
            instructions       = _get(env, "S1_INSTRUCTIONS",
                                       "당신은 시니어 보안 엔지니어이자 Python 코드리뷰 전문가입니다. "
                                       "보안 취약점에 특히 주의하고, 실행 가능한 개선안을 제시합니다. "
                                       "모든 답변은 한국어로 해주세요."),
            review_focus       = [x.strip() for x in focus_raw.split(",")],
            review_language    = _get(env, "S1_REVIEW_LANGUAGE", "ko"),
            comment_style      = _get(env, "S1_COMMENT_STYLE", "formal"),
            severity_threshold = _get(env, "S1_SEVERITY_THRESHOLD", "medium"),
            output_file        = _get(env, "S1_OUTPUT_FILE", "./output/pr_review_result.md"),
            stream_review      = _bool(_get(env, "S1_STREAM_REVIEW", "false")),
            stream_fix         = _bool(_get(env, "S1_STREAM_FIX", "true")),
            stream_test        = _bool(_get(env, "S1_STREAM_TEST", "false")),
        )


# 시나리오 2: 기능 개발

@dataclass
class Scenario2Config:
    jira_ticket_id:   str  = "JIRA-1042"
    jira_url:         str  = ""
    jira_api_token:   str  = ""
    jira_email:       str  = ""
    use_real_jira:    bool = False
    instructions:     str  = "당신은 FastAPI 전문 시니어 개발자입니다."
    framework:        str  = "fastapi"
    python_version:   str  = "3.12"
    test_framework:   str  = "pytest"
    type_hints:       bool = True
    docstring_style:  str  = "google"
    async_code:       bool = True
    output_dir:       str  = "./output/feature_dev"
    stream_design:    bool = False
    stream_code:      bool = True
    stream_test:      bool = False

    @classmethod
    def load(cls) -> "Scenario2Config":
        env = _load_env_file(CONFIG_DIR / "scenario2.env")
        return cls(
            jira_ticket_id  = _get(env, "JIRA_TICKET_ID", "JIRA-1042"),
            jira_url        = _get(env, "JIRA_URL"),
            jira_api_token  = _get(env, "JIRA_API_TOKEN"),
            jira_email      = _get(env, "JIRA_EMAIL"),
            use_real_jira   = _bool(_get(env, "USE_REAL_JIRA", "false")),
            instructions    = _get(env, "S2_INSTRUCTIONS",
                                   "당신은 FastAPI 전문 시니어 개발자입니다. "
                                   "요구사항을 분석하고 프로덕션 수준의 코드를 작성합니다. "
                                   "모든 답변은 한국어로 해주세요."),
            framework       = _get(env, "S2_FRAMEWORK", "fastapi"),
            python_version  = _get(env, "S2_PYTHON_VERSION", "3.12"),
            test_framework  = _get(env, "S2_TEST_FRAMEWORK", "pytest"),
            type_hints      = _bool(_get(env, "S2_TYPE_HINTS", "true")),
            docstring_style = _get(env, "S2_DOCSTRING_STYLE", "google"),
            async_code      = _bool(_get(env, "S2_ASYNC", "true")),
            output_dir      = _get(env, "S2_OUTPUT_DIR", "./output/feature_dev"),
            stream_design   = _bool(_get(env, "S2_STREAM_DESIGN", "false")),
            stream_code     = _bool(_get(env, "S2_STREAM_CODE", "true")),
            stream_test     = _bool(_get(env, "S2_STREAM_TEST", "false")),
        )


# 시나리오 3: 리팩토링

@dataclass
class Scenario3Config:
    target_file:            str  = ""
    source_python_version:  str  = "2"
    target_python_version:  str  = "3.12"
    instructions:           str  = "당신은 Python 3 현대화 전문가입니다."
    apply_type_hints:       bool = True
    apply_dataclass:        bool = True
    apply_pathlib:          bool = True
    apply_context_manager:  bool = True
    apply_remove_globals:   bool = True
    apply_dry:              bool = True
    apply_exception_handling: bool = True
    output_file:            str  = "./output/refactored_code.py"
    report_file:            str  = "./output/refactoring_report.md"
    stream_diagnosis:       bool = False
    stream_code:            bool = True
    stream_comparison:      bool = False

    @classmethod
    def load(cls) -> "Scenario3Config":
        env = _load_env_file(CONFIG_DIR / "scenario3.env")

        # 적용할 리팩토링 항목 목록 생성
        items = []
        mapping = {
            "S3_APPLY_TYPE_HINTS":         "타입 힌트 추가",
            "S3_APPLY_DATACLASS":          "dataclass 적용",
            "S3_APPLY_PATHLIB":            "pathlib.Path 적용",
            "S3_APPLY_CONTEXT_MANAGER":    "with 문 컨텍스트 매니저",
            "S3_APPLY_REMOVE_GLOBALS":     "전역 변수 제거",
            "S3_APPLY_DRY":               "중복 코드 통합 (DRY)",
            "S3_APPLY_EXCEPTION_HANDLING": "예외 처리 구체화",
        }
        for key, label in mapping.items():
            if _bool(_get(env, key, "true")):
                items.append(label)

        return cls(
            target_file            = _get(env, "S3_TARGET_FILE"),
            source_python_version  = _get(env, "S3_SOURCE_PYTHON_VERSION", "2"),
            target_python_version  = _get(env, "S3_TARGET_PYTHON_VERSION", "3.12"),
            instructions           = _get(env, "S3_INSTRUCTIONS",
                                          "당신은 Python 3 현대화 전문가입니다. "
                                          "레거시 코드를 현대적 Python 3 코드로 변환합니다. "
                                          "모든 답변은 한국어로 해주세요."),
            apply_type_hints       = _bool(_get(env, "S3_APPLY_TYPE_HINTS", "true")),
            apply_dataclass        = _bool(_get(env, "S3_APPLY_DATACLASS", "true")),
            apply_pathlib          = _bool(_get(env, "S3_APPLY_PATHLIB", "true")),
            apply_context_manager  = _bool(_get(env, "S3_APPLY_CONTEXT_MANAGER", "true")),
            apply_remove_globals   = _bool(_get(env, "S3_APPLY_REMOVE_GLOBALS", "true")),
            apply_dry              = _bool(_get(env, "S3_APPLY_DRY", "true")),
            apply_exception_handling = _bool(_get(env, "S3_APPLY_EXCEPTION_HANDLING", "true")),
            output_file            = _get(env, "S3_OUTPUT_FILE", "./output/refactored_code.py"),
            report_file            = _get(env, "S3_REPORT_FILE", "./output/refactoring_report.md"),
            stream_diagnosis       = _bool(_get(env, "S3_STREAM_DIAGNOSIS", "false")),
            stream_code            = _bool(_get(env, "S3_STREAM_CODE", "true")),
            stream_comparison      = _bool(_get(env, "S3_STREAM_COMPARISON", "false")),
        )


# 시나리오 4: 보안 스캔

@dataclass
class Scenario4Config:
    target_file:       str  = ""
    framework:         str  = "flask"
    instructions:      str  = "당신은 OWASP Top 10 전문 보안 엔지니어입니다."
    owasp_scope:       str  = "all"
    min_severity:      str  = "medium"
    generate_poc:      bool = True
    report_audience:   str  = "both"
    include_cvss:      bool = True
    patch_output:      str  = "./output/patched_code.py"
    report_output:     str  = "./output/security_report.md"
    test_output:       str  = "./output/security_tests.py"
    stream_scan:       bool = False
    stream_patch:      bool = True
    stream_report:     bool = False

    @classmethod
    def load(cls) -> "Scenario4Config":
        env = _load_env_file(CONFIG_DIR / "scenario4.env")
        return cls(
            target_file     = _get(env, "S4_TARGET_FILE"),
            framework       = _get(env, "S4_FRAMEWORK", "flask"),
            instructions    = _get(env, "S4_INSTRUCTIONS",
                                   "당신은 OWASP Top 10, CVE 전문 보안 엔지니어입니다. "
                                   "취약점을 탐지하고 즉시 실행 가능한 패치를 제공합니다. "
                                   "모든 답변은 한국어로 해주세요."),
            owasp_scope     = _get(env, "S4_OWASP_SCOPE", "all"),
            min_severity    = _get(env, "S4_MIN_SEVERITY", "medium"),
            generate_poc    = _bool(_get(env, "S4_GENERATE_POC", "true")),
            report_audience = _get(env, "S4_REPORT_AUDIENCE", "both"),
            include_cvss    = _bool(_get(env, "S4_INCLUDE_CVSS", "true")),
            patch_output    = _get(env, "S4_PATCH_OUTPUT", "./output/patched_code.py"),
            report_output   = _get(env, "S4_REPORT_OUTPUT", "./output/security_report.md"),
            test_output     = _get(env, "S4_TEST_OUTPUT", "./output/security_tests.py"),
            stream_scan     = _bool(_get(env, "S4_STREAM_SCAN", "false")),
            stream_patch    = _bool(_get(env, "S4_STREAM_PATCH", "true")),
            stream_report   = _bool(_get(env, "S4_STREAM_REPORT", "false")),
        )


# 유틸리티

def load_all():
    """모든 설정을 한 번에 로드해서 반환"""
    return {
        "common": CommonConfig.load(),
        "s1": Scenario1Config.load(),
        "s2": Scenario2Config.load(),
        "s3": Scenario3Config.load(),
        "s4": Scenario4Config.load(),
    }


def print_config_summary():
    """현재 설정 상태를 터미널에 출력 (민감 정보 마스킹)"""
    cfg = load_all()
    common = cfg["common"]

    GRAY = "\033[90m"; GREEN = "\033[32m"; YELLOW = "\033[33m"
    BOLD = "\033[1m"; RESET = "\033[0m"

    def mask(val: str) -> str:
        if not val:
            return f"{YELLOW}(미설정){RESET}"
        if len(val) > 8:
            return f"{GREEN}{val[:4]}{'*' * (len(val)-8)}{val[-4:]}{RESET}"
        return f"{GREEN}{'*' * len(val)}{RESET}"

    print(f"\n{BOLD}현재 설정 상태{RESET}")
    print(f"{GRAY}{'─' * 40}{RESET}")
    print(f"  모델:       {GREEN}{common.copilot_model}{RESET}")
    print(f"  타임아웃:    {GREEN}{common.agent_timeout}초{RESET}")
    print(f"  스트리밍:   {GREEN}{common.agent_stream}{RESET}")
    print(f"  GitHub 토큰: {mask(common.github_token)}")
    print(f"{GRAY}{'─' * 40}{RESET}\n")


if __name__ == "__main__":
    print_config_summary()
