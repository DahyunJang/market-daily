from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
import re

import feedparser
import pandas as pd
import requests
import yfinance as yf

from .article_fetcher import fetch_article_text
from .config import CATEGORY_MOVE_BASELINES, DEFAULT_OUTPUT_DIR, EVENT_DEFINITIONS, FUTURES_SYMBOLS, HistoricalCase, MARKET_SYMBOLS, TICKER_DISPLAY_NAMES, YAHOO_FINANCE_RSS_URL
from .models import EventFinding, HistoricalCaseResult, MarketSnapshot, NewsItem, PriceMove

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
    )
}
EVENT_DEFINITION_MAP = {definition.name: definition for definition in EVENT_DEFINITIONS}


def fetch_yahoo_finance_news(
    limit: int = 15,
    rss_url: str = YAHOO_FINANCE_RSS_URL,
    strict_only: bool = True,
) -> list[NewsItem]:
    response = requests.get(rss_url, headers=DEFAULT_HEADERS, timeout=20)
    response.raise_for_status()
    feed = feedparser.parse(response.content)
    items: list[NewsItem] = []
    for entry in feed.entries[:limit]:
        summary = getattr(entry, "summary", "") or ""
        items.append(
            NewsItem(
                title=entry.title.strip(),
                link=entry.link,
                published=getattr(entry, "published", None),
                summary=_strip_html(summary),
                article_text="",
                summary_lines=(),
            )
        )
    return prioritize_market_news(items, limit=limit, strict_only=strict_only)


def fetch_market_snapshots(news_items: list[NewsItem], findings: list[EventFinding]) -> list[MarketSnapshot]:
    themes = infer_market_themes(news_items, findings)
    snapshots: list[MarketSnapshot] = []
    for label, ticker, category in list(FUTURES_SYMBOLS) + list(MARKET_SYMBOLS):
        history = yf.download(
            ticker,
            period="10d",
            interval="1d",
            auto_adjust=False,
            progress=False,
            multi_level_index=False,
        )
        if history.empty:
            continue
        closes = history["Close"].dropna()
        if len(closes) < 2:
            continue

        last_idx = closes.index[-1]
        prev_idx = closes.index[-2]
        first_idx = closes.index[0]
        last_close = float(closes.iloc[-1])
        prev_close = float(closes.iloc[-2])
        first_close = float(closes.iloc[0])
        snapshots.append(
            MarketSnapshot(
                label=label,
                ticker=ticker,
                category=category,
                as_of_date=last_idx.strftime("%Y-%m-%d"),
                last_close=last_close,
                previous_close=prev_close,
                one_day_change_pct=((last_close / prev_close) - 1.0) * 100.0,
                five_day_change_pct=((last_close / first_close) - 1.0) * 100.0,
                interpretation=interpret_market_move(label, category, ((last_close / prev_close) - 1.0) * 100.0, themes),
            )
        )
    return snapshots


def detect_event_findings(
    news_items: list[NewsItem],
    include_history: bool = True,
    market_snapshots: list[MarketSnapshot] | None = None,
) -> list[EventFinding]:
    findings: list[EventFinding] = []
    for item in news_items:
        haystack = f"{item.title} {item.summary}".lower()
        for definition in EVENT_DEFINITIONS:
            matched_keywords = tuple(keyword for keyword in definition.keywords if keyword_matches_text(keyword, haystack))
            if matched_keywords:
                historical_results = ()
                if include_history:
                    historical_results = tuple(
                        rank_historical_case_results(
                            build_historical_case_result(case, definition.name, market_snapshots or [])
                            for case in definition.historical_cases
                        )
                    )
                findings.append(
                    EventFinding(
                        event_name=definition.name,
                        headline=item.title,
                        link=item.link,
                        matched_keywords=matched_keywords,
                        impacted_sectors=definition.impacted_sectors,
                        rationale=definition.rationale,
                        historical_results=historical_results,
                    )
                )
                break
    return findings


def keyword_matches_text(keyword: str, haystack: str) -> bool:
    normalized = keyword.lower().strip()
    if " " in normalized:
        return normalized in haystack
    if normalized.isalpha():
        return re.search(rf"\b{re.escape(normalized)}\b", haystack) is not None
    return normalized in haystack


def build_historical_case_result(
    case: HistoricalCase,
    event_name: str,
    market_snapshots: list[MarketSnapshot],
) -> HistoricalCaseResult:
    all_tickers = case.tickers + case.korea_tickers
    price_moves = tuple(fetch_one_week_price_move(case.event_date, ticker) for ticker in all_tickers)
    similarity_score, similarity_reasons = score_historical_case(case, event_name, market_snapshots)
    return HistoricalCaseResult(
        label=case.label,
        event_date=case.event_date,
        note=case.note,
        similarity_point=derive_similarity_point(case),
        price_moves=tuple(move for move in price_moves if move is not None),
        similarity_score=similarity_score,
        similarity_reasons=similarity_reasons,
    )


def rank_historical_case_results(results: list[HistoricalCaseResult] | tuple[HistoricalCaseResult, ...]) -> list[HistoricalCaseResult]:
    return sorted(
        list(results),
        key=lambda result: (result.similarity_score, result.event_date),
        reverse=True,
    )


def score_historical_case(
    case: HistoricalCase,
    event_name: str,
    market_snapshots: list[MarketSnapshot],
) -> tuple[float, tuple[str, ...]]:
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    text = f"{case.label} {case.note}".lower()
    score = 1.0
    reasons: list[str] = ["동일 event_type 내 대표 사례입니다."]

    def add(points: float, reason: str) -> None:
        nonlocal score
        score += points
        reasons.append(reason)

    us_index_drop = average_move(lookup, ("S&P 500", "Nasdaq", "Dow Jones", "S&P 500 Futures", "Nasdaq Futures", "Dow Futures"))
    asia_index_drop = average_move(lookup, ("KOSPI", "Nikkei 225", "Hang Seng", "Shanghai Composite", "Nikkei Futures"))
    usdkrw = lookup.get("USD/KRW")
    vix = lookup.get("VIX")
    oil = lookup.get("WTI Crude Futures")
    gold = lookup.get("Gold Futures")
    bond_10y = lookup.get("KODEX Korea Gov Bond 10Y")

    if event_name == "war_conflict":
        if oil and oil.one_day_change_pct >= 2.0 and any(token in text for token in ("oil", "energy", "supply", "risk-off")):
            add(1.5, "현재 유가 급등 반응과 과거 사례의 에너지 충격 경로가 비슷합니다.")
        if vix and vix.one_day_change_pct >= 10.0:
            add(1.0, "변동성 급등을 동반한 위험회피 국면이라는 점이 유사합니다.")
        if asia_index_drop <= us_index_drop - 0.5:
            add(0.8, "아시아가 더 크게 흔들리는 공급망 민감 구도가 과거 사례와 가깝습니다.")
    elif event_name == "tariffs_trade":
        if asia_index_drop < us_index_drop:
            add(1.2, "미국보다 아시아 수출주 충격이 큰 패턴이 관세 사례와 유사합니다.")
        if usdkrw and usdkrw.one_day_change_pct >= 0.5:
            add(0.9, "원달러 상승이 수출주와 외국인 수급 부담을 키우는 점이 비슷합니다.")
        if any(token in text for token in ("china", "manufacturing", "freight", "export", "cyclicals")):
            add(0.8, "중국·제조업·물류 노출이라는 전파 경로가 현재와 맞닿아 있습니다.")
    elif event_name == "boj_rates":
        if asia_index_drop < 0:
            add(1.0, "일본발 정책 변화가 아시아 자산 재평가로 번지는 점이 유사합니다.")
        if bond_10y and abs(bond_10y.one_day_change_pct) >= 0.2:
            add(0.8, "장기금리 민감도가 동반되는 점이 과거 BOJ 사례와 비슷합니다.")
    elif event_name in {"fed_rates", "inflation_macro"}:
        if us_index_drop < 0:
            add(1.0, "미국 성장주 약세가 금리·물가 재평가 사례와 가깝습니다.")
        if bond_10y and abs(bond_10y.one_day_change_pct) >= 0.2:
            add(0.8, "금리 민감 자산이 함께 움직이는 점이 유사합니다.")
        if gold and abs(gold.one_day_change_pct) >= 1.0:
            add(0.5, "실질금리 재평가가 금 가격에도 반영되는 구도입니다.")
    elif event_name == "energy_supply":
        if oil and oil.one_day_change_pct >= 3.0:
            add(1.6, "현재 유가 반응 폭이 큰 에너지 공급 차질 사례와 가깝습니다.")
        if usdkrw and usdkrw.one_day_change_pct >= 0.5:
            add(0.7, "원자재발 인플레 우려가 환율로 전이되는 패턴이 비슷합니다.")
    elif event_name == "banking_stress":
        if vix and vix.one_day_change_pct >= 10.0:
            add(1.0, "금융시스템 불안 국면과 유사한 변동성 확대가 나타납니다.")
        if gold and gold.one_day_change_pct > 0:
            add(0.6, "안전자산 선호가 금으로 일부 이동하는 점이 비슷합니다.")

    return round(score, 2), tuple(reasons[:4])


def average_move(lookup: dict[str, MarketSnapshot], labels: tuple[str, ...]) -> float:
    values = [lookup[label].one_day_change_pct for label in labels if label in lookup]
    if not values:
        return 0.0
    return sum(values) / len(values)


def fetch_one_week_price_move(event_date: str, ticker: str) -> PriceMove | None:
    start = pd.Timestamp(event_date).tz_localize(None)
    end = start + pd.Timedelta(days=14)
    history = yf.download(
        ticker,
        start=start.strftime("%Y-%m-%d"),
        end=end.strftime("%Y-%m-%d"),
        interval="1d",
        auto_adjust=False,
        progress=False,
        multi_level_index=False,
    )
    if history.empty:
        return None

    closes = history["Close"].dropna()
    if closes.empty:
        return None

    first_date = closes.index[0]
    target_date = start + pd.Timedelta(days=7)
    target_slice = closes.loc[closes.index >= target_date]
    if target_slice.empty:
        return None
    last_date = target_slice.index[0]
    return PriceMove(
        ticker=ticker,
        display_name=TICKER_DISPLAY_NAMES.get(ticker, ticker),
        start_date=first_date.strftime("%Y-%m-%d"),
        end_date=last_date.strftime("%Y-%m-%d"),
        start_close=float(closes.loc[first_date]),
        end_close=float(closes.loc[last_date]),
    )


def generate_markdown(
    news_items: list[NewsItem],
    findings: list[EventFinding],
    market_snapshots: list[MarketSnapshot],
    generated_at: datetime | None = None,
) -> str:
    generated_at = generated_at or datetime.now(UTC)
    lines = [
        f"# Morning Market Briefing",
        "",
        f"- Generated at: {generated_at.astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}",
        f"- Source: Yahoo Finance RSS",
        "",
    ]

    def add_section(title: str, items: list[str]) -> None:
        if not items:
            return
        lines.extend(["", f"## {title}", ""])
        for item in items:
            lines.append(f"- {item}")

    lines.extend(["## Global Market Pulse", ""])
    if market_snapshots:
        for line in build_global_market_briefing(market_snapshots, findings):
            lines.append(f"- {line}")
        lines.append("")
        lines.extend(
            [
                "| Group | Asset | Last | 1D | 5D |",
                "| --- | --- | ---: | ---: | ---: |",
            ]
        )
        for snapshot in market_snapshots:
            lines.append(
                f"| {snapshot.category} | {snapshot.label} ({snapshot.ticker}) | "
                f"{snapshot.last_close:,.2f} | {snapshot.one_day_change_pct:+.2f}% | {snapshot.five_day_change_pct:+.2f}% |"
            )
    else:
        lines.append("- No market snapshots were returned.")

    add_section("Macro Environment Check", build_macro_environment_lines(market_snapshots, findings))
    add_section("Cross-Asset Check", build_cross_asset_lines(market_snapshots))
    add_section("Positioning And Flow Check", build_positioning_lines(market_snapshots))
    add_section("Valuation Check", build_valuation_lines(findings))
    add_section("Earnings And Guidance Lens", build_earnings_lines(news_items))
    add_section("Consensus Gap Check", build_consensus_gap_lines(news_items, findings))
    add_section("Scenario Analysis", build_scenario_lines(market_snapshots, findings))
    add_section("Event Calendar Watch", build_event_calendar_lines(findings))
    add_section("Risk Management", build_risk_management_lines(market_snapshots, findings))

    lines.extend(["", "## Top Yahoo Finance Headlines", ""])

    for item in news_items:
        published = f" ({item.published})" if item.published else ""
        lines.append(f"- [{item.title}]({item.link}){published}")
        for summary_line in item.summary_lines:
            lines.append(f"  - {summary_line}")

    lines.extend(["", "## Market Shock Events", ""])
    if not findings:
        lines.append("- No war, tariff, or BOJ-related shock headlines matched the configured rules today.")
        return "\n".join(lines)

    grouped_findings = group_findings_by_event(findings)
    for event_name, event_findings in grouped_findings:
        definition = EVENT_DEFINITION_MAP.get(event_name)
        display_name = definition.display_name if definition else event_name
        lines.append(f"### {display_name} (`{event_name}`)")
        if definition:
            lines.append(f"- Ongoing context: {definition.ongoing_context}")
        lines.append(f"- Impacted sectors: {', '.join(event_findings[0].impacted_sectors)}")
        lines.append(f"- Why: {event_findings[0].rationale}")
        matched = sorted({keyword for finding in event_findings for keyword in finding.matched_keywords})
        if matched:
            lines.append(f"- Yahoo keywords: {', '.join(matched)}")
        lines.append("")
        lines.append("#### Relevant headlines")
        lines.append("")
        for finding in event_findings:
            lines.append(f"- [{finding.headline}]({finding.link})")
        lines.append("")
        lines.append("#### Similar historical cases")
        lines.append("")
        for historical in event_findings[0].historical_results:
            lines.append(
                f"- {historical.event_date} | {historical.label} | 유사도 {historical.similarity_score:.1f} | {historical.note}"
            )
            lines.append(f"  - Similar point: {historical.similarity_point}")
            if historical.similarity_reasons:
                lines.append(f"  - Why this matches now: {' / '.join(historical.similarity_reasons)}")
            if not historical.price_moves:
                lines.append("  - No price data returned for configured tickers.")
                continue
            for move in historical.price_moves:
                lines.append(
                    f"  - {move.display_name} ({move.ticker}): {move.start_date} close {move.start_close:.2f} -> "
                    f"{move.end_date} close {move.end_close:.2f} ({move.one_week_return_pct:+.2f}%)"
                )
        lines.append("")

    lines.extend(["## Action Plan", ""])
    for action in build_action_plan(market_snapshots, findings):
        lines.append(f"- {action}")

    lines.extend(["", "## Structured Idea", ""])
    for line in build_structured_idea_lines(market_snapshots, findings):
        lines.append(f"- {line}")

    return "\n".join(lines)


def write_briefing(markdown: str, output_dir: str = DEFAULT_OUTPUT_DIR, generated_at: datetime | None = None) -> Path:
    generated_at = generated_at or datetime.now(UTC)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    file_path = directory / f"daily_briefing_{generated_at.astimezone().strftime('%Y%m%d')}.md"
    file_path.write_text(markdown, encoding="utf-8")
    return file_path


def _strip_html(raw: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", cleaned.replace("&nbsp;", " ")).strip()


def enrich_news_items(news_items: list[NewsItem], findings: list[EventFinding]) -> list[NewsItem]:
    event_map = {finding.headline: finding for finding in findings}
    enriched_items = hydrate_article_text(news_items)
    return [
        NewsItem(
            title=item.title,
            link=item.link,
            published=item.published,
            summary=item.summary,
            article_text=item.article_text,
            summary_lines=tuple(build_headline_summary_lines(item, event_map.get(item.title))),
        )
        for item in enriched_items
    ]


def build_headline_summary_lines(item: NewsItem, finding: EventFinding | None) -> list[str]:
    source_text = item.article_text or item.summary or item.title
    sentences = split_summary_sentences(source_text)
    lines: list[str] = []
    core = select_core_summary_sentence(item.title, sentences)
    lines.append(f"핵심: {truncate_text(core, 110)}")
    if len(sentences) > 1:
        background = select_secondary_summary_sentence(item.title, sentences)
        lines.append(f"배경: {truncate_text(background, 110)}")
    else:
        lines.append(f"배경: {derive_background_from_title(item.title)}")
    if finding:
        lines.append(f"시장영향: {', '.join(finding.impacted_sectors)} 업종이 가장 민감합니다.")
        lines.append(f"이벤트타입: {finding.event_name}")
        if finding.historical_results:
            lead_case = finding.historical_results[0]
            extra_count = max(len(finding.historical_results) - 1, 0)
            suffix = f" 외 {extra_count}건" if extra_count else ""
            lines.append(f"과거유사: {lead_case.label}{suffix}")
        else:
            lines.append("과거유사: 유사 사례 추적 필요")
    else:
        lines.append(f"시장영향: {derive_market_impact_from_title(item.title)}")
        lines.append(f"체크포인트: {derive_watchpoint_from_title(item.title)}")
    lines.append(f"다음확인: {derive_next_step_from_title(item.title)}")
    return lines[:5]


def truncate_text(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def split_summary_sentences(summary: str) -> list[str]:
    cleaned = summary.replace("\n", " ")
    segments = [segment.strip(" -") for segment in re.split(r"(?<=[.!?])\s+|;\s+|:\s+", cleaned) if segment.strip()]
    return [segment for segment in segments if len(segment) > 20]


def select_core_summary_sentence(title: str, sentences: list[str]) -> str:
    if not sentences:
        return derive_summary_from_title(title)
    title_tokens = set(re.findall(r"[A-Za-z]+", title.lower()))
    for sentence in sentences:
        sentence_tokens = set(re.findall(r"[A-Za-z]+", sentence.lower()))
        overlap_ratio = (len(title_tokens & sentence_tokens) / max(len(title_tokens), 1))
        if overlap_ratio < 0.65 and len(sentence) > 25:
            return sentence
    return derive_summary_from_title(title)


def select_secondary_summary_sentence(title: str, sentences: list[str]) -> str:
    core = select_core_summary_sentence(title, sentences)
    for sentence in sentences:
        if sentence != core and len(sentence) > 20:
            return sentence
    return derive_background_from_title(title)


def derive_summary_from_title(title: str) -> str:
    lowered = title.lower()
    if "buy" in lowered or "bullish" in lowered:
        return "증권사 시각이나 투자판단 변화가 주가 모멘텀에 어떤 영향을 줄지 다루는 기사입니다."
    if "warns" in lowered or "warning" in lowered:
        return "공급 차질이나 거시 리스크가 확산될 가능성을 경고하는 내용입니다."
    if "inflation" in lowered:
        return "물가와 금리 기대 변화가 자산가격에 미칠 영향을 짚는 내용입니다."
    if "war" in lowered or "iran" in lowered or "attack" in lowered:
        return "지정학 충격이 원자재와 위험자산으로 전이될 가능성을 설명하는 기사입니다."
    return "해당 이슈가 시장 심리와 섹터 수급에 어떤 파급을 낼지 요약하는 기사입니다."


def hydrate_article_text(news_items: list[NewsItem]) -> list[NewsItem]:
    hydrated: list[NewsItem] = []
    for item in news_items:
        article_text = ""
        try:
            article_text = fetch_article_text(item.link)
        except Exception:
            article_text = ""
        hydrated.append(
            NewsItem(
                title=item.title,
                link=item.link,
                published=item.published,
                summary=item.summary,
                article_text=article_text,
                summary_lines=item.summary_lines,
            )
        )
    return hydrated


def prioritize_market_news(
    news_items: list[NewsItem],
    limit: int | None = None,
    strict_only: bool = False,
) -> list[NewsItem]:
    ranked = sorted(news_items, key=market_news_score, reverse=True)
    if limit is None:
        return ranked
    strict = [item for item in ranked if market_news_score(item) >= 4]
    if len(strict) >= limit:
        return strict[:limit]
    if strict_only:
        return strict
    return (strict + [item for item in ranked if item not in strict])[:limit]


def market_news_score(item: NewsItem) -> int:
    text = f"{item.title} {item.summary}".lower()
    score = 0
    priority_keywords = {
        "market": 4,
        "stocks": 4,
        "stock": 4,
        "shares": 3,
        "bond": 4,
        "yield": 4,
        "inflation": 5,
        "cpi": 5,
        "ppi": 5,
        "fed": 5,
        "federal reserve": 5,
        "powell": 5,
        "boj": 5,
        "bank of japan": 5,
        "yen": 3,
        "tariff": 5,
        "trade": 3,
        "war": 5,
        "attack": 4,
        "oil": 5,
        "crude": 5,
        "gold": 3,
        "bitcoin": 3,
        "crypto": 3,
        "chip": 4,
        "semiconductor": 4,
        "earnings": 3,
        "tesla": 2,
        "apple": 2,
        "coinbase": 2,
        "economy": 4,
        "recession": 4,
        "dollar": 4,
        "futures": 4,
        "treasury": 4,
        "volatility": 4,
        "vix": 4,
        "geopolitical": 4,
        "supply chain": 4,
    }
    penalty_keywords = {
        "medicare": -5,
        "retirement": -4,
        "social security": -5,
        "inherit": -4,
        "home down payment": -4,
        "buyer": -2,
        "plan?": -3,
        "what now": -2,
    }
    for keyword, weight in priority_keywords.items():
        if keyword in text:
            score += weight
    for keyword, weight in penalty_keywords.items():
        if keyword in text:
            score += weight
    if "reuters" in text:
        score += 2
    return score


def group_findings_by_event(findings: list[EventFinding]) -> list[tuple[str, list[EventFinding]]]:
    ordered_event_names: list[str] = []
    grouped: dict[str, list[EventFinding]] = {}
    for finding in findings:
        if finding.event_name not in grouped:
            grouped[finding.event_name] = []
            ordered_event_names.append(finding.event_name)
        grouped[finding.event_name].append(finding)
    return [(event_name, grouped[event_name]) for event_name in ordered_event_names]


def derive_background_from_title(title: str) -> str:
    lowered = title.lower()
    if "war" in lowered or "iran" in lowered:
        return "지정학 리스크가 확대되며 원자재와 운송 경로 불확실성이 다시 가격에 반영되는 구간입니다."
    if "inflation" in lowered:
        return "물가 지표 경계감이 금리 기대와 성장주 밸류에이션에 직접 연결됩니다."
    if "chip" in lowered or "semiconductor" in lowered:
        return "공급망과 수출 규제 이슈가 반도체 밸류체인 전반의 멀티플을 흔들 수 있습니다."
    return "해당 이슈가 개별 종목을 넘어 섹터 심리와 수급에도 번질 수 있는지 확인이 필요합니다."


def derive_market_impact_from_title(title: str) -> str:
    lowered = title.lower()
    if "apple" in lowered or "tesla" in lowered or "chip" in lowered:
        return "대형 기술주와 성장주 센티먼트에 직접 영향을 줄 가능성이 큽니다."
    if "crypto" in lowered or "coinbase" in lowered:
        return "가상자산과 고베타 자산의 위험선호 흐름을 자극할 수 있습니다."
    if "war" in lowered or "iran" in lowered:
        return "에너지, 방산, 항공, 해운이 가장 먼저 반응할 가능성이 큽니다."
    return "직접적인 종목 재료이면서도 지수 수급으로 번질지 여부를 같이 봐야 합니다."


def derive_watchpoint_from_title(title: str) -> str:
    lowered = title.lower()
    if "inflation" in lowered:
        return "향후 CPI, PPI, 장기금리 흐름"
    if "war" in lowered or "iran" in lowered:
        return "유가, 해상 운임, 안전자산 선호"
    if "chip" in lowered:
        return "재고 정상화, 수출 규제, 공급 차질"
    return "실적 가이던스와 자금 유입 강도"


def derive_next_step_from_title(title: str) -> str:
    lowered = title.lower()
    if "tesla" in lowered or "apple" in lowered:
        return "애널리스트 목표가 조정과 옵션 시장 변동성 확대 여부"
    if "war" in lowered or "iran" in lowered:
        return "주말 사이 지정학 헤드라인과 원자재 갭업 여부"
    if "chip" in lowered:
        return "장중 반도체 ETF와 대형 수출주의 상대 강도"
    return "다음 거래일의 거래대금과 업종별 순환매"


def infer_market_themes(news_items: list[NewsItem], findings: list[EventFinding]) -> list[str]:
    themes: list[str] = []
    if any(f.event_name == "war_conflict" for f in findings):
        themes.append("war-risk headlines")
    if any(f.event_name == "tariffs_trade" for f in findings):
        themes.append("tariff and trade friction")
    if any(f.event_name == "boj_rates" for f in findings):
        themes.append("BOJ rate sensitivity")
    titles = " ".join(item.title.lower() for item in news_items)
    if "inflation" in titles:
        themes.append("inflation data focus")
    if "chip" in titles or "semiconductor" in titles:
        themes.append("chip supply concern")
    if not themes:
        themes.append("broad positioning and risk appetite")
    return themes


def interpret_market_move(label: str, category: str, one_day_change_pct: float, themes: list[str]) -> str:
    direction = "강세" if one_day_change_pct > 0 else "약세"
    theme_text = ", ".join(themes[:2])
    if category == "Major Index":
        return f"{direction}는 {theme_text} 영향 아래 지수 리스크 선호가 재조정된 흐름으로 해석됩니다."
    if category == "FX":
        return f"{direction}는 달러 수요와 위험회피 심리가 맞물린 결과로 해석됩니다. 배경 테마는 {theme_text} 입니다."
    if category == "Commodity":
        return f"{direction}는 안전자산 수요와 실질금리 기대가 동시에 반영된 움직임입니다. 핵심 배경은 {theme_text} 입니다."
    if category == "Crypto":
        return f"{direction}는 투기적 위험선호 변화에 민감한 흐름입니다. 오늘은 {theme_text} 쪽 영향이 커 보입니다."
    if category == "KRW Bond Proxy":
        return f"{direction}는 국내 금리 기대와 안전자산 수요가 다시 가격에 반영된 결과입니다. 배경은 {theme_text} 입니다."
    return f"{direction}는 {theme_text} 영향을 받은 가격 조정으로 보입니다."


def build_market_interpretation_lines(market_snapshots: list[MarketSnapshot]) -> list[str]:
    by_abs_move = sorted(market_snapshots, key=lambda snapshot: abs(snapshot.one_day_change_pct), reverse=True)
    lines: list[str] = []
    for snapshot in by_abs_move[:5]:
        lines.append(
            f"{snapshot.label} {snapshot.one_day_change_pct:+.2f}%: {snapshot.interpretation}"
        )
    return lines


def build_global_market_briefing(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    lines: list[str] = []
    regime = infer_risk_regime(market_snapshots)
    trigger_assets = describe_top_movers(market_snapshots, categories={"Asia Index", "China/HK Index", "US Index", "Europe Index"})
    cross_asset = summarize_macro_assets(market_snapshots)
    backdrop = summarize_market_backdrop(findings)
    regional_gap = summarize_regional_gap(market_snapshots, findings)
    watchpoints = summarize_watchpoints(findings, market_snapshots)

    lines.append(f"요약: {regime} 장세입니다. 가장 크게 움직인 지수는 {trigger_assets} 입니다.")
    if regional_gap:
        lines.append(f"지역차: {regional_gap}")
    if cross_asset:
        lines.append(f"배경: {cross_asset}")
    if backdrop:
        lines.append(f"정세: {backdrop}")
    if watchpoints:
        lines.append(f"체크포인트: {watchpoints}")
    return lines[:4]

def infer_risk_regime(market_snapshots: list[MarketSnapshot]) -> str:
    equity_moves = [snapshot.one_day_change_pct for snapshot in market_snapshots if snapshot.category in {"US Index", "Asia Index", "China/HK Index", "Europe Index"}]
    vix = next((snapshot for snapshot in market_snapshots if snapshot.label == "VIX"), None)
    fx = next((snapshot for snapshot in market_snapshots if snapshot.label == "USD/KRW"), None)
    avg_move = sum(equity_moves) / len(equity_moves) if equity_moves else 0.0
    if avg_move <= -1.5 or (vix and vix.one_day_change_pct >= 15):
        return "위험회피가 강하게 우세한"
    if avg_move >= 1.0 and fx and fx.one_day_change_pct <= -0.5:
        return "위험선호가 살아나는"
    return "혼조지만 방어적으로 기운"


def describe_top_movers(market_snapshots: list[MarketSnapshot], categories: set[str]) -> str:
    selected = [snapshot for snapshot in market_snapshots if snapshot.category in categories]
    selected = sorted(selected, key=lambda snapshot: abs(snapshot.one_day_change_pct), reverse=True)[:3]
    return ", ".join(f"{snapshot.label} {snapshot.one_day_change_pct:+.2f}%" for snapshot in selected)


def summarize_macro_assets(market_snapshots: list[MarketSnapshot]) -> str:
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    parts: list[str] = []
    if "USD/KRW" in lookup:
        fx_move = lookup["USD/KRW"]
        parts.append(f"원달러가 {fx_move.one_day_change_pct:+.2f}% 움직여 외환 쪽 긴장도도 {_move_intensity_phrase(fx_move)}")
    if "Gold Futures" in lookup:
        gold_move = lookup["Gold Futures"]
        parts.append(f"금은 {gold_move.one_day_change_pct:+.2f}%로 {_move_context_phrase(gold_move)}")
    if "Bitcoin" in lookup:
        crypto_move = lookup["Bitcoin"]
        parts.append(f"비트코인은 {crypto_move.one_day_change_pct:+.2f}%로 {_move_context_phrase(crypto_move)}")
    if "VIX" in lookup:
        vix_move = lookup["VIX"]
        parts.append(f"VIX는 {vix_move.one_day_change_pct:+.2f}% 급등해 변동성 확대 신호가 {_move_intensity_phrase(vix_move)}")
    if not parts:
        return ""
    return ", ".join(parts) + "."


def summarize_market_backdrop(findings: list[EventFinding]) -> str:
    if not findings:
        return "특정 매크로 이벤트보다 전반적인 리스크 축소와 포지션 조정 성격이 강합니다."
    labels = []
    for finding in findings:
        definition = EVENT_DEFINITION_MAP.get(finding.event_name)
        if definition:
            labels.append(definition.display_name)
    if not labels:
        return ""
    return f"현재 헤드라인상으로는 {', '.join(labels)} 이슈가 배경에 있습니다."


def summarize_watchpoints(findings: list[EventFinding], market_snapshots: list[MarketSnapshot]) -> str:
    if any(finding.event_name == "war_conflict" for finding in findings):
        return "유가, 방산주, 해운주와 반도체 공급망 뉴스가 추가로 확산되는지 봐야 합니다."
    if any(finding.event_name == "tariffs_trade" for finding in findings):
        return "반도체, 자동차, 산업재처럼 대외노출 업종의 상대강도가 중요합니다."
    if any(finding.event_name == "fed_rates" for finding in findings) or any(finding.event_name == "inflation_macro" for finding in findings):
        return "미국 금리와 성장주, 원달러가 같은 방향으로 더 움직이는지 확인이 필요합니다."
    vix = next((snapshot for snapshot in market_snapshots if snapshot.label == "VIX"), None)
    if vix and vix.one_day_change_pct >= 15:
        return "변동성 급등이 하루짜리인지, 다음 세션에도 이어지는지 확인이 필요합니다."
    return "아시아 장 이후 유럽과 미국 선물이 같은 방향으로 따라가는지 확인이 필요합니다."


def summarize_regional_gap(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> str:
    asia = average_normalized_move(market_snapshots, {"Asia Index", "China/HK Index"})
    us = average_normalized_move(market_snapshots, {"US Index"})
    europe = average_normalized_move(market_snapshots, {"Europe Index"})
    futures = average_normalized_move(market_snapshots, {"Index Futures"})
    usdkrw = next((snapshot for snapshot in market_snapshots if snapshot.label == "USD/KRW"), None)
    if asia == 0.0 or us == 0.0:
        return ""
    if asia < us * 1.2:
        return ""

    messages = ["아시아 증시가 미국보다 더 크게 흔들리고 있습니다."]
    if futures and futures < asia:
        messages.append("미국 선물보다 아시아 현물 시장의 충격 반응이 더 과격한 상태입니다.")
    if usdkrw and usdkrw.one_day_change_pct >= 0.7:
        messages.append("원달러 상승이 겹치면서 한국과 일본의 외국인 수급 부담과 수입물가 부담이 동시에 커진 것으로 보입니다.")
    event_names = {finding.event_name for finding in findings}
    if "war_conflict" in event_names or "energy_supply" in event_names:
        messages.append("현재 감지된 지정학/에너지 이벤트가 아시아 제조업과 운송 민감 업종에 더 크게 반영되는 흐름입니다.")
    if "tariffs_trade" in event_names:
        messages.append("관세와 공급망 이슈가 중국, 한국, 일본의 수출주 할인율을 더 빠르게 키우는 것으로 보입니다.")
    if "boj_rates" in event_names:
        messages.append("BOJ 관련 금리·엔화 변수까지 겹치면 일본과 한국 자산이 추가 압력을 받을 수 있습니다.")
    if europe and europe >= us * 0.9:
        messages.append("유럽도 동반 약세지만 충격 강도는 아시아가 더 큽니다.")
    return " ".join(messages)


def average_normalized_move(market_snapshots: list[MarketSnapshot], categories: set[str]) -> float:
    selected = [normalized_move_size(snapshot) for snapshot in market_snapshots if snapshot.category in categories]
    if not selected:
        return 0.0
    return sum(selected) / len(selected)


def normalized_move_size(snapshot: MarketSnapshot) -> float:
    baseline = CATEGORY_MOVE_BASELINES.get(snapshot.category, 1.0)
    return abs(snapshot.one_day_change_pct) / baseline


def _move_intensity_phrase(snapshot: MarketSnapshot) -> str:
    normalized = normalized_move_size(snapshot)
    if normalized >= 2.0:
        return "평소 대비 크게 높아진 상태입니다"
    if normalized >= 1.0:
        return "평소보다 눈에 띄는 수준입니다"
    return "절대폭 자체는 크지 않지만 방향성은 확인되는 수준입니다"


def _move_context_phrase(snapshot: MarketSnapshot) -> str:
    normalized = normalized_move_size(snapshot)
    if normalized >= 1.5:
        return "해당 자산군 기준으로도 의미 있는 변동입니다"
    if normalized >= 1.0:
        return "평소보다 다소 큰 움직임입니다"
    return "절대폭은 제한적입니다"


def build_action_plan(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    actions: list[str] = []
    regime = infer_risk_regime(market_snapshots)
    if "위험회피" in regime:
        actions.append("[Risk] 지수 추종보다는 현금 비중과 손절 라인을 먼저 점검하고, 변동성 확대 구간에서는 포지션 크기를 평소보다 작게 가져가는 편이 좋습니다.")
    else:
        actions.append("[Risk] 지수 반등이 이어지는지 확인하면서 강한 업종 중심으로 선별 접근하는 편이 좋습니다.")

    if any(finding.event_name == "war_conflict" for finding in findings):
        actions.append("[Intraday] 방산, 에너지, 유가 민감주 반응을 먼저 보고 첫 반응 강도가 유지되는지 확인하는 편이 좋습니다.")
        actions.append("[1W] 한국 바스켓은 한화에어로스페이스, KAI, S-Oil, HMM, 대한항공처럼 수혜/피해 업종을 나눠서 추적하는 것이 좋습니다.")
        actions.append("[Do Not Chase] 전쟁 테마는 해운과 방산을 갭상승 구간에서 1주 이상 추격매수하지 않는 편이 낫습니다.")
    if any(finding.event_name == "tariffs_trade" for finding in findings):
        actions.append("[Intraday] 반도체, 자동차, 산업재처럼 대외노출 업종은 장 초반 상대약세가 확대되는지 먼저 확인해야 합니다.")
        actions.append("[1W] 한국 바스켓은 삼성전자, SK하이닉스, 현대차, LG전자, SKC처럼 수출주 중심으로 보는 편이 맞습니다.")
        actions.append("[Do Not Chase] 관세 이벤트에서는 미국 경기민감주 전반 확산보다 한국 수출주와 반도체 바스켓의 후속 반응을 우선 봐야 합니다.")
    if any(finding.event_name in {"fed_rates", "inflation_macro", "boj_rates"} for finding in findings):
        actions.append("[Intraday] 원달러와 장기금리 방향이 같은 쪽으로 더 움직이는지 확인한 뒤 성장주와 금융주 노출을 조정하는 편이 좋습니다.")
        actions.append("[1W] 한국 바스켓은 KB금융, 신한지주, 삼성전자, NAVER 같이 금리 민감도가 다른 종목군을 나눠서 보는 편이 좋습니다.")
        actions.append("[Do Not Chase] 정책 이벤트 직후에는 채권과 성장주를 같은 방향으로 기계적으로 추격하지 말고 1주 추세 확인이 필요합니다.")

    vix = next((snapshot for snapshot in market_snapshots if snapshot.label == "VIX"), None)
    if vix and vix.one_day_change_pct >= 15:
        actions.append("[Intraday] VIX 급등 구간이므로 첫 1시간 변동성 과열 여부를 보고 분할 대응하는 것이 안전합니다.")

    if not findings:
        actions.append("[1W] 특정 이벤트보다 전반적인 리스크 관리가 우선이므로, 거래대금이 붙는 업종과 그렇지 않은 업종을 구분해서 대응해야 합니다.")

    return dedupe_actions(actions)[:6]


def dedupe_actions(actions: list[str]) -> list[str]:
    seen: set[str] = set()
    deduped: list[str] = []
    for action in actions:
        if action in seen:
            continue
        seen.add(action)
        deduped.append(action)
    return deduped


def build_macro_environment_lines(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    lines: list[str] = []
    event_names = {finding.event_name for finding in findings}
    usdkrw = next((snapshot for snapshot in market_snapshots if snapshot.label == "USD/KRW"), None)
    oil = next((snapshot for snapshot in market_snapshots if snapshot.label == "WTI Crude Futures"), None)
    if "fed_rates" in event_names or "inflation_macro" in event_names:
        lines.append("금리와 물가 기대가 다시 시장 방향을 좌우하는 구간으로 해석됩니다.")
    elif "war_conflict" in event_names or "energy_supply" in event_names:
        lines.append("지정학과 에너지 가격이 거시환경의 핵심 변수로 시장을 압도하는 구간입니다.")
    else:
        lines.append("현재는 개별 종목보다 거시 변수와 위험선호 변화가 시장 방향에 더 큰 영향을 주는 구간입니다.")
    if usdkrw:
        lines.append(f"환율은 USD/KRW {usdkrw.one_day_change_pct:+.2f}%로 외국인 수급과 수입물가 부담을 같이 시사합니다.")
    if oil:
        lines.append(f"유가는 {oil.one_day_change_pct:+.2f}%로 인플레이션 재자극 가능성을 확인할 필요가 있습니다.")
    lines.append("고용, GDP, 중앙은행 발언 자체 데이터는 아직 직접 수집하지 않으므로 별도 캘린더 확인이 필요합니다.")
    return lines[:4]


def build_cross_asset_lines(market_snapshots: list[MarketSnapshot]) -> list[str]:
    lines: list[str] = []
    lookup = {snapshot.label: snapshot for snapshot in market_snapshots}
    if "Nasdaq" in lookup and "Gold Futures" in lookup:
        lines.append(
            f"성장주 대표인 Nasdaq {lookup['Nasdaq'].one_day_change_pct:+.2f}%와 금 {lookup['Gold Futures'].one_day_change_pct:+.2f}%를 함께 보면 안전자산 선호는 강하지만 금 추세는 제한적입니다."
        )
    if "USD/KRW" in lookup and "Bitcoin" in lookup:
        lines.append(
            f"달러 강세(USD/KRW {lookup['USD/KRW'].one_day_change_pct:+.2f}%)와 비트코인 {lookup['Bitcoin'].one_day_change_pct:+.2f}%를 비교하면 위험자산 선호는 약한 편입니다."
        )
    if "KODEX Korea Treasury 3Y" in lookup and "KODEX Korea Gov Bond 10Y" in lookup:
        lines.append(
            f"한국 채권 프록시는 3년물 {lookup['KODEX Korea Treasury 3Y'].one_day_change_pct:+.2f}%, 10년물 {lookup['KODEX Korea Gov Bond 10Y'].one_day_change_pct:+.2f}%로 금리 민감도가 더 장기물에 크게 반응하고 있습니다."
        )
    return lines[:3] or ["현재는 주식, 환율, 변동성 중심으로 리스크오프 신호가 확인됩니다."]


def build_positioning_lines(market_snapshots: list[MarketSnapshot]) -> list[str]:
    vix = next((snapshot for snapshot in market_snapshots if snapshot.label == "VIX"), None)
    lines: list[str] = []
    if vix:
        lines.append(f"VIX {vix.one_day_change_pct:+.2f}%는 옵션 헤지 수요와 포지셔닝 불안을 시사하는 프록시입니다.")
    return lines


def build_valuation_lines(findings: list[EventFinding]) -> list[str]:
    lines: list[str] = []
    if any(finding.event_name in {"fed_rates", "inflation_macro"} for finding in findings):
        lines.append("금리 민감 이벤트일수록 멀티플 설명력이 높아지므로 성장주의 밸류에이션 부담을 함께 체크해야 합니다.")
    if any(finding.event_name in {"war_conflict", "tariffs_trade"} for finding in findings):
        lines.append("관세나 지정학 충격 구간에서는 수출주와 경기민감주의 멀티플 축소가 먼저 나타나는지 확인하는 편이 좋습니다.")
    return lines[:2]


def build_earnings_lines(news_items: list[NewsItem]) -> list[str]:
    earnings_related = [
        item for item in news_items
        if any(keyword in f"{item.title} {item.summary}".lower() for keyword in ("earnings", "guidance", "revenue", "margin", "forecast"))
    ]
    if not earnings_related:
        return []
    return [
        "실적 관련 기사는 숫자 자체보다 컨센서스 대비 서프라이즈와 향후 가이던스 변화를 우선 해석해야 합니다.",
        f"현재 실적/가이던스 관련 헤드라인 수: {len(earnings_related)}",
    ]


def build_consensus_gap_lines(news_items: list[NewsItem], findings: list[EventFinding]) -> list[str]:
    lines: list[str] = []
    if findings:
        lines.append("이번처럼 거시 이벤트가 뚜렷한 날은 '좋은 회사'보다 '기대보다 덜 나빠질/더 좋아질 업종'을 찾는 접근이 더 유효합니다.")
    return lines[:1]


def build_scenario_lines(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    event_names = {finding.event_name for finding in findings}
    base = "기본 시나리오: 현재 리스크오프와 환율 부담이 단기적으로 유지되고, 아시아 수출주가 상대 약세를 이어가는 흐름입니다."
    bull = "낙관 시나리오: 미국 선물 약세가 진정되고 원달러 상승이 꺾이면 반도체와 대형 수출주가 빠르게 되돌릴 수 있습니다."
    bear = "비관 시나리오: 지정학·관세·정책 이벤트가 추가로 확대되면 변동성과 달러 강세가 한 단계 더 커질 수 있습니다."
    if "war_conflict" in event_names or "energy_supply" in event_names:
        bear = "비관 시나리오: 유가와 운송 이슈가 추가 악화되면 항공·해운·제조업 밸류에이션이 더 눌릴 수 있습니다."
    return [base, bull, bear]


def build_event_calendar_lines(findings: list[EventFinding]) -> list[str]:
    lines: list[str] = []
    event_names = {finding.event_name for finding in findings}
    if "fed_rates" in event_names or "inflation_macro" in event_names:
        lines.append("이번 국면에서는 CPI, PPI, FOMC, 연준 인사 발언 캘린더가 가장 중요합니다.")
    if "war_conflict" in event_names or "energy_supply" in event_names:
        lines.append("지정학 국면에서는 주말 뉴스, 원유 재고, OPEC 코멘트, 군사 충돌 업데이트가 단기 촉매입니다.")
    if "boj_rates" in event_names:
        lines.append("일본 금리 이벤트가 있으면 BOJ 회의와 엔화 변동 캘린더를 같이 봐야 합니다.")
    return lines[:3]


def build_risk_management_lines(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    lines = [
        "아이디어가 좋아 보여도 포트폴리오 내 비중, 섹터 쏠림, 유동성, 손절 기준을 먼저 정해야 합니다.",
    ]
    vix = next((snapshot for snapshot in market_snapshots if snapshot.label == "VIX"), None)
    if vix and vix.one_day_change_pct >= 15:
        lines.append("VIX 급등 국면이므로 평소보다 작은 사이즈와 짧은 의사결정 주기가 유리합니다.")
    if any(finding.event_name in {"war_conflict", "energy_supply"} for finding in findings):
        lines.append("전쟁/에너지 테마는 갭 상승 추격보다 눌림 혹은 단기 대응 위주가 리스크 관리 측면에서 낫습니다.")
    return lines[:3]


def build_structured_idea_lines(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    regime = infer_risk_regime(market_snapshots)
    lines = [
        f"무엇을 볼지: 현재는 {regime} 장세이므로 방산·에너지·환율 민감주와 대외노출 수출주의 상대강도를 같이 봅니다.",
        "왜 지금인지: 지수 급변과 변동성 확대가 동시에 나와 거시 이벤트가 개별 종목보다 우선하는 구간이기 때문입니다.",
        "촉매: 전쟁/관세/중앙은행 이벤트, 유가, 원달러, 미국 선물 방향",
        "틀리면 무엇이 깨지는지: 유가와 VIX가 빠르게 안정되고 원달러가 하락 전환하면 현재 리스크오프 가정이 약해집니다.",
        "목표/손절 기준: 추격매수보다 첫 반응 후 되돌림 범위와 이벤트 1주 후 상대성과를 기준으로 관리합니다.",
    ]
    return lines


def derive_similarity_point(case: HistoricalCase) -> str:
    lowered = f"{case.label} {case.note}".lower()
    if "ukraine" in lowered or "hamas" in lowered or "war" in lowered:
        return "공급망 충격, 에너지 가격 반응, 위험회피 심리가 동시에 확대됐다는 점이 현재 지정학 쇼크와 유사합니다."
    if "tariff" in lowered or "china" in lowered or "trade" in lowered:
        return "관세나 무역 마찰이 수출주와 제조업 밸류에이션을 함께 흔들었다는 점이 현재 사례와 유사합니다."
    if "boj" in lowered or "negative rates" in lowered or "ycc" in lowered:
        return "일본 금리 정책 변화가 환율과 글로벌 장기금리, 성장주 멀티플에 동시 영향을 줬다는 점이 유사합니다."
    if "fed" in lowered or "rate" in lowered or "dot plot" in lowered:
        return "정책금리 기대 변화가 할인율과 금융여건을 통해 성장주, 은행, 채권을 동시에 흔들었다는 점이 유사합니다."
    if "cpi" in lowered or "inflation" in lowered or "consumer prices" in lowered:
        return "물가 서프라이즈가 실질금리와 통화정책 기대를 재가격화하면서 주식과 채권 변동성을 키웠다는 점이 유사합니다."
    if "oil" in lowered or "saudi" in lowered or "supply" in lowered:
        return "에너지 공급 차질이 유가, 운송비, 인플레이션 기대를 함께 자극했다는 점이 현재 에너지 쇼크와 유사합니다."
    if "svb" in lowered or "credit suisse" in lowered or "liquidity" in lowered:
        return "유동성과 신용우려가 금융주 전반으로 빠르게 확산되며 안전자산 선호를 자극했다는 점이 유사합니다."
    return "거시 변수 변화가 특정 섹터에 빠르게 전이되며 1주 내 가격 재평가가 나타났다는 점이 유사합니다."
