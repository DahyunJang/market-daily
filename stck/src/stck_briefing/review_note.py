from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from .models import EventFinding, MarketSnapshot


def find_previous_merged_note(output_dir: str, generated_at: datetime) -> Path | None:
    directory = Path(output_dir)
    if not directory.exists():
        return None
    today_name = f"merged_market_note_{generated_at.astimezone().strftime('%Y%m%d')}.md"
    candidates = sorted(directory.glob("merged_market_note_*.md"))
    prior = [path for path in candidates if path.name != today_name]
    return prior[-1] if prior else None


def generate_review_note(
    previous_note_markdown: str,
    market_snapshots: list[MarketSnapshot],
    findings: list[EventFinding],
    generated_at: datetime | None = None,
) -> str:
    generated_at = generated_at or datetime.now(UTC)
    previous_take = extract_section_bullets(previous_note_markdown, "One-line take")[:1]
    previous_actions = extract_section_bullets(previous_note_markdown, "Action plan")
    previous_risks = extract_section_bullets(previous_note_markdown, "Risk factors")

    lines = [
        "# Previous Note Review",
        "",
        f"- Date: {generated_at.astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}",
        "- Scope: yesterday's merged market note review",
        "",
        "## Previous thesis",
        "",
    ]
    if previous_take:
        lines.append(f"- {previous_take[0]}")
    else:
        lines.append("- 전일 노트의 핵심 테이크를 자동 추출하지 못했습니다.")

    lines.extend(["", "## What changed by today", ""])
    for line in build_current_change_lines(market_snapshots, findings):
        lines.append(f"- {line}")

    lines.extend(["", "## Action plan review", ""])
    for line in build_action_review_lines(previous_actions, market_snapshots):
        lines.append(f"- {line}")

    lines.extend(["", "## Risk review", ""])
    for line in build_risk_review_lines(previous_risks, market_snapshots, findings):
        lines.append(f"- {line}")

    lines.extend(["", "## Carry forward", ""])
    for line in build_carry_forward_lines(market_snapshots, findings):
        lines.append(f"- {line}")

    return "\n".join(lines)


def write_review_note(markdown: str, output_dir: str, generated_at: datetime | None = None) -> Path:
    generated_at = generated_at or datetime.now(UTC)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    file_path = directory / f"previous_note_review_{generated_at.astimezone().strftime('%Y%m%d')}.md"
    file_path.write_text(markdown, encoding="utf-8")
    return file_path


def extract_section_bullets(markdown: str, title: str) -> list[str]:
    lines = markdown.splitlines()
    target = f"## {title}"
    in_section = False
    bullets: list[str] = []
    for raw in lines:
        line = raw.rstrip()
        if line.startswith("## "):
            if in_section and line != target:
                break
            in_section = line == target
            continue
        if in_section and line.startswith("- "):
            bullets.append(line[2:].strip())
    return bullets


def build_current_change_lines(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    lines: list[str] = []
    if "USD/KRW" in lookup:
        lines.append(f"원달러는 {lookup['USD/KRW'].one_day_change_pct:+.2f}%로 전일 아이디어의 환율 가정을 다시 점검하게 합니다.")
    if "S&P 500 Futures" in lookup:
        lines.append(f"미국 선물은 {lookup['S&P 500 Futures'].one_day_change_pct:+.2f}%로 전일 risk-off 톤의 지속 여부를 보여줍니다.")
    if "WTI Crude Futures" in lookup:
        lines.append(f"WTI는 {lookup['WTI Crude Futures'].one_day_change_pct:+.2f}%로 전일 에너지 프레임 유지 여부의 핵심 변수입니다.")
    if findings:
        lines.append(f"헤드라인 기준 새로 감지된 event_type은 {', '.join(sorted({finding.event_name for finding in findings}))} 입니다.")
    return lines[:4]


def build_action_review_lines(previous_actions: list[str], market_snapshots: list[MarketSnapshot]) -> list[str]:
    if not previous_actions:
        return ["전일 액션플랜을 구조적으로 추출하지 못해 자동 리뷰 범위가 제한됩니다."]
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    usdkrw_ok = "USD/KRW" in lookup and lookup["USD/KRW"].one_day_change_pct <= 0.3
    futures_ok = "S&P 500 Futures" in lookup and lookup["S&P 500 Futures"].one_day_change_pct >= -0.5
    oil_ok = "WTI Crude Futures" in lookup and abs(lookup["WTI Crude Futures"].one_day_change_pct) < 2.0
    lines: list[str] = []
    for action in previous_actions[:4]:
        subreviews: list[str] = []
        if "원달러" in action or "환율" in action:
            subreviews.append(
                "환율 조건 충족" if usdkrw_ok else "환율 조건 미충족: 현재 원달러 조건은 아직 충분히 안정적이지 않습니다."
            )
        if "미국 선물" in action:
            subreviews.append(
                "미국 선물 조건 충족" if futures_ok else "미국 선물 조건 미충족: 미국 선물 낙폭이 아직 충분히 줄지 않았습니다."
            )
        if "유가" in action or "에너지" in action:
            subreviews.append(
                "유가 조건 충족" if oil_ok else "유가 조건 미충족: 유가 변동성이 여전히 커서 추격 금지 규칙이 유효합니다."
            )
        if not subreviews:
            subreviews.append("오늘 데이터 기준으로는 추가 확인이 필요합니다.")
        lines.append(f"`{action}` -> {' / '.join(subreviews)}")
    return lines


def build_risk_review_lines(
    previous_risks: list[str],
    market_snapshots: list[MarketSnapshot],
    findings: list[EventFinding],
) -> list[str]:
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    lines: list[str] = []
    if previous_risks:
        for risk in previous_risks[:3]:
            lines.append(f"전일 리스크 가정: {risk}")
    if "VIX" in lookup:
        lines.append(f"현재 VIX {lookup['VIX'].one_day_change_pct:+.2f}%로 변동성 리스크는 여전히 높습니다.")
    if findings:
        lines.append("새 event_type이 붙은 만큼 전일 단순 포지션 조정 가정보다 이벤트 리스크 비중을 더 높게 봐야 합니다.")
    return lines[:4]


def build_carry_forward_lines(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    lines: list[str] = []
    if "USD/KRW" in lookup and lookup["USD/KRW"].one_day_change_pct > 0.5:
        lines.append("환율 부담이 남아 있어 한국 수출주 비중 확대는 여전히 조건부 접근이 맞습니다.")
    if "WTI Crude Futures" in lookup and lookup["WTI Crude Futures"].one_day_change_pct > 3.0:
        lines.append("유가가 다시 급등하면 에너지와 방산은 intraday 후보로만 보고 1주 추격은 피하는 규칙을 유지합니다.")
    if findings:
        lines.append("새 event_type이 붙는 날에는 유사사례와 바스켓 백테스트를 다시 우선 검토합니다.")
    if not lines:
        lines.append("전일 노트의 핵심 조건이 대부분 해소돼, 오늘은 새 장세 해석을 우선하는 편이 낫습니다.")
    return lines[:3]
