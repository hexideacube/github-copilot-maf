# agent-framework-github-copilot 예제

GitHub Copilot과 Microsoft Agent Framework(MAF) 연동 샘플.

## 설치

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

gh auth login
```

## 실행

```bash
python live_demo.py          # 메뉴
python live_demo.py 1        # Step 1
python live_demo.py s5       # 시나리오 5
python live_demo.py W        # 워크플로 전체
python live_demo.py F        # 전체
```

| 키 | 설명 |
|----|------|
| 1-5 | 튜토리얼 |
| 6-9 | 시나리오 |
| 10-12 | MAF 워크플로 |
| A | 시나리오 전체 |
| W | 워크플로 전체 |
| F | 전체 |
| 0 | 종료 |

## 튜토리얼

박스 색: 파랑 입력 · 하늘 에이전트 · 초록 도구 · 보라 세션 · 주황 단계 · 분홍 출력

### Step 1 - 첫 에이전트

`step1_hello_agent.py` · 메뉴 `1`

```bash
python live_demo.py 1
python step1_hello_agent.py
```

![Step 1](docs/images/step1_hello_agent.png)

### Step 2 - 함수 도구

`step2_function_tool.py` · 메뉴 `2`

```bash
python live_demo.py 2
python step2_function_tool.py
```

![Step 2](docs/images/step2_function_tool.png)

### Step 3 - 스트리밍

`step3_streaming.py` · 메뉴 `3`

```bash
python live_demo.py 3
python step3_streaming.py
```

![Step 3](docs/images/step3_streaming.png)

### Step 4 - 멀티턴 세션

`step4_multiturn.py` · 메뉴 `4`

```bash
python live_demo.py 4
python step4_multiturn.py
```

![Step 4](docs/images/step4_multiturn.png)

### Step 5 - 파일·셸 권한

`step5_mcp.py` · 메뉴 `5`

```bash
python live_demo.py 5
python step5_mcp.py
```

![Step 5](docs/images/step5_permissions.png)

## 시나리오

Session 하나로 여러 턴을 이어갑니다. 배경 연녹색, 점선 안이 Session 흐름입니다.

### 시나리오 1 - PR 코드리뷰

`scenario1_pr_review.py` · `6` / `s1`

```bash
python live_demo.py 6
python scenario1_pr_review.py
```

![시나리오 1](docs/images/scenario1_pr_review.png)

### 시나리오 2 - 기능 개발

`scenario2_feature_dev.py` · `7` / `s2`

```bash
python live_demo.py 7
python scenario2_feature_dev.py
```

![시나리오 2](docs/images/scenario2_feature_dev.png)

### 시나리오 3 - 레거시 리팩토링

`scenario3_refactoring.py` · `8` / `s3`

```bash
python live_demo.py 8
python scenario3_refactoring.py
```

![시나리오 3](docs/images/scenario3_refactoring.png)

### 시나리오 4 - 보안 스캔

`scenario4_security.py` · `9` / `s4`

```bash
python live_demo.py 9
python scenario4_security.py
```

![시나리오 4](docs/images/scenario4_security.png)

## MAF 워크플로

`SequentialBuilder` 순차 실행. 배경 연주황, 주황 박스는 파이프라인 에이전트입니다.

### 시나리오 5 - PR 리뷰 파이프라인

`scenario5_pr_pipeline.py` · `10` / `s5`

선택: `config/scenario1.env`에 `GITHUB_REPO`, `PR_NUMBER` (없으면 내장 샘플 사용)

```bash
python live_demo.py 10
python scenario5_pr_pipeline.py
```

![시나리오 5](docs/images/scenario5_pr_pipeline.png)

### 시나리오 6 - 수정·검증 루프

`scenario6_fix_verify_loop.py` · `11` / `s6`

```bash
python live_demo.py 11
python scenario6_fix_verify_loop.py
```

![시나리오 6](docs/images/scenario6_fix_verify.png)

### 시나리오 7 - Writer + Reviewer

`scenario7_writer_reviewer.py` · `12` / `s7`

선택: `.env`에 `AZURE_OPENAI_*` (없으면 Copilot만 사용)

```bash
python live_demo.py 12
python scenario7_writer_reviewer.py
```

![시나리오 7](docs/images/scenario7_writer_reviewer.png)

## 파일

```
live_demo.py
demo_guard.py  demo_workflow.py
step1_hello_agent.py … step5_mcp.py
scenario1_pr_review.py … scenario7_writer_reviewer.py
config/scenario1.env  config/.env.example
docs/generate_diagrams.py  docs/images/*.png
```

다이어그램 재생성:

```bash
python docs/generate_diagrams.py
```

## 요구 사항

- GitHub Copilot 구독 (CLI 포함)
- Step 5, 시나리오 6: pytest
- 시나리오 5: PR 연동 시 `gh`
- 시나리오 7: Azure OpenAI는 선택

플랜·한도는 [Copilot 요금](https://github.com/features/copilot/plans) 참고. Free 플랜은 Step 1~3 정도만 여유 있고, 멀티턴·워크플로는 요청 수가 많아 Pro 이상을 권장.

## 링크

- https://learn.microsoft.com/agent-framework
- https://pypi.org/project/agent-framework-github-copilot/
