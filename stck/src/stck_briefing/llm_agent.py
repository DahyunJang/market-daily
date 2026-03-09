from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import UTC, datetime

from openai import OpenAI

from .briefing import fetch_yahoo_finance_news
from .config import DEFAULT_OUTPUT_DIR, FUTURES_SYMBOLS, MARKET_SYMBOLS
from .models import NewsItem
from .briefing import write_briefing
import yfinance as yf


@dataclass(frozen=True)
class AssetMove:
    label: str
    ticker: str
    category: str
    as_of_date: str
    last_close: float
    one_day_change_pct: float
    five_day_change_pct: float


def fetch_asset_moves() -> list[AssetMove]:
    symbols = list(FUTURES_SYMBOLS) + list(MARKET_SYMBOLS)
    moves: list[AssetMove] = []
    for label, ticker, category in symbols:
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
        prev_close = float(closes.iloc[-2])
        first_close = float(closes.iloc[0])
        last_close = float(closes.iloc[-1])
        moves.append(
            AssetMove(
                label=label,
                ticker=ticker,
                category=category,
                as_of_date=last_idx.strftime("%Y-%m-%d"),
                last_close=last_close,
                one_day_change_pct=((last_close / prev_close) - 1.0) * 100.0,
                five_day_change_pct=((last_close / first_close) - 1.0) * 100.0,
            )
        )
    return moves


def build_llm_briefing(limit: int = 15, model: str = "gpt-4o-mini") -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing OpenAI configuration: OPENAI_API_KEY")

    news_items = fetch_yahoo_finance_news(limit=limit)
    asset_moves = fetch_asset_moves()
    client = OpenAI(api_key=api_key)
    prompt = _build_prompt(news_items, asset_moves)
    response = client.responses.create(
        model=model,
        input=prompt,
    )
    content = response.output_text.strip()
    if not content:
        raise RuntimeError("LLM returned empty briefing output.")
    return content


def generate_and_write_llm_briefing(
    limit: int = 15,
    model: str = "gpt-4o-mini",
    output_dir: str = DEFAULT_OUTPUT_DIR,
) -> tuple[str, str]:
    markdown = build_llm_briefing(limit=limit, model=model)
    path = write_briefing(markdown, output_dir=output_dir, generated_at=datetime.now(UTC))
    return markdown, str(path)


def _build_prompt(news_items: list[NewsItem], asset_moves: list[AssetMove]) -> str:
    payload = {
        "task": (
            "Create a morning market briefing in Korean as Markdown. "
            "Judge whether there is a market shock primarily from asset moves, especially index futures, "
            "and only then use Yahoo Finance headlines to infer the likely event or catalyst. "
            "Do not use keyword matching as the primary trigger. "
            "Include a market snapshot table, a short interpretation for each major move, "
            "top headlines with 5 bullet summary lines each, and a market shock section. "
            "If a market shock is detected, explain which moves triggered it, infer the likely catalyst from the headlines, "
            "name impacted sectors, and provide 2-3 similar historical cases with one-week price follow-through examples if the data suggests it. "
            "If historical cases are uncertain, say that explicitly instead of fabricating details."
        ),
        "output_requirements": [
            "Write in Korean.",
            "Use Markdown headings and a Markdown table for market snapshot.",
            "Headlines should be markdown hyperlinks.",
            "Use the provided asset moves as the primary evidence for shock detection.",
            "Be explicit about uncertainty.",
        ],
        "generated_at": datetime.now(UTC).isoformat(),
        "asset_moves": [
            {
                "label": move.label,
                "ticker": move.ticker,
                "category": move.category,
                "as_of_date": move.as_of_date,
                "last_close": round(move.last_close, 4),
                "one_day_change_pct": round(move.one_day_change_pct, 2),
                "five_day_change_pct": round(move.five_day_change_pct, 2),
            }
            for move in asset_moves
        ],
        "news_items": [
            {
                "title": item.title,
                "link": item.link,
                "published": item.published,
                "summary": item.summary,
            }
            for item in news_items
        ],
    }
    return json.dumps(payload, ensure_ascii=False)
