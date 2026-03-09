from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class NewsItem:
    title: str
    link: str
    published: str | None
    summary: str
    article_text: str = ""
    summary_lines: tuple[str, ...] = ()


@dataclass(frozen=True)
class PriceMove:
    ticker: str
    display_name: str
    start_date: str
    end_date: str
    start_close: float
    end_close: float

    @property
    def one_week_return_pct(self) -> float:
        return ((self.end_close / self.start_close) - 1.0) * 100.0


@dataclass(frozen=True)
class HistoricalCaseResult:
    label: str
    event_date: str
    note: str
    similarity_point: str
    price_moves: tuple[PriceMove, ...]
    similarity_score: float = 0.0
    similarity_reasons: tuple[str, ...] = ()


@dataclass(frozen=True)
class EventFinding:
    event_name: str
    headline: str
    link: str
    trigger_summary: str = ""
    matched_keywords: tuple[str, ...] = ()
    impacted_sectors: tuple[str, ...] = ()
    rationale: str = ""
    historical_results: tuple[HistoricalCaseResult, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class ThemeFinding:
    theme_name: str
    display_name: str
    rationale: str
    why_now: str
    matched_headlines: tuple[str, ...] = ()
    watchlist_up: tuple[str, ...] = ()
    watchlist_down: tuple[str, ...] = ()


@dataclass(frozen=True)
class MarketSnapshot:
    label: str
    ticker: str
    category: str
    as_of_date: str
    last_close: float
    previous_close: float
    one_day_change_pct: float
    five_day_change_pct: float
    interpretation: str = ""


@dataclass(frozen=True)
class ShockAnalysis:
    is_shock: bool
    trigger_summary: str
    trigger_assets: tuple[str, ...]
    dominant_moves: tuple[str, ...]


@dataclass(frozen=True)
class CalendarEvent:
    name: str
    event_date: str
    source: str
    watchpoint: str
