import asyncio
import sys
import time

STEPS = [
    {"num": 1, "title": "첫 에이전트", "module": "step1_hello_agent"},
    {"num": 2, "title": "함수 도구", "module": "step2_function_tool"},
    {"num": 3, "title": "스트리밍", "module": "step3_streaming"},
    {"num": 4, "title": "멀티턴 세션", "module": "step4_multiturn"},
    {"num": 5, "title": "파일·셸 권한", "module": "step5_mcp"},
]

SCENARIOS = [
    {"num": 1, "title": "PR 코드리뷰", "module": "scenario1_pr_review"},
    {"num": 2, "title": "기능 개발", "module": "scenario2_feature_dev"},
    {"num": 3, "title": "레거시 리팩토링", "module": "scenario3_refactoring"},
    {"num": 4, "title": "보안 스캔", "module": "scenario4_security"},
]

WORKFLOWS = [
    {"num": 5, "title": "PR 리뷰 파이프라인", "module": "scenario5_pr_pipeline"},
    {"num": 6, "title": "수정·검증 루프", "module": "scenario6_fix_verify_loop"},
    {"num": 7, "title": "Writer + Reviewer", "module": "scenario7_writer_reviewer"},
]

USAGE = "python live_demo.py [1-5 | 6-9 | 10-12 | s1-s7 | A | W | F]"


def print_menu():
    print("\nCopilot + MAF 데모\n")
    for s in STEPS:
        print(f"  {s['num']}. {s['title']}")
    for s in SCENARIOS:
        print(f"  {s['num'] + 5}. {s['title']}")
    for w in WORKFLOWS:
        print(f"  {w['num'] + 8}. {w['title']}")
    print("  A/W/F  전체·시나리오·워크플로  ·  0  종료")


def pause(seconds: int):
    if seconds > 0:
        time.sleep(seconds)


async def run_step(step_num: int):
    step = next(s for s in STEPS if s["num"] == step_num)
    mod = __import__(step["module"])
    await mod.main()


async def run_scenario(module_name: str):
    mod = __import__(module_name)
    await mod.run_scenario()


async def dispatch(kind: str, num: int | None) -> None:
    if kind == "step":
        await run_step(num)
    elif kind == "scenario":
        await run_scenario(SCENARIOS[num - 1]["module"])
    elif kind == "workflow":
        await run_scenario(WORKFLOWS[num]["module"])
    elif kind == "all_scenarios":
        await run_all_scenarios()
    elif kind == "all_workflows":
        await run_all_workflows()
    elif kind == "full":
        await run_full()


async def run_all_steps():
    for i, s in enumerate(STEPS):
        if i:
            pause(2)
        try:
            await run_step(s["num"])
        except Exception as e:
            print(f"[step {s['num']}] {e}")


async def run_all_scenarios():
    for i, s in enumerate(SCENARIOS):
        if i:
            pause(2)
        try:
            await run_scenario(s["module"])
        except Exception as e:
            print(f"[scenario {s['num']}] {e}")


async def run_all_workflows():
    for i, w in enumerate(WORKFLOWS):
        if i:
            pause(2)
        try:
            await run_scenario(w["module"])
        except Exception as e:
            print(f"[workflow {w['num']}] {e}")


async def run_full():
    await run_all_steps()
    await run_all_scenarios()
    await run_all_workflows()


def parse_cli_arg(arg: str) -> tuple[str, int | None]:
    upper = arg.strip().upper()
    if upper in {"A", "SCENARIOS"}:
        return "all_scenarios", None
    if upper in {"F", "FULL"}:
        return "full", None
    if upper in {"W", "WORKFLOWS"}:
        return "all_workflows", None
    if upper.startswith("S") and upper[1:].isdigit():
        num = int(upper[1:])
        if 1 <= num <= len(SCENARIOS):
            return "scenario", num
        if len(SCENARIOS) < num <= len(SCENARIOS) + len(WORKFLOWS):
            return "workflow", num - len(SCENARIOS) - 1
    if upper.isdigit():
        num = int(upper)
        if 1 <= num <= 5:
            return "step", num
        if 6 <= num <= 5 + len(SCENARIOS):
            return "scenario", num - 5
        if 6 + len(SCENARIOS) <= num <= 5 + len(SCENARIOS) + len(WORKFLOWS):
            return "workflow", num - 6 - len(SCENARIOS)
    raise ValueError(f"unknown option: {arg}")


async def run_choice(choice: str) -> bool:
    try:
        kind, num = parse_cli_arg(choice)
    except ValueError:
        return False
    await dispatch(kind, num)
    return True


async def main():
    from demo_guard import check_connection

    if not await check_connection():
        print("Copilot 연결 실패. gh auth / 구독 상태를 확인하세요.\n")

    if len(sys.argv) > 1:
        try:
            kind, num = parse_cli_arg(sys.argv[1])
        except ValueError as e:
            print(e)
            print(USAGE)
            return
        try:
            await dispatch(kind, num)
        except Exception as e:
            print(e)
            sys.exit(1)
        return

    while True:
        print_menu()
        try:
            choice = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if choice == "0":
            break
        try:
            if not await run_choice(choice):
                print("잘못된 입력")
        except Exception as e:
            print(e)


if __name__ == "__main__":
    asyncio.run(main())
