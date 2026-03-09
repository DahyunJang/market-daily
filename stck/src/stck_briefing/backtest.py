from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import yfinance as yf

from .config import DEFAULT_OUTPUT_DIR, TICKER_DISPLAY_NAMES


@dataclass(frozen=True)
class BacktestEvent:
    slug: str
    event_date: str
    label: str
    action_plan: tuple[str, ...]
    favored_tickers: tuple[str, ...]
    avoid_tickers: tuple[str, ...]


BACKTEST_EVENTS: tuple[BacktestEvent, ...] = (
    BacktestEvent(
        slug="boj_hike_2024",
        event_date="2024-07-31",
        label="BOJ rate hike and YCC normalization",
        action_plan=(
            "일본 금리 정상화는 글로벌 금리와 엔화 변동성을 자극하므로 금융주와 환율 민감주를 먼저 확인",
            "장기채와 성장주는 보수적으로 접근",
            "한국 금융주와 자동차의 상대강도를 같이 본다",
        ),
        favored_tickers=("105560.KS", "055550.KS", "005380.KS"),
        avoid_tickers=("TLT", "QQQ", "035420.KS"),
    ),
    BacktestEvent(
        slug="fed_cut_2024",
        event_date="2024-09-18",
        label="Fed 50bp cut",
        action_plan=(
            "금리 인하 초반에는 장기채와 성장주 우위 여부를 확인",
            "한국 대형 성장주와 인터넷도 동조하는지 본다",
            "은행주는 상대약세 가능성을 염두에 둔다",
        ),
        favored_tickers=("TLT", "QQQ", "005930.KS", "035420.KS"),
        avoid_tickers=("KRE", "105560.KS", "055550.KS"),
    ),
    BacktestEvent(
        slug="trump_election_2024",
        event_date="2024-11-06",
        label="Trump election win",
        action_plan=(
            "달러 강세와 금리 상승을 우선 확인",
            "미국 경기민감주와 금융주는 상대강도 확인 대상",
            "한국 수출주는 관세 우려가 재부각되는지 점검",
        ),
        favored_tickers=("KRE", "CAT", "005380.KS"),
        avoid_tickers=("TLT", "005930.KS", "000660.KS"),
    ),
    BacktestEvent(
        slug="reciprocal_tariffs_2025",
        event_date="2025-04-02",
        label="Trump reciprocal tariffs announcement",
        action_plan=(
            "관세 확대 시점에는 반도체와 자동차 등 대외노출 업종을 보수적으로 본다",
            "변동성 확대와 달러 강세 여부를 우선 확인",
            "한국 수출주와 미국 반도체의 1주 추세까지 본다",
        ),
        favored_tickers=("^VIX", "KRW=X"),
        avoid_tickers=("MU", "005930.KS", "000660.KS", "005380.KS"),
    ),
    BacktestEvent(
        slug="trump_tariff_loss_2026",
        event_date="2026-02-20",
        label="Trump tariff lawsuit loss",
        action_plan=(
            "관세 완화 수혜가 큰 한국 수출주와 반도체를 우선 확인",
            "미국 경기민감주는 확산보다 선별 접근",
            "원달러 하락 여부를 함께 확인",
        ),
        favored_tickers=("005930.KS", "000660.KS", "005380.KS", "MU", "FDX"),
        avoid_tickers=("CAT", "^VIX"),
    ),
    BacktestEvent(
        slug="iran_war_outbreak_2025",
        event_date="2025-06-13",
        label="Iran war outbreak",
        action_plan=(
            "당일은 에너지와 방산 상대강도를 우선 확인",
            "항공과 운송은 방어적으로 접근",
            "해운과 방산은 1주 이상 추격매수하지 않음",
        ),
        favored_tickers=("CL=F", "XOM", "LMT", "012450.KS"),
        avoid_tickers=("UAL", "003490.KS", "ZIM", "011200.KS"),
    ),
    BacktestEvent(
        slug="fed_chair_nomination_2026",
        event_date="2026-01-30",
        label="New Fed chair nomination",
        action_plan=(
            "성장주보다 금융주 상대강도 확인",
            "장기채와 원달러 반응을 함께 관찰",
            "한국 금융주도 동조 여부 점검",
        ),
        favored_tickers=("KRE", "105560.KS", "055550.KS"),
        avoid_tickers=("QQQ", "^IXIC"),
    ),
    BacktestEvent(
        slug="china_tariff_implementation_2024",
        event_date="2024-09-27",
        label="China tariff implementation",
        action_plan=(
            "대외노출 한국 수출주와 반도체는 보수적으로 접근",
            "관세 수혜보다 공급망 충격 리스크를 우선 반영",
            "환율이 재상승하는지 확인",
        ),
        favored_tickers=("CAT",),
        avoid_tickers=("005930.KS", "000660.KS", "005380.KS", "MU", "FDX"),
    ),
)


def build_backtest_report(output_dir: str = DEFAULT_OUTPUT_DIR) -> Path:
    markdown = generate_backtest_markdown()
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "action_plan_backtest.md"
    path.write_text(markdown, encoding="utf-8")
    return path


def generate_backtest_markdown() -> str:
    lines = [
        "# Action Plan Backtest",
        "",
        f"- Generated at: {datetime.now(UTC).astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}",
        "",
    ]
    for event in BACKTEST_EVENTS:
        lines.extend(render_event_backtest(event))
        lines.append("")
    return "\n".join(lines)


def render_event_backtest(event: BacktestEvent) -> list[str]:
    lines = [
        f"## {event.label}",
        "",
        f"- Event date: {event.event_date}",
        "- Action plan:",
    ]
    for action in event.action_plan:
        lines.append(f"  - {action}")

    favored = evaluate_group(event.event_date, event.favored_tickers)
    avoided = evaluate_group(event.event_date, event.avoid_tickers)

    lines.extend(
        [
            "",
            "### Favored basket",
            "",
            *render_group(favored),
            "",
            "### Avoid basket",
            "",
            *render_group(avoided),
            "",
            f"- Verdict: {judge_event(favored, avoided)}",
            f"- Improvement: {suggest_improvement(event, favored, avoided)}",
        ]
    )
    return lines


def evaluate_group(event_date: str, tickers: tuple[str, ...]) -> list[tuple[str, str, float | None, float | None]]:
    results: list[tuple[str, str, float | None, float | None]] = []
    for ticker in tickers:
        perf = fetch_perf(event_date, ticker)
        results.append(
            (
                TICKER_DISPLAY_NAMES.get(ticker, ticker),
                ticker,
                None if perf is None else perf["d0"],
                None if perf is None else perf["w1"],
            )
        )
    return results


def fetch_perf(event_date: str, ticker: str) -> dict[str, float] | None:
    start = pd.Timestamp(event_date) - pd.Timedelta(days=5)
    end = pd.Timestamp(event_date) + pd.Timedelta(days=14)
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
    event_slice = closes.loc[closes.index >= pd.Timestamp(event_date)]
    if event_slice.empty:
        return None
    d0 = event_slice.index[0]
    p0 = float(event_slice.iloc[0])
    prev_slice = closes.loc[closes.index < d0]
    prev = float(prev_slice.iloc[-1]) if not prev_slice.empty else p0
    week_slice = closes.loc[closes.index >= d0 + pd.Timedelta(days=7)]
    p7 = float(week_slice.iloc[0]) if not week_slice.empty else float(closes.iloc[-1])
    return {"d0": round((p0 / prev - 1) * 100, 2), "w1": round((p7 / p0 - 1) * 100, 2)}


def render_group(results: list[tuple[str, str, float | None, float | None]]) -> list[str]:
    lines: list[str] = []
    for name, ticker, d0, w1 in results:
        d0_text = "n/a" if d0 is None else f"{d0:+.2f}%"
        w1_text = "n/a" if w1 is None else f"{w1:+.2f}%"
        lines.append(f"- {name} ({ticker}): 당일 {d0_text}, 1주 {w1_text}")
    return lines


def judge_event(
    favored: list[tuple[str, str, float | None, float | None]],
    avoided: list[tuple[str, str, float | None, float | None]],
) -> str:
    favored_w1 = average([item[3] for item in favored if item[3] is not None])
    avoided_w1 = average([item[3] for item in avoided if item[3] is not None])
    if favored_w1 is None or avoided_w1 is None:
        return "판정 보류"
    if favored_w1 > avoided_w1:
        return f"액션플랜 유효. 선호 바스켓 1주 평균 {favored_w1:+.2f}%, 회피 바스켓 {avoided_w1:+.2f}%"
    return f"액션플랜 미흡. 선호 바스켓 1주 평균 {favored_w1:+.2f}%, 회피 바스켓 {avoided_w1:+.2f}%"


def suggest_improvement(
    event: BacktestEvent,
    favored: list[tuple[str, str, float | None, float | None]],
    avoided: list[tuple[str, str, float | None, float | None]],
) -> str:
    favored_w1 = average([item[3] for item in favored if item[3] is not None])
    avoided_w1 = average([item[3] for item in avoided if item[3] is not None])
    if favored_w1 is None or avoided_w1 is None:
        return "데이터 부족"
    if event.slug == "iran_war_outbreak_2025":
        return "전쟁 초반 수혜 업종은 당일 반응형과 1주 추세형을 분리해야 합니다."
    if event.slug in {"trump_tariff_loss_2026", "china_tariff_implementation_2024"}:
        return "관세 이벤트는 미국보다 한국 수출주와 반도체 바스켓 비중을 더 높여 평가하는 편이 낫습니다."
    if event.slug == "fed_chair_nomination_2026":
        return "금융주 우위는 유지하되 원달러와 장기채 방향을 함께 체크하는 조건문이 필요합니다."
    if favored_w1 <= avoided_w1:
        return "보유 기간과 추격 금지 조건을 더 명확히 나눌 필요가 있습니다."
    return "현 구조 유지 가능"


def average(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)
