# github copilot & agent framework 예제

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

## 추천 시나리오

위 튜토리얼·데모를 바탕으로 GitHub Copilot + MAF로 확장할 수 있는 실무 패턴입니다. 별도 실행 스크립트는 없으며, `Session`(단일 에이전트 멀티턴) 또는 `SequentialBuilder`(순차 다중 에이전트)로 구성합니다.

| MAF 패턴 | 적합한 작업 | 이 저장소 참고 |
|----------|-------------|----------------|
| Session | 한 에이전트가 맥락을 유지하며 여러 단계 수행 | 시나리오 1–4, Step 4 |
| SequentialBuilder | 역할별 에이전트가 순차로 결과 전달 | 시나리오 5–7, `demo_workflow.py` |

### Issue → PR

GitHub Issue → Triage → Implement → Test → PR

Issue 본문을 요구사항으로 정리하고, 구현·테스트 후 PR까지 이어지는 파이프라인입니다. `gh issue view`, 파일 편집, `pytest`, `gh pr create`를 도구로 연결합니다.

### CI 실패 대응

CI 로그 → Diagnose → Fix → Verify

실패한 Actions 로그를 분석해 원인을 진단하고, 수정 후 로컬 검증까지 반복합니다. 시나리오 6(Implementer → Tester → Reviewer)과 같은 루프를 `gh run view` 출력에 적용합니다.

### 의존성 업그레이드

취약점/버전 → Scan → Migrate → Test → PR

취약점 알림이나 구버전 의존성을 스캔하고, 마이그레이션 코드를 작성한 뒤 회귀 테스트와 PR을 생성합니다. `pip-audit`, lockfile diff를 입력으로 사용합니다.

### 문서 동기화

코드 diff → Writer → Reviewer → docs/

코드 변경과 README·API 문서 간 차이를 Writer가 보완하고 Reviewer가 검토합니다. 시나리오 7(Writer + Reviewer) 패턴을 문서 저장소에 그대로 적용할 수 있습니다.

### 릴리스 노트

커밋·PR → Classify → Draft → Review → CHANGELOG

기간별 커밋·머지된 PR을 분류해 CHANGELOG 초안을 작성하고, 톤·누락 항목을 Reviewer가 점검합니다. `git log`, `gh pr list`, `gh release create`와 연동합니다.

### 테스트 커버리지 확대

coverage.xml → 갭 분석 → 테스트 작성 → pytest

커버리지 리포트에서 미커버 구간을 찾아 테스트를 추가하고 pytest로 검증합니다. Step 5의 파일·셸 권한과 Session 멀티턴(시나리오 1)을 결합합니다.

### 장애 대응

알림·로그 → RCA → 핫픽스 → 검증 → 회고

알림·스택 트레이스를 한 Session에서 RCA → 핫픽스 → 검증 → 회고 초안까지 이어갑니다. On-call 에이전트에 runbook과 로그 조회 도구를 붙입니다.

### 컴플라이언스 감사

정책 체크 → Scanner → Report → Fix Guide

내부 정책·OWASP 체크리스트 대비 코드베이스를 스캔하고, 위반 항목 리포트와 수정 가이드를 순차 생성합니다. 시나리오 4(보안 스캔) 파이프라인을 감사 워크플로로 확장합니다.

## 요구 사항

- GitHub Copilot 구독 (CLI 포함)
- Step 5, 시나리오 6: pytest
- 시나리오 5: PR 연동 시 `gh`
- 시나리오 7: Azure OpenAI는 선택

플랜·한도는 [Copilot 요금](https://github.com/features/copilot/plans) 참고. Free 플랜은 Step 1~3 정도만 여유 있고, 멀티턴·워크플로는 요청 수가 많아 Pro 이상을 권장.

## 링크

- https://learn.microsoft.com/agent-framework
- https://pypi.org/project/agent-framework-github-copilot/
