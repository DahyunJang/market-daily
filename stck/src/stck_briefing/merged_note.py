from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
import re

from .calendar_events import fetch_upcoming_market_calendar
from .briefing import (
    build_action_plan,
    build_cross_asset_lines,
    build_global_market_briefing,
    build_macro_environment_lines,
    build_risk_management_lines,
    build_scenario_lines,
    detect_event_findings,
    enrich_news_items,
    fetch_market_snapshots,
    fetch_yahoo_finance_news,
)
from .config import DEFAULT_OUTPUT_DIR, STRUCTURAL_THEME_DEFINITIONS
from .models import CalendarEvent, EventFinding, MarketSnapshot, NewsItem, ThemeFinding

WATCHLIST_SYMBOLS: dict[str, str] = {
    "한화에어로스페이스": "012450.KS",
    "한국항공우주": "047810.KS",
    "S-Oil": "010950.KS",
    "Exxon Mobil": "XOM",
    "KB금융": "105560.KS",
    "신한지주": "055550.KS",
    "대한항공": "003490.KS",
    "HMM": "011200.KS",
    "삼성전자": "005930.KS",
    "SK하이닉스": "000660.KS",
    "NAVER": "035420.KS",
    "Invesco QQQ": "QQQ",
    "WTI Crude Futures": "CL=F",
    "VIX": "^VIX",
    "Nasdaq Futures": "NQ=F",
    "S&P 500 Futures": "ES=F",
    "Dow Futures": "YM=F",
    "JPMorgan": "JPM",
    "KODEX Korea Gov Bond 10Y": "273130.KS",
    "USD/KRW": "KRW=X",
    "현대차": "005380.KS",
    "LG전자": "066570.KS",
    "NVIDIA": "NVDA",
    "Eli Lilly": "LLY",
    "Novo Nordisk": "NVO",
    "DexCom": "DXCM",
    "PepsiCo": "PEP",
    "ABB": "ABB",
    "Rockwell Automation": "ROK",
    "GE Vernova": "GEV",
    "LS ELECTRIC": "010120.KS",
    "HD Hyundai Electric": "267260.KS",
}


def generate_merged_market_note(limit: int = 10, generated_at: datetime | None = None) -> str:
    generated_at = generated_at or datetime.now(UTC)
    raw_news_items = fetch_yahoo_finance_news(limit=max(limit * 3, 20), strict_only=False)
    news_items = fetch_yahoo_finance_news(limit=limit, strict_only=True)
    findings = detect_event_findings(news_items, include_history=False)
    market_snapshots = fetch_market_snapshots(news_items, findings)
    findings = detect_event_findings(news_items, include_history=True, market_snapshots=market_snapshots)
    news_items = enrich_news_items(news_items, findings)
    themes = detect_structural_trends(raw_news_items)
    calendar_events = fetch_upcoming_market_calendar(generated_at)
    return render_merged_market_note(news_items, findings, market_snapshots, themes, calendar_events, generated_at)


def render_merged_market_note(
    news_items: list[NewsItem],
    findings: list[EventFinding],
    market_snapshots: list[MarketSnapshot],
    themes: list[ThemeFinding],
    calendar_events: list[CalendarEvent],
    generated_at: datetime,
) -> str:
    lines = [
        "# Morning Market Note",
        "",
        f"- Date: {generated_at.astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}",
        "- Style: merged code-based + fund-manager note",
        "",
        "## One-line take",
        "",
        f"- {build_one_line_take(market_snapshots)}",
        "",
        "## Global market pulse",
        "",
    ]
    for line in build_global_market_briefing(market_snapshots, findings):
        lines.append(f"- {line}")

    lines.extend(["", "## Macro and cross-asset", ""])
    for line in build_macro_environment_lines(market_snapshots, findings)[:3]:
        lines.append(f"- {line}")
    for line in build_cross_asset_lines(market_snapshots):
        lines.append(f"- {line}")

    lines.extend(["", "## Similar analogs", ""])
    analog_paragraphs = build_analog_paragraphs(findings)
    if analog_paragraphs:
        for paragraph in analog_paragraphs:
            lines.append(paragraph)
            lines.append("")
    else:
        lines.append("오늘은 특정 event_type보다 가격 반응 자체가 강해서, 사건명 단정보다 시장 반응 벡터를 우선 보는 편이 낫습니다.")

    lines.extend(["", "## Sector and style", ""])
    for line in build_sector_style_lines(market_snapshots, findings):
        lines.append(f"- {line}")

    lines.extend(["", "## Structural trends", ""])
    for line in build_structural_trend_lines(themes):
        lines.append(f"- {line}")

    lines.extend(["", "## Event calendar", ""])
    for line in build_event_calendar_note_lines(calendar_events):
        lines.append(f"- {line}")

    lines.extend(["", "## Watchlist", ""])
    watchlist = build_watchlist(findings, themes, market_snapshots)
    lines.append("- 상승 후보:")
    for item, reason in watchlist["up"]:
        lines.append(f"  - {format_watchlist_item(item, reason, market_snapshots)}")
    lines.append("- 하락/주의 후보:")
    for item, reason in watchlist["down"]:
        lines.append(f"  - {format_watchlist_item(item, reason, market_snapshots)}")

    lines.extend(["", "## Headlines that matter", ""])
    for item in news_items[:3]:
        lines.append(f"- [{item.title}]({item.link})")
        for summary_line in item.summary_lines[:3]:
            lines.append(f"  - {summary_line}")

    lines.extend(["", "## Backtest takeaways", ""])
    for line in build_backtest_takeaways(findings):
        lines.append(f"- {line}")

    lines.extend(["", "## Action plan", ""])
    for line in build_action_plan(market_snapshots, findings):
        lines.append(f"- {line}")

    lines.extend(["", "## Risk factors", ""])
    for line in build_risk_management_lines(market_snapshots, findings):
        lines.append(f"- {line}")

    return polish_merged_market_note("\n".join(lines))


def build_one_line_take(market_snapshots: list[MarketSnapshot]) -> str:
    if not market_snapshots:
        return "오늘은 시장 데이터가 충분하지 않아 방향성 판단을 유보합니다."
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    kospi = lookup.get("KOSPI")
    spx_fut = lookup.get("S&P 500 Futures")
    wti = lookup.get("WTI Crude Futures")
    usdkrw = lookup.get("USD/KRW")
    parts: list[str] = []
    if kospi and kospi.one_day_change_pct <= -2:
        parts.append(f"아시아 현물 충격이 크고(KOSPI {kospi.one_day_change_pct:+.2f}%)")
    if spx_fut and spx_fut.one_day_change_pct <= -1:
        parts.append(f"미국 선물도 약세({spx_fut.one_day_change_pct:+.2f}%)")
    if wti and abs(wti.one_day_change_pct) >= 3:
        parts.append(f"유가 반응이 매우 큽니다({wti.one_day_change_pct:+.2f}%)")
    if usdkrw and abs(usdkrw.one_day_change_pct) >= 0.5:
        parts.append(f"원달러가 부담입니다({usdkrw.one_day_change_pct:+.2f}%)")
    if not parts:
        return "시장 전반은 혼조지만 크로스에셋 기준으로는 아직 뚜렷한 단일 촉매보다 포지션 조정 성격이 강합니다."
    return "오늘 시장은 risk-off이며, " + ", ".join(parts) + "."


def build_analog_paragraphs(findings: list[EventFinding]) -> list[str]:
    if not findings:
        return []
    paragraphs: list[str] = []
    seen_events: set[str] = set()
    for finding in findings:
        if finding.event_name in seen_events or not finding.historical_results:
            continue
        seen_events.add(finding.event_name)
        lead = finding.historical_results[0]
        sentence = f"`{finding.event_name}` 관점에서 보면 가장 가까운 과거 국면은 `{lead.label}`이며, 현재 유사도는 {lead.similarity_score:.1f}입니다."
        if lead.similarity_reasons:
            sentence += f" 현재 장세와 닮았다고 보는 이유는 {' / '.join(lead.similarity_reasons)} 때문입니다."
        if len(finding.historical_results) > 1:
            others = ", ".join(case.label for case in finding.historical_results[1:3])
            sentence += f" 함께 볼 다른 사례로는 {others}가 있습니다."
        paragraphs.append(sentence)
    return paragraphs[:3]


def build_sector_style_lines(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    event_names = {finding.event_name for finding in findings}
    lines: list[str] = []
    if "war_conflict" in event_names or "energy_supply" in event_names:
        lines.append("에너지와 방산은 당일 상대강도 후보지만, 해운과 방산의 1주 추격은 백테스트상 성과가 불안정했습니다.")
    if "tariffs_trade" in event_names:
        lines.append("관세 국면은 미국 산업재보다 한국 수출주와 반도체 바스켓의 설명력이 더 높았습니다.")
    if "fed_rates" in event_names or "inflation_macro" in event_names or "boj_rates" in event_names:
        lines.append("정책 이벤트는 성장주보다 금융주 상대강도와 장기금리 방향을 함께 보는 편이 더 잘 맞았습니다.")
    if not lines:
        lines.append("오늘은 대형 수출주와 환율 민감주가 먼저 흔들리고, 방어주와 금융주의 상대강도 여부를 확인하는 흐름이 유효합니다.")
    return lines[:3]


def build_backtest_takeaways(findings: list[EventFinding]) -> list[str]:
    event_names = {finding.event_name for finding in findings}
    lines: list[str] = []
    if "tariffs_trade" in event_names:
        lines.append("관세 이벤트는 한국 수출주와 반도체 바스켓 비중을 더 높여 평가하는 편이 낫습니다.")
    if "war_conflict" in event_names or "energy_supply" in event_names:
        lines.append("전쟁/에너지 이벤트는 당일 반응형과 1주 추세형을 분리해야 했습니다.")
    if "fed_rates" in event_names or "boj_rates" in event_names or "inflation_macro" in event_names:
        lines.append("정책 이벤트는 금융주 우위와 성장주 상대약세 프레임이 반복적으로 더 잘 맞았습니다.")
    if not lines:
        lines.extend(
            [
                "관세 이벤트는 미국보다 한국 수출주와 반도체 바스켓 설명력이 더 높았습니다.",
                "전쟁 이벤트는 당일 수혜와 1주 수혜를 분리해야 했습니다.",
                "정책 이벤트는 금융주 상대강도 확인이 성장주 추격보다 더 잘 작동했습니다.",
            ]
        )
    return lines[:3]


def detect_structural_trends(news_items: list[NewsItem]) -> list[ThemeFinding]:
    findings: list[ThemeFinding] = []
    corpus = [(item.title, f"{item.title} {item.summary} {item.article_text}".lower()) for item in news_items]
    for definition in STRUCTURAL_THEME_DEFINITIONS:
        matched = [title for title, text in corpus if any(keyword in text for keyword in definition.keywords)]
        if not matched:
            continue
        findings.append(
            ThemeFinding(
                theme_name=definition.name,
                display_name=definition.display_name,
                rationale=definition.rationale,
                why_now=f"오늘 뉴스에서 {definition.display_name} 관련 키워드가 반복적으로 관측됩니다.",
                matched_headlines=tuple(matched[:3]),
                watchlist_up=definition.watchlist_up,
                watchlist_down=definition.watchlist_down,
            )
        )
    return findings


def build_structural_trend_lines(themes: list[ThemeFinding]) -> list[str]:
    if not themes:
        return ["지금 구조는 쇼크 이벤트 중심이지만, 별도 구조적 테마는 오늘 상단 뉴스에서 두드러지지 않았습니다."]
    lines: list[str] = []
    for theme in themes[:3]:
        sentence = f"{theme.display_name} 테마는 {theme.rationale} {theme.why_now}"
        if theme.matched_headlines:
            sentence += f" 관련 기사로는 {', '.join(theme.matched_headlines[:2])}가 있습니다."
        lines.append(sentence)
    return lines


def build_event_calendar_note_lines(events: list[CalendarEvent]) -> list[str]:
    if not events:
        return ["임박한 매크로/정책 이벤트 일정은 현재 자동 수집 결과가 제한적입니다."]
    lines: list[str] = []
    for event in events:
        lines.append(f"{event.event_date} {event.name} ({event.source})")
        lines.append(f"관전포인트: {event.watchpoint}")
    return lines[:8]


def build_watchlist(
    findings: list[EventFinding],
    themes: list[ThemeFinding],
    market_snapshots: list[MarketSnapshot],
) -> dict[str, list[tuple[str, str]]]:
    event_names = {finding.event_name for finding in findings}
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    up: list[tuple[str, str]] = []
    down: list[tuple[str, str]] = []

    if "war_conflict" in event_names or "energy_supply" in event_names:
        up.extend(
            [
                ("한화에어로스페이스", "방산 수요 기대와 지정학 쇼크 초기 상대강도 후보입니다."),
                ("한국항공우주", "방산/항공우주 테마로 첫 반응 수혜를 받을 가능성이 큽니다."),
                ("S-Oil", "유가 급등이 정유 스프레드 기대를 자극할 수 있습니다."),
                ("Exxon Mobil", "국제유가 상승의 직접 수혜 프록시입니다."),
                ("WTI Crude Futures", "유가 쇼크 지속 여부를 가장 직접적으로 확인하는 선물입니다."),
                ("VIX", "위험회피 강도와 헤지 수요를 확인하는 핵심 변동성 지표입니다."),
            ]
        )
        down.extend(
            [
                ("대한항공", "유가 상승과 운항 비용 부담에 가장 민감한 축입니다."),
                ("HMM", "전쟁 국면에서 해운은 당일 강세 후 1주 추격 성과가 불안정했습니다."),
                ("삼성전자", "지정학과 환율 부담이 함께 오면 아시아 대형 수출주 할인 압력이 커집니다."),
                ("SK하이닉스", "반도체는 공급망과 대외노출 리스크에 민감합니다."),
                ("Nasdaq Futures", "성장주 민감도가 높아 금리·리스크오프 충격을 빠르게 반영합니다."),
                ("S&P 500 Futures", "전반적인 미국 위험자산 톤이 추가 악화되는지 보는 대표 선물입니다."),
            ]
        )
    if "tariffs_trade" in event_names:
        up.extend(
            [
                ("KB금융", "관세 국면에서는 수출주보다 내수 금융주 상대강도가 나을 수 있습니다."),
                ("신한지주", "무역마찰 직접 노출이 낮아 방어적 상대강도 후보입니다."),
                ("VIX", "관세 이벤트에서 변동성 확산 여부를 체크하는 가장 빠른 프록시입니다."),
            ]
        )
        down.extend(
            [
                ("삼성전자", "관세와 수출통제는 한국 반도체 바스켓에 직접 부담입니다."),
                ("SK하이닉스", "대외노출과 공급망 민감도가 높습니다."),
                ("현대차", "관세 확대 시 자동차는 마진과 수요 가정이 함께 흔들릴 수 있습니다."),
                ("LG전자", "글로벌 소비와 수출경로 민감도가 높습니다."),
                ("Nasdaq Futures", "관세 국면의 반도체·성장주 충격을 가장 빨리 반영합니다."),
                ("USD/KRW", "관세 리스크가 환율 부담으로 번지는지 확인해야 합니다."),
            ]
        )
    if "fed_rates" in event_names or "inflation_macro" in event_names or "boj_rates" in event_names:
        up.extend(
            [
                ("KB금융", "금리 재평가 국면에서는 금융주 상대강도 프레임이 반복적으로 잘 맞았습니다."),
                ("신한지주", "한국 금융주 중 정책 이벤트 방어력 점검용입니다."),
                ("JPMorgan", "미국 대형은행은 금리 민감도와 방어력을 함께 확인하기 좋은 프록시입니다."),
                ("Dow Futures", "정책 이벤트에서 경기민감/가치주 상대강도를 확인하기 좋습니다."),
            ]
        )
        down.extend(
            [
                ("NAVER", "장기금리와 할인율 부담이 커지면 성장주 멀티플이 먼저 눌릴 수 있습니다."),
                ("Invesco QQQ", "미국 장기 성장주 프록시로 금리 부담을 직접 반영합니다."),
                ("KODEX Korea Gov Bond 10Y", "장기채는 금리 재평가 시 가격 부담이 커집니다."),
                ("Nasdaq Futures", "정책 이벤트에서 장기 성장주 할인율 부담을 가장 빠르게 반영합니다."),
            ]
        )

    if not up:
        up.extend(
            [
                ("KB금융", "환율과 변동성 확대 구간에서 금융주 상대강도를 확인하기 좋습니다."),
                ("신한지주", "대외노출 수출주 대비 방어적 성격을 기대할 수 있습니다."),
                ("한화에어로스페이스", "지정학 긴장과 테마 순환 국면의 대표 관찰 종목입니다."),
                ("Dow Futures", "미국 가치주·경기민감 방향을 확인하는 대표 선물입니다."),
            ]
        )
    if not down:
        down.extend(
            [
                ("삼성전자", "원달러와 대외노출 부담이 커질 때 먼저 흔들릴 수 있습니다."),
                ("SK하이닉스", "반도체는 위험회피 국면에서 변동성이 확대되기 쉽습니다."),
                ("현대차", "환율과 글로벌 수요 우려를 함께 받는 대표 수출주입니다."),
                ("대한항공", "유가와 운송 비용 부담이 겹치면 방어가 어렵습니다."),
                ("Nasdaq Futures", "위험회피 국면에서 성장주 스트레스를 확인하는 대표 선물입니다."),
                ("S&P 500 Futures", "미국 장 전체 리스크오프가 이어지는지 점검하는 기본 지표입니다."),
            ]
        )

    for theme in themes:
        for item in theme.watchlist_up:
            up.append((item, f"{theme.display_name} 구조적 테마를 추적하는 대표 프록시입니다."))
        for item in theme.watchlist_down:
            down.append((item, f"{theme.display_name} 확산 시 상대적으로 압박을 받을 수 있는 프록시입니다."))

    if "S&P 500 Futures" in lookup and lookup["S&P 500 Futures"].one_day_change_pct > 0.5:
        up.append(("S&P 500 Futures", "미국 전반 risk-on 전환 여부를 확인하는 대표 선물입니다."))
    if "Nasdaq Futures" in lookup and lookup["Nasdaq Futures"].one_day_change_pct > 0.5:
        up.append(("Nasdaq Futures", "성장주 반등 강도를 확인하는 대표 선물입니다."))
    if "S&P 500 Futures" in lookup and lookup["S&P 500 Futures"].one_day_change_pct < -0.5:
        down.append(("S&P 500 Futures", "미국 장 전반의 약세 지속 여부를 바로 확인할 수 있습니다."))
    if "Nasdaq Futures" in lookup and lookup["Nasdaq Futures"].one_day_change_pct < -0.5:
        down.append(("Nasdaq Futures", "성장주와 기술주 스트레스가 유지되는지 확인해야 합니다."))

    return {
        "up": dedupe_keep_order(up)[:8],
        "down": dedupe_keep_order(down)[:8],
    }


def format_watchlist_item(item: str, reason: str, market_snapshots: list[MarketSnapshot]) -> str:
    change_text = format_change_suffix(item, market_snapshots)
    return f"{item}{change_text}: {reason}"


def format_change_suffix(item: str, market_snapshots: list[MarketSnapshot]) -> str:
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    if item in lookup:
        return f" ({lookup[item].one_day_change_pct:+.2f}%)"
    return ""


def polish_merged_market_note(markdown: str) -> str:
    normalized_lines: list[str] = []
    for raw_line in markdown.splitlines():
        if raw_line.startswith("  - "):
            content = re.sub(r"[ \t]+", " ", raw_line[4:]).strip()
            normalized_lines.append(f"  - {content}")
            continue
        if raw_line.startswith("- "):
            content = re.sub(r"[ \t]+", " ", raw_line[2:]).strip()
            normalized_lines.append(f"- {content}")
            continue
        normalized_lines.append(re.sub(r"[ \t]+", " ", raw_line).strip())

    polished = "\n".join(normalized_lines)
    polished = re.sub(r"\n{3,}", "\n\n", polished)
    polished = polished.replace("현재 유사도는", "유사도는")
    polished = polished.replace("함께 볼 다른 사례로는", "추가로 비교할 사례는")
    polished = polished.replace("때문입니다. 추가로", "때문입니다. 추가로")
    return polished.strip() + "\n"


def dedupe_keep_order(items: list[tuple[str, str]]) -> list[tuple[str, str]]:
    seen: set[str] = set()
    ordered: list[tuple[str, str]] = []
    for item in items:
        name = item[0]
        if name in seen:
            continue
        seen.add(name)
        ordered.append(item)
    return ordered


def write_merged_market_note(markdown: str, output_dir: str = DEFAULT_OUTPUT_DIR, generated_at: datetime | None = None) -> Path:
    generated_at = generated_at or datetime.now(UTC)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    file_path = directory / f"merged_market_note_{generated_at.astimezone().strftime('%Y%m%d')}.md"
    file_path.write_text(markdown, encoding="utf-8")
    return file_path
