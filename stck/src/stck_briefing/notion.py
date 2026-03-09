from __future__ import annotations

import os
from dataclasses import dataclass
import re

import requests

from .briefing import (
    build_action_plan,
    build_consensus_gap_lines,
    build_cross_asset_lines,
    build_earnings_lines,
    build_event_calendar_lines,
    build_global_market_briefing,
    build_macro_environment_lines,
    build_positioning_lines,
    build_risk_management_lines,
    build_scenario_lines,
    build_structured_idea_lines,
    build_valuation_lines,
    group_findings_by_event,
)
from .config import EVENT_DEFINITIONS
from .models import EventFinding, MarketSnapshot, NewsItem


NOTION_API_BASE = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"
EVENT_DEFINITION_MAP = {definition.name: definition for definition in EVENT_DEFINITIONS}


@dataclass(frozen=True)
class NotionConfig:
    api_key: str
    parent_page_id: str


def load_notion_config() -> NotionConfig:
    api_key = os.getenv("NOTION_API_KEY")
    parent_page_id = os.getenv("NOTION_PARENT_PAGE_ID")
    if not api_key or not parent_page_id:
        missing = []
        if not api_key:
            missing.append("NOTION_API_KEY")
        if not parent_page_id:
            missing.append("NOTION_PARENT_PAGE_ID")
        raise RuntimeError(f"Missing Notion configuration: {', '.join(missing)}")
    return NotionConfig(api_key=api_key, parent_page_id=parent_page_id)


def create_notion_page(
    title: str,
    markdown: str,
    market_snapshots: list[MarketSnapshot],
    news_items: list[NewsItem],
    findings: list[EventFinding],
    config: NotionConfig | None = None,
) -> str:
    config = config or load_notion_config()
    payload = {
        "parent": {"type": "page_id", "page_id": config.parent_page_id},
        "properties": {
            "title": {
                "title": [
                    {
                        "type": "text",
                        "text": {"content": title},
                    }
                ]
            }
        },
    }
    response = requests.post(
        f"{NOTION_API_BASE}/pages",
        headers=_build_headers(config.api_key),
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    append_page_blocks(
        page_id=data["id"],
        blocks=build_briefing_blocks(markdown, market_snapshots, news_items, findings),
        config=config,
    )
    return data["url"]


def create_markdown_notion_page(title: str, markdown: str, config: NotionConfig | None = None) -> str:
    config = config or load_notion_config()
    payload = {
        "parent": {"type": "page_id", "page_id": config.parent_page_id},
        "properties": {
            "title": {
                "title": [
                    {
                        "type": "text",
                        "text": {"content": title},
                    }
                ]
            }
        },
    }
    response = requests.post(
        f"{NOTION_API_BASE}/pages",
        headers=_build_headers(config.api_key),
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    append_page_blocks(
        page_id=data["id"],
        blocks=markdown_to_notion_blocks(markdown),
        config=config,
    )
    return data["url"]


def append_page_blocks(page_id: str, blocks: list[dict], config: NotionConfig) -> None:
    response = requests.patch(
        f"{NOTION_API_BASE}/blocks/{page_id}/children",
        headers=_build_headers(config.api_key),
        json={"children": blocks[:100]},
        timeout=30,
    )
    response.raise_for_status()


def build_briefing_blocks(
    markdown: str,
    market_snapshots: list[MarketSnapshot],
    news_items: list[NewsItem],
    findings: list[EventFinding],
) -> list[dict]:
    blocks: list[dict] = [
        _paragraph_block("Source: Yahoo Finance RSS, Yahoo market data"),
        _heading_block("heading_2", "Global Market Pulse"),
        _market_snapshot_table_block(market_snapshots),
    ]
    for line in _global_market_briefing_lines(market_snapshots, findings):
        blocks.insert(2, _bulleted_block(line))
    blocks.extend(_section_blocks("Macro Environment Check", build_macro_environment_lines(market_snapshots, findings)))
    blocks.extend(_section_blocks("Cross-Asset Check", build_cross_asset_lines(market_snapshots)))
    blocks.extend(_section_blocks("Positioning And Flow Check", build_positioning_lines(market_snapshots)))
    blocks.extend(_section_blocks("Valuation Check", build_valuation_lines(findings)))
    blocks.extend(_section_blocks("Earnings And Guidance Lens", build_earnings_lines(news_items)))
    blocks.extend(_section_blocks("Consensus Gap Check", build_consensus_gap_lines(news_items, findings)))
    blocks.extend(_section_blocks("Scenario Analysis", build_scenario_lines(market_snapshots, findings)))
    blocks.extend(_section_blocks("Event Calendar Watch", build_event_calendar_lines(findings)))
    blocks.extend(_section_blocks("Risk Management", build_risk_management_lines(market_snapshots, findings)))
    blocks.append(_heading_block("heading_2", "Top Yahoo Finance Headlines"))
    finding_map = {finding.headline: finding for finding in findings}
    for item in news_items:
        blocks.append(_heading_with_link_block(item.title, item.link))
        if item.published:
            blocks.append(_paragraph_block(f"Published: {item.published}"))
        for line in item.summary_lines:
            blocks.append(_bulleted_block(line))
        if item.title in finding_map:
            finding = finding_map[item.title]
            blocks.append(_paragraph_block(f"Most impacted sectors: {', '.join(finding.impacted_sectors)}"))
    blocks.append(_heading_block("heading_2", "Market Shock Events"))
    if not findings:
        blocks.append(_paragraph_block("No war, tariff, or BOJ-related shock headlines matched the configured rules today."))
    for event_name, event_findings in group_findings_by_event(findings):
        definition = EVENT_DEFINITION_MAP.get(event_name)
        display_name = definition.display_name if definition else event_name
        blocks.append(_heading_block("heading_3", f"{display_name} ({event_name})"))
        if definition:
            blocks.append(_bulleted_block(f"Ongoing context: {definition.ongoing_context}"))
        blocks.append(_bulleted_block(f"Impacted sectors: {', '.join(event_findings[0].impacted_sectors)}"))
        blocks.append(_bulleted_block(f"Why: {event_findings[0].rationale}"))
        matched = sorted({keyword for finding in event_findings for keyword in finding.matched_keywords})
        if matched:
            blocks.append(_bulleted_block(f"Yahoo keywords: {', '.join(matched)}"))
        for finding in event_findings:
            blocks.append(_heading_with_link_block(finding.headline, finding.link, level="heading_3"))
        for historical in event_findings[0].historical_results:
            blocks.append(
                _paragraph_block(
                    f"{historical.event_date} | {historical.label} | 유사도 {historical.similarity_score:.1f} | {historical.note}"
                )
            )
            blocks.append(_bulleted_block(f"Similar point: {historical.similarity_point}"))
            if historical.similarity_reasons:
                blocks.append(_bulleted_block(f"Why this matches now: {' / '.join(historical.similarity_reasons)}"))
            for move in historical.price_moves:
                blocks.append(
                    _bulleted_block(
                        f"{move.display_name} ({move.ticker}): {move.start_date} close {move.start_close:.2f} -> "
                        f"{move.end_date} close {move.end_close:.2f} ({move.one_week_return_pct:+.2f}%)"
                    )
                )
    blocks.append(_heading_block("heading_2", "Action Plan"))
    for action in build_action_plan(market_snapshots, findings):
        blocks.append(_bulleted_block(action))
    blocks.extend(_section_blocks("Structured Idea", build_structured_idea_lines(market_snapshots, findings)))
    return blocks[:100]


def markdown_to_notion_blocks(markdown: str) -> list[dict]:
    blocks: list[dict] = []
    for raw_line in markdown.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("# "):
            blocks.append(_heading_block("heading_1", stripped[2:]))
            continue
        if stripped.startswith("## "):
            blocks.append(_heading_block("heading_2", stripped[3:]))
            continue
        if stripped.startswith("### "):
            blocks.append(_heading_block("heading_3", stripped[4:]))
            continue
        if stripped.startswith("- "):
            blocks.append(_bulleted_rich_block(_rich_text_from_markdown(stripped[2:])))
            continue
        if stripped.startswith("|") and stripped.endswith("|"):
            continue
        blocks.append(_paragraph_rich_block(_rich_text_from_markdown(stripped)))
    return blocks[:100]


def _build_headers(api_key: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Notion-Version": NOTION_VERSION,
    }


def _heading_block(kind: str, content: str) -> dict:
    return {
        "object": "block",
        "type": kind,
        kind: {"rich_text": [_text_obj(content[:1900])]},
    }


def _paragraph_block(content: str) -> dict:
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {"rich_text": [_text_obj(content[:1900])]},
    }


def _bulleted_block(content: str) -> dict:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": [_text_obj(content[:1900])]},
    }


def _heading_with_link_block(content: str, url: str, level: str = "heading_3") -> dict:
    return {
        "object": "block",
        "type": level,
        level: {"rich_text": [_text_obj(content[:1900], url=url)]},
    }


def _section_blocks(title: str, lines: list[str]) -> list[dict]:
    if not lines:
        return []
    blocks = [_heading_block("heading_2", title)]
    for line in lines:
        blocks.append(_bulleted_block(line))
    return blocks


def _market_snapshot_table_block(market_snapshots: list[MarketSnapshot]) -> dict:
    rows = [
        ["Group", "Asset", "Last", "1D", "5D"],
        *[
            [
                snapshot.category,
                f"{snapshot.label} ({snapshot.ticker})",
                f"{snapshot.last_close:,.2f}",
                f"{snapshot.one_day_change_pct:+.2f}%",
                f"{snapshot.five_day_change_pct:+.2f}%",
            ]
            for snapshot in market_snapshots
        ],
    ]
    return {
        "object": "block",
        "type": "table",
        "table": {
            "table_width": 5,
            "has_column_header": True,
            "has_row_header": False,
            "children": [
                {
                    "object": "block",
                    "type": "table_row",
                    "table_row": {"cells": [[_text_obj(cell[:1900])] for cell in row]},
                }
                for row in rows
            ],
        },
    }


def _text_obj(content: str, url: str | None = None) -> dict:
    return {
        "type": "text",
        "text": {
            "content": content,
            "link": {"url": url} if url else None,
        },
    }


def _market_interpretation_lines(market_snapshots: list[MarketSnapshot]) -> list[str]:
    ordered = sorted(market_snapshots, key=lambda snapshot: abs(snapshot.one_day_change_pct), reverse=True)
    return [
        f"{snapshot.label} {snapshot.one_day_change_pct:+.2f}%: {snapshot.interpretation}"
        for snapshot in ordered[:5]
    ]


def _global_market_briefing_lines(market_snapshots: list[MarketSnapshot], findings: list[EventFinding]) -> list[str]:
    return build_global_market_briefing(market_snapshots, findings)


def _paragraph_rich_block(rich_text: list[dict]) -> dict:
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {"rich_text": rich_text[:100]},
    }


def _bulleted_rich_block(rich_text: list[dict]) -> dict:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": rich_text[:100]},
    }


def _rich_text_from_markdown(text: str) -> list[dict]:
    parts: list[dict] = []
    pattern = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
    position = 0
    for match in pattern.finditer(text):
        if match.start() > position:
            parts.append(_text_obj(text[position:match.start()][:1900]))
        parts.append(_text_obj(match.group(1)[:1900], url=match.group(2)))
        position = match.end()
    if position < len(text):
        parts.append(_text_obj(text[position:][:1900]))
    return parts or [_text_obj(text[:1900])]
