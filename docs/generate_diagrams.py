"""README용 다이어그램 생성."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

OUT = Path(__file__).parent / "images"
OUT_W = 960

PAD_X = 20
PAD_Y = 14
TITLE_LINE = 30
ROW_GAP = 18
NODE_H = 50
NODE_GAP = 10
NODE_PAD = 28
MIN_NODE_W = 64
FONT = "sans-serif"
FONT_SIZE = 18
TITLE_SIZE = 22
NOTE_SIZE = 17
FOOTER_SIZE = 16
TEXT = "#1a1a2e"
LINE = "#4a5568"
STROKE = 1.75
NODE_RX = 6

# 섹션별 배경 (README에서 구분용)
THEME_BG = {
    "tutorial": "#f7f9fc",
    "scenario": "#f6faf7",
    "maf": "#fff8f3",
}

# 노드 kind: (fill, stroke, text)
NODE_STYLE = {
    "input": ("#e3f2fd", "#1565c0", "#0d47a1"),
    "agent": ("#dbeafe", "#1d4ed8", "#1e3a8a"),
    "tool": ("#e8f5e9", "#2e7d32", "#1b5e20"),
    "session": ("#f3e5f5", "#7b1fa2", "#4a148c"),
    "step": ("#fff3e0", "#ef6c00", "#e65100"),
    "maf": ("#ffecb3", "#f57c00", "#e65100"),
    "output": ("#fce4ec", "#c2185b", "#880e4f"),
    "default": ("#f5f5f5", "#616161", "#212121"),
}


@dataclass
class Node:
    label: str
    kind: str = "agent"
    w: int = 0


@dataclass
class DiagramSpec:
    filename: str
    title: str
    rows: list[list[Node]]
    theme: str = "tutorial"  # tutorial | scenario | maf
    note: str = ""  # 우측 상단 짧은 설명 (박스 없음)
    footer: str = ""  # 하단 한 줄 (박스 없음)


@dataclass
class PlacedNode:
    node: Node
    x: float
    y: float
    w: float


@dataclass
class Layout:
    height: int
    title_y: float
    note_x: float
    note_y: float
    zone: tuple[float, float, float, float] | None
    footer_y: float | None
    rows: list[list[PlacedNode]] = field(default_factory=list)
    row_centers: list[float] = field(default_factory=list)
    row_bottoms: list[float] = field(default_factory=list)


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


FONT_CANDIDATES = [
    Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
    Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
]


@lru_cache(maxsize=8)
def get_font(size: int = FONT_SIZE):
    from PIL import ImageFont

    for path in FONT_CANDIDATES:
        if path.exists():
            if path.suffix == ".ttc":
                return ImageFont.truetype(str(path), size, index=0)
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def measure(text: str, size: int = FONT_SIZE) -> int:
    from PIL import Image, ImageDraw

    font = get_font(size)
    bbox = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def node_width(node: Node) -> int:
    if node.w > 0:
        return node.w
    return max(MIN_NODE_W, measure(node.label) + NODE_PAD)


def layout_row(nodes: list[Node], y: float) -> tuple[list[PlacedNode], float, float, float, float]:
    gap = NODE_GAP
    total = sum(node_width(n) for n in nodes) + gap * max(0, len(nodes) - 1)
    max_w = OUT_W - 2 * PAD_X
    if total > max_w and len(nodes) > 1:
        gap = max(4, (max_w - sum(node_width(n) for n in nodes)) // (len(nodes) - 1))
        total = sum(node_width(n) for n in nodes) + gap * (len(nodes) - 1)

    x = max(PAD_X, (OUT_W - total) / 2)
    placed: list[PlacedNode] = []
    for node in nodes:
        w = node_width(node)
        placed.append(PlacedNode(node, x, y, w))
        x += w + gap

    left = placed[0].x if placed else PAD_X
    right = placed[-1].x + placed[-1].w if placed else OUT_W - PAD_X
    cx = left + (right - left) / 2
    return placed, cx, y + NODE_H, left, right


def build_layout(spec: DiagramSpec) -> Layout:
    y = PAD_Y + TITLE_LINE + 6
    rows: list[list[PlacedNode]] = []
    centers: list[float] = []
    bottoms: list[float] = []
    zone_left = OUT_W
    zone_right = 0.0
    zone_top = y

    for i, row in enumerate(spec.rows):
        placed, cx, bottom, left, right = layout_row(row, y)
        rows.append(placed)
        centers.append(cx)
        bottoms.append(bottom)
        zone_left = min(zone_left, left)
        zone_right = max(zone_right, right)
        y = bottom + ROW_GAP if i < len(spec.rows) - 1 else bottom

    zone: tuple[float, float, float, float] | None = None
    if spec.note and len(spec.rows) > 1:
        zx = zone_left - 6
        zy = zone_top - 6
        zw = zone_right - zone_left + 12
        zh = bottoms[-1] - zy + 6
        zone = (zx, zy, zw, zh)

    footer_y = None
    if spec.footer:
        footer_y = y + 12
        y = footer_y + FOOTER_SIZE + 6

    note_w = measure(spec.note, NOTE_SIZE) if spec.note else 0
    return Layout(
        height=int(y + PAD_Y),
        title_y=PAD_Y + TITLE_SIZE / 2,
        note_x=OUT_W - PAD_X - note_w,
        note_y=PAD_Y + NOTE_SIZE / 2,
        zone=zone,
        footer_y=footer_y,
        rows=rows,
        row_centers=centers,
        row_bottoms=bottoms,
    )


def node_colors(kind: str) -> tuple[str, str, str]:
    return NODE_STYLE.get(kind, NODE_STYLE["default"])


def canvas_bg(theme: str) -> str:
    return THEME_BG.get(theme, "#ffffff")


def svg_text(
    x: float,
    y: float,
    text: str,
    *,
    anchor: str = "start",
    size: int = FONT_SIZE,
    fill: str = TEXT,
    weight: str = "normal",
) -> str:
    weight_attr = f' font-weight="{weight}"' if weight != "normal" else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
        f'dominant-baseline="middle" font-family="{FONT}" font-size="{size}" '
        f'fill="{fill}"{weight_attr}>{esc(text)}</text>'
    )


def svg_node(pn: PlacedNode) -> str:
    x, y, w = pn.x, pn.y, pn.w
    fill, stroke, label = node_colors(pn.node.kind)
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{NODE_H}" rx="{NODE_RX}" ry="{NODE_RX}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{STROKE}"/>'
        f'{svg_text(x + w / 2, y + NODE_H / 2, pn.node.label, anchor="middle", fill=label)}'
    )


def svg_arrow_h(x1: float, y: float, x2: float) -> str:
    return (
        f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" '
        f'stroke="{LINE}" stroke-width="{STROKE}" marker-end="url(#arr)"/>'
    )


def svg_arrow_v(x: float, y1: float, y2: float) -> str:
    return (
        f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" '
        f'stroke="{LINE}" stroke-width="{STROKE}" marker-end="url(#arr)"/>'
    )


def svg_dashed_rect(x: float, y: float, w: float, h: float) -> str:
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'fill="none" stroke="{LINE}" stroke-width="{STROKE}" stroke-dasharray="4,3"/>'
    )


def render_svg(spec: DiagramSpec) -> str:
    layout = build_layout(spec)
    bg = canvas_bg(spec.theme)
    title_fill = node_colors("agent")[2]
    parts = [
        svg_text(PAD_X, layout.title_y, spec.title, size=TITLE_SIZE, fill=title_fill)
    ]
    if spec.note:
        parts.append(
            svg_text(
                layout.note_x,
                layout.note_y,
                spec.note,
                size=NOTE_SIZE,
                fill=node_colors("session")[2],
            )
        )

    if layout.zone:
        zx, zy, zw, zh = layout.zone
        parts.append(svg_dashed_rect(zx, zy, zw, zh))

    for i, row in enumerate(layout.rows):
        cy = row[0].y + NODE_H / 2
        prev: float | None = None
        for pn in row:
            parts.append(svg_node(pn))
            if prev is not None:
                parts.append(svg_arrow_h(prev + 1, cy, pn.x - 5))
            prev = pn.x + pn.w
        if i < len(layout.rows) - 1:
            b = layout.row_bottoms[i]
            y2 = layout.rows[i + 1][0].y
            parts.append(svg_arrow_v(layout.row_centers[i], b + 1, y2 - 5))

    if layout.footer_y is not None:
        parts.append(svg_text(PAD_X, layout.footer_y, spec.footer, size=FOOTER_SIZE, fill=LINE))

    h = layout.height
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{OUT_W}" height="{h}" viewBox="0 0 {OUT_W} {h}">
  <defs>
    <marker id="arr" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0 0 L8 4 L0 8 Z" fill="{LINE}"/>
    </marker>
  </defs>
  <rect width="{OUT_W}" height="{h}" fill="{bg}" rx="6" ry="6"/>
  {"".join(parts)}
</svg>"""


def _text_at(
    draw,
    x: float,
    y: float,
    text: str,
    *,
    anchor: str = "left",
    size: int = FONT_SIZE,
    fill: str = TEXT,
) -> None:
    from PIL import ImageFont

    font = get_font(size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    if anchor == "center":
        x -= tw / 2
    elif anchor == "right":
        x -= tw
    draw.text((x, y - th / 2 - bbox[1]), text, fill=fill, font=font)


def _dash_rect(draw, x: float, y: float, w: float, h: float) -> None:
    x1, y1, x2, y2 = x, y, x + w, y + h
    dash, gap = 4, 3
    sw = max(1, int(STROKE))
    for sx in range(int(x1), int(x2), dash + gap):
        draw.line([(sx, y1), (min(sx + dash, x2), y1)], fill=LINE, width=sw)
        draw.line([(sx, y2), (min(sx + dash, x2), y2)], fill=LINE, width=sw)
    for sy in range(int(y1), int(y2), dash + gap):
        draw.line([(x1, sy), (x1, min(sy + dash, y2))], fill=LINE, width=sw)
        draw.line([(x2, sy), (x2, min(sy + dash, y2))], fill=LINE, width=sw)


def _arrowhead(draw, x: float, y: float, d: str) -> None:
    if d == "r":
        draw.polygon([(x, y), (x - 6, y - 3), (x - 6, y + 3)], fill=LINE)
    else:
        draw.polygon([(x, y + 6), (x - 3, y), (x + 3, y)], fill=LINE)


def render_png(spec: DiagramSpec):
    from PIL import Image, ImageDraw

    layout = build_layout(spec)
    bg = canvas_bg(spec.theme)
    im = Image.new("RGB", (OUT_W, layout.height), bg)
    draw = ImageDraw.Draw(im)
    title_fill = node_colors("agent")[2]

    _text_at(draw, PAD_X, layout.title_y, spec.title, size=TITLE_SIZE, fill=title_fill)
    if spec.note:
        _text_at(
            draw,
            layout.note_x + measure(spec.note, NOTE_SIZE),
            layout.note_y,
            spec.note,
            anchor="right",
            size=NOTE_SIZE,
            fill=node_colors("session")[2],
        )

    if layout.zone:
        _dash_rect(draw, *layout.zone)

    for i, row in enumerate(layout.rows):
        cy = row[0].y + NODE_H / 2
        prev: float | None = None
        for pn in row:
            x, y, w = pn.x, pn.y, pn.w
            fill, stroke, label = node_colors(pn.node.kind)
            draw.rounded_rectangle(
                (x, y, x + w, y + NODE_H),
                radius=NODE_RX,
                fill=fill,
                outline=stroke,
                width=max(1, int(STROKE)),
            )
            _text_at(draw, x + w / 2, cy, pn.node.label, anchor="center", fill=label)
            if prev is not None:
                sw = max(1, int(STROKE))
                draw.line([(prev + 1, cy), (x - 6, cy)], fill=LINE, width=sw)
                _arrowhead(draw, x - 1, cy, "r")
            prev = x + w

        if i < len(layout.rows) - 1:
            b = layout.row_bottoms[i]
            y2 = layout.rows[i + 1][0].y
            cx = layout.row_centers[i]
            sw = max(1, int(STROKE))
            draw.line([(cx, b + 1), (cx, y2 - 6)], fill=LINE, width=sw)
            _arrowhead(draw, cx, y2 - 1, "d")

    if layout.footer_y is not None:
        _text_at(draw, PAD_X, layout.footer_y, spec.footer, size=FOOTER_SIZE, fill=LINE)

    return im


def write(spec: DiagramSpec) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{spec.filename}.svg").write_text(render_svg(spec), encoding="utf-8")
    render_png(spec).save(OUT / f"{spec.filename}.png", optimize=True)


def all_specs() -> list[DiagramSpec]:
    n = Node
    return [
        DiagramSpec("step1_hello_agent", "Step 1 - 첫 에이전트", [
            [n("사용자", "input"), n("GitHubCopilotAgent", "agent"), n("응답", "output")],
        ], theme="tutorial"),
        DiagramSpec("step2_function_tool", "Step 2 - 함수 도구", [
            [
                n("사용자", "input"),
                n("Copilot Agent", "agent"),
                n("함수 도구", "tool"),
                n("결과", "output"),
            ],
        ], theme="tutorial", footer="tools=[analyze_code, read_file]"),
        DiagramSpec("step3_streaming", "Step 3 - 스트리밍", [
            [n("사용자", "input"), n("Copilot Agent", "agent"), n("실시간 출력", "output")],
        ], theme="tutorial", footer="agent.run(..., stream=True)"),
        DiagramSpec("step4_multiturn", "Step 4 - 멀티턴 세션", [
            [
                n("사용자", "input"),
                n("Session", "session"),
                n("1차: 버그", "step"),
                n("2차: 수정", "step"),
                n("3차: pytest", "step"),
            ],
        ], theme="tutorial", footer="agent.run(..., session=session)"),
        DiagramSpec("step5_permissions", "Step 5 - 파일·셸 권한", [
            [
                n("사용자", "input"),
                n("Copilot Agent", "agent"),
                n("파일 R/W", "tool"),
                n("pytest", "tool"),
            ],
            [n("버그 수정 + 테스트", "output")],
        ], theme="tutorial", footer="on_permission_request"),
        DiagramSpec(
            "scenario1_pr_review",
            "시나리오 1 - PR 코드리뷰",
            [
                [n("PR 코드", "input"), n("Copilot Agent", "agent")],
                [
                    n("리뷰", "step"),
                    n("수정", "step"),
                    n("테스트", "tool"),
                    n("코멘트", "output"),
                ],
            ],
            theme="scenario",
            note="Session",
        ),
        DiagramSpec(
            "scenario2_feature_dev",
            "시나리오 2 - 기능 개발",
            [
                [n("JIRA 티켓", "input"), n("FastAPI Agent", "agent")],
                [
                    n("분석", "step"),
                    n("설계", "step"),
                    n("구현", "step"),
                    n("테스트", "tool"),
                    n("배포", "output"),
                ],
            ],
            theme="scenario",
            note="Session",
        ),
        DiagramSpec(
            "scenario3_refactoring",
            "시나리오 3 - 레거시 리팩토링",
            [
                [n("레거시 코드", "input"), n("현대화 Agent", "agent")],
                [n("진단", "step"), n("계획", "step"), n("리팩터링", "step"), n("전후 비교", "output")],
            ],
            theme="scenario",
            note="Session",
        ),
        DiagramSpec(
            "scenario4_security",
            "시나리오 4 - 보안 스캔",
            [
                [n("Flask API", "input"), n("OWASP Agent", "agent")],
                [n("스캔", "step"), n("PoC", "step"), n("패치", "step"), n("보안 테스트", "tool")],
            ],
            theme="scenario",
        ),
        DiagramSpec(
            "scenario5_pr_pipeline",
            "시나리오 5 - PR 리뷰 파이프라인",
            [
                [
                    n("PR diff", "input"),
                    n("Triage", "maf"),
                    n("Security", "maf"),
                    n("Fix", "maf"),
                    n("Review", "maf"),
                    n("output/", "output"),
                ],
            ],
            theme="maf",
            note="SequentialBuilder",
            footer="gh pr diff (선택)",
        ),
        DiagramSpec(
            "scenario6_fix_verify",
            "시나리오 6 - 수정·검증 루프",
            [
                [
                    n("작업 디렉터리", "input"),
                    n("Implementer", "maf"),
                    n("Tester", "maf"),
                    n("Reviewer", "maf"),
                ],
            ],
            theme="maf",
            note="SequentialBuilder",
            footer="파일·셸 + pytest",
        ),
        DiagramSpec(
            "scenario7_writer_reviewer",
            "시나리오 7 - Writer + Reviewer",
            [
                [
                    n("API 요청", "input"),
                    n("Writer", "maf"),
                    n("Reviewer", "maf"),
                    n("피드백", "output"),
                ],
            ],
            theme="maf",
            note="SequentialBuilder",
            footer="Azure 또는 Copilot",
        ),
    ]


def main() -> None:
    specs = all_specs()
    for spec in specs:
        write(spec)
    print(f"생성: {len(specs)}개 → {OUT}")


if __name__ == "__main__":
    main()
