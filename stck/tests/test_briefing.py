from datetime import UTC, datetime

from stck_briefing.calendar_events import extract_boj_dates, extract_fomc_dates, extract_month_day_year_dates, first_upcoming_date
from stck_briefing.briefing import build_headline_summary_lines, detect_event_findings, generate_markdown, prioritize_market_news
from stck_briefing.merged_note import detect_structural_trends, render_merged_market_note
from stck_briefing.review_note import extract_section_bullets, find_previous_merged_note, generate_review_note
from stck_briefing.models import MarketSnapshot
from stck_briefing.models import EventFinding, HistoricalCaseResult, NewsItem


def test_detect_event_findings_matches_tariff_news() -> None:
    items = [
        NewsItem(
            title="US tariff threat hits chip stocks",
            link="https://example.com/tariffs",
            published=None,
            summary="Semiconductor exporters are under pressure after a tariff headline.",
        )
    ]
    findings = detect_event_findings(items, include_history=False)
    assert len(findings) == 1
    assert findings[0].event_name == "tariffs_trade"
    assert "semiconductors" in findings[0].impacted_sectors


def test_generate_markdown_includes_top_headlines() -> None:
    items = [
        NewsItem(
            title="Sample headline",
            link="https://example.com/headline",
            published="Mon, 09 Mar 2026 09:00:00 GMT",
            summary="Summary",
        )
    ]
    markdown = generate_markdown(items, findings=[], market_snapshots=[])
    assert "# Morning Market Briefing" in markdown
    assert "Sample headline" in markdown


def test_generate_markdown_includes_market_snapshot() -> None:
    items = []
    snapshots = [
        MarketSnapshot(
            label="S&P 500",
            ticker="^GSPC",
            category="US Index",
            as_of_date="2026-03-09",
            last_close=6700.0,
            previous_close=6650.0,
            one_day_change_pct=0.75,
            five_day_change_pct=1.20,
            interpretation="강세는 위험선호 회복으로 해석됩니다.",
        )
    ]
    markdown = generate_markdown(items, findings=[], market_snapshots=snapshots)
    assert "## Global Market Pulse" in markdown
    assert "| US Index | S&P 500 (^GSPC)" in markdown


def test_build_headline_summary_lines_prefers_summary_over_title() -> None:
    item = NewsItem(
        title="Chip shortage fears rise",
        link="https://example.com/chips",
        published=None,
        summary="Analysts warned that export controls could squeeze near-term supply. Manufacturers may face margin pressure next quarter.",
    )
    lines = build_headline_summary_lines(item, finding=None)
    assert "export controls could squeeze near-term supply" in lines[0]


def test_build_headline_summary_lines_prefers_article_text_over_rss_summary() -> None:
    item = NewsItem(
        title="Gold rally extends",
        link="https://example.com/gold",
        published=None,
        summary="Brief rss summary.",
        article_text=(
            "Gold prices extended gains as investors moved into safe havens after tariff threats widened. "
            "Analysts said lower real-yield expectations also supported bullion demand."
        ),
    )
    lines = build_headline_summary_lines(item, finding=None)
    assert "investors moved into safe havens after tariff threats widened" in lines[0]


def test_prioritize_market_news_ranks_macro_headline_first() -> None:
    items = [
        NewsItem(
            title="Buyer's remorse with your Medicare plan",
            link="https://example.com/a",
            published=None,
            summary="Personal finance article.",
        ),
        NewsItem(
            title="Oil jumps as war risk rises and stocks slide",
            link="https://example.com/b",
            published=None,
            summary="Markets react to geopolitical shock.",
        ),
    ]
    ranked = prioritize_market_news(items)
    assert ranked[0].title == "Oil jumps as war risk rises and stocks slide"


def test_detect_event_findings_ranks_multiple_historical_cases_by_current_market(monkeypatch) -> None:
    items = [
        NewsItem(
            title="Oil jumps after missile attack escalates war risk",
            link="https://example.com/war",
            published=None,
            summary="Energy markets react to conflict and shipping risk.",
        )
    ]
    snapshots = [
        MarketSnapshot(
            label="WTI Crude Futures",
            ticker="CL=F",
            category="Commodity Futures",
            as_of_date="2026-03-09",
            last_close=95.0,
            previous_close=90.0,
            one_day_change_pct=5.56,
            five_day_change_pct=8.0,
        ),
        MarketSnapshot(
            label="VIX",
            ticker="^VIX",
            category="Volatility",
            as_of_date="2026-03-09",
            last_close=25.0,
            previous_close=21.0,
            one_day_change_pct=19.05,
            five_day_change_pct=22.0,
        ),
        MarketSnapshot(
            label="KOSPI",
            ticker="^KS11",
            category="Asia Index",
            as_of_date="2026-03-09",
            last_close=2500.0,
            previous_close=2550.0,
            one_day_change_pct=-1.96,
            five_day_change_pct=-2.4,
        ),
        MarketSnapshot(
            label="S&P 500 Futures",
            ticker="ES=F",
            category="Index Futures",
            as_of_date="2026-03-09",
            last_close=5000.0,
            previous_close=5050.0,
            one_day_change_pct=-0.99,
            five_day_change_pct=-1.1,
        ),
    ]

    monkeypatch.setattr("stck_briefing.briefing.fetch_one_week_price_move", lambda event_date, ticker: None)
    findings = detect_event_findings(items, include_history=True, market_snapshots=snapshots)

    assert findings
    assert findings[0].event_name == "war_conflict"
    assert len(findings[0].historical_results) >= 2
    assert findings[0].historical_results[0].label in {
        "Russia invaded Ukraine",
        "Israel-Hamas war market open",
    }
    assert findings[0].historical_results[0].similarity_score >= findings[0].historical_results[1].similarity_score


def test_render_merged_market_note_includes_analogs_and_action_plan() -> None:
    news_items = [
        NewsItem(
            title="Conflict pushes oil higher",
            link="https://example.com/conflict",
            published=None,
            summary="Summary",
            summary_lines=("핵심: 유가 급등", "배경: 공급 우려", "시장영향: 에너지와 방산"),
        )
    ]
    findings = [
        EventFinding(
            event_name="war_conflict",
            headline="Conflict pushes oil higher",
            link="https://example.com/conflict",
            historical_results=(
                HistoricalCaseResult(
                    label="Russia invaded Ukraine",
                    event_date="2022-02-24",
                    note="Oil spike and broad risk-off move.",
                    similarity_point="유가와 위험회피가 동시에 확대됐습니다.",
                    price_moves=(),
                    similarity_score=3.2,
                    similarity_reasons=("유가 급등", "VIX 상승"),
                ),
            ),
        )
    ]
    snapshots = [
        MarketSnapshot(
            label="KOSPI",
            ticker="^KS11",
            category="Asia Index",
            as_of_date="2026-03-09",
            last_close=2500.0,
            previous_close=2550.0,
            one_day_change_pct=-1.96,
            five_day_change_pct=-2.4,
        ),
        MarketSnapshot(
            label="S&P 500 Futures",
            ticker="ES=F",
            category="Index Futures",
            as_of_date="2026-03-09",
            last_close=5000.0,
            previous_close=5050.0,
            one_day_change_pct=-0.99,
            five_day_change_pct=-1.1,
        ),
        MarketSnapshot(
            label="WTI Crude Futures",
            ticker="CL=F",
            category="Commodity Futures",
            as_of_date="2026-03-09",
            last_close=95.0,
            previous_close=90.0,
            one_day_change_pct=5.56,
            five_day_change_pct=8.0,
        ),
        MarketSnapshot(
            label="USD/KRW",
            ticker="KRW=X",
            category="FX",
            as_of_date="2026-03-09",
            last_close=1490.0,
            previous_close=1480.0,
            one_day_change_pct=0.68,
            five_day_change_pct=1.8,
        ),
        MarketSnapshot(
            label="VIX",
            ticker="^VIX",
            category="Volatility",
            as_of_date="2026-03-09",
            last_close=25.0,
            previous_close=21.0,
            one_day_change_pct=19.05,
            five_day_change_pct=22.0,
        ),
    ]
    themes = []
    markdown = render_merged_market_note(news_items, findings, snapshots, themes, [], datetime(2026, 3, 9, tzinfo=UTC))
    assert "## Similar analogs" in markdown
    assert "## Structural trends" in markdown
    assert "## Event calendar" in markdown
    assert "## Watchlist" in markdown
    assert "상승 후보:" in markdown
    assert "하락/주의 후보:" in markdown
    assert "`war_conflict` 관점에서 보면 가장 가까운 과거 국면은" in markdown
    assert "WTI Crude Futures (+5.56%)" in markdown
    assert "S&P 500 Futures (-0.99%)" in markdown
    assert "Russia invaded Ukraine" in markdown
    assert "## Action plan" in markdown


def test_detect_structural_trends_finds_ai_and_obesity_themes() -> None:
    news_items = [
        NewsItem(
            title="AI datacenter spending boosts GPU demand",
            link="https://example.com/ai",
            published=None,
            summary="Cloud companies raise AI server capex and GPU demand outlook.",
        ),
        NewsItem(
            title="Weight-loss drug demand accelerates for Eli Lilly and Novo Nordisk",
            link="https://example.com/glp1",
            published=None,
            summary="GLP-1 adoption expands as obesity treatment demand rises.",
        ),
    ]
    themes = detect_structural_trends(news_items)
    names = {theme.theme_name for theme in themes}
    assert "ai_infra" in names
    assert "obesity_drugs" in names


def test_calendar_date_helpers_extract_and_pick_next_date() -> None:
    text = "CPI release dates: March 12, 2026 and April 10, 2026. FOMC on March 18, 2026."
    dates = extract_month_day_year_dates(text)
    assert "March 12, 2026" in dates
    assert "April 10, 2026" in dates
    assert first_upcoming_date(dates, datetime(2026, 3, 13, tzinfo=UTC)) == "March 18, 2026"


def test_fomc_and_boj_extractors_parse_range_dates() -> None:
    fomc_text = "2026 FOMC Meetings Jan/Feb 27-28 Mar 17-18 Apr/May 28-29 2027"
    boj_text = "2026 Mar. 18-19 Apr. 30-May 1 Jun. 16-17 2027"
    fomc_dates = extract_fomc_dates(fomc_text, 2026)
    boj_dates = extract_boj_dates(boj_text, 2026)
    assert fomc_dates[0].strftime("%B %d, %Y") == "February 28, 2026"
    assert boj_dates[0].strftime("%B %d, %Y") == "March 19, 2026"


def test_generate_review_note_uses_previous_action_plan(tmp_path) -> None:
    previous = tmp_path / "merged_market_note_20260308.md"
    previous.write_text(
        "# Morning Market Note\n\n## One-line take\n\n- 전일은 risk-off 였습니다.\n\n## Action plan\n\n- `[1W]` 원달러와 미국 선물 안정이 확인될 때만 대형 수출주 반등을 추적합니다.\n\n## Risk factors\n\n- 미국 선물 약세가 빠르게 축소되면 뷰가 흔들릴 수 있습니다.\n",
        encoding="utf-8",
    )
    found = find_previous_merged_note(str(tmp_path), datetime(2026, 3, 9, tzinfo=UTC))
    assert found == previous
    snapshots = [
        MarketSnapshot(
            label="USD/KRW",
            ticker="KRW=X",
            category="FX",
            as_of_date="2026-03-09",
            last_close=1490.0,
            previous_close=1480.0,
            one_day_change_pct=0.68,
            five_day_change_pct=1.8,
        ),
        MarketSnapshot(
            label="S&P 500 Futures",
            ticker="ES=F",
            category="Index Futures",
            as_of_date="2026-03-09",
            last_close=5000.0,
            previous_close=5050.0,
            one_day_change_pct=-0.99,
            five_day_change_pct=-1.1,
        ),
    ]
    review = generate_review_note(previous.read_text(encoding="utf-8"), snapshots, [], datetime(2026, 3, 9, tzinfo=UTC))
    assert "## Action plan review" in review
    assert "미국 선물 낙폭이 아직 충분히 줄지 않았습니다." in review
    assert extract_section_bullets(previous.read_text(encoding="utf-8"), "Action plan")
