from __future__ import annotations

import argparse
from datetime import datetime

from .briefing import (
    detect_event_findings,
    enrich_news_items,
    fetch_market_snapshots,
    fetch_yahoo_finance_news,
    generate_markdown,
    write_briefing,
)
from .notion import create_notion_page


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate a Yahoo Finance morning market briefing.")
    parser.add_argument("--limit", type=int, default=15, help="Number of Yahoo Finance headlines to load.")
    parser.add_argument("--output-dir", default="output", help="Directory where the generated markdown will be written.")
    parser.add_argument("--print", action="store_true", dest="print_stdout", help="Print markdown to stdout.")
    parser.add_argument("--notion", action="store_true", help="Create a Notion page with the generated briefing.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    news_items = fetch_yahoo_finance_news(limit=args.limit)
    findings = detect_event_findings(news_items, include_history=False)
    market_snapshots = fetch_market_snapshots(news_items, findings)
    findings = detect_event_findings(news_items, include_history=True, market_snapshots=market_snapshots)
    news_items = enrich_news_items(news_items, findings)
    markdown = generate_markdown(news_items, findings, market_snapshots)
    path = write_briefing(markdown, output_dir=args.output_dir)
    if args.notion:
        page_url = create_notion_page(
            title=f"Morning Market Briefing {datetime.now().strftime('%Y-%m-%d')}",
            markdown=markdown,
            market_snapshots=market_snapshots,
            news_items=news_items,
            findings=findings,
        )
        print(page_url)
    if args.print_stdout:
        print(markdown)
    print(path)


if __name__ == "__main__":
    main()
