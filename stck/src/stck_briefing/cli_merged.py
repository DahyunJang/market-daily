from __future__ import annotations

import argparse
from datetime import datetime

from .briefing import detect_event_findings, enrich_news_items, fetch_market_snapshots, fetch_yahoo_finance_news
from .calendar_events import fetch_upcoming_market_calendar
from .merged_note import detect_structural_trends, render_merged_market_note, write_merged_market_note
from .notion import create_markdown_notion_page
from .review_note import find_previous_merged_note, generate_review_note, write_review_note


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate a merged morning market note and optionally upload it to Notion.")
    parser.add_argument("--limit", type=int, default=10, help="Number of Yahoo Finance headlines to load.")
    parser.add_argument("--output-dir", default="output", help="Directory where the generated markdown will be written.")
    parser.add_argument("--print", action="store_true", dest="print_stdout", help="Print markdown to stdout.")
    parser.add_argument("--notion", action="store_true", help="Create a Notion page with the merged note.")
    parser.add_argument("--review-previous", action="store_true", help="Generate a review note for the previous merged note if available.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    now = datetime.now()
    raw_news_items = fetch_yahoo_finance_news(limit=max(args.limit * 3, 20), strict_only=False)
    news_items = fetch_yahoo_finance_news(limit=args.limit, strict_only=True)
    findings = detect_event_findings(news_items, include_history=False)
    market_snapshots = fetch_market_snapshots(news_items, findings)
    findings = detect_event_findings(news_items, include_history=True, market_snapshots=market_snapshots)
    news_items = enrich_news_items(news_items, findings)
    themes = detect_structural_trends(raw_news_items)
    calendar_events = fetch_upcoming_market_calendar(now)
    markdown = render_merged_market_note(news_items, findings, market_snapshots, themes, calendar_events, now)
    path = write_merged_market_note(markdown, output_dir=args.output_dir, generated_at=now)
    review_path = None
    review_markdown = None
    previous_note_path = find_previous_merged_note(args.output_dir, now)
    if args.review_previous and previous_note_path:
        previous_note = previous_note_path.read_text(encoding="utf-8")
        review_markdown = generate_review_note(previous_note, market_snapshots, findings, now)
        review_path = write_review_note(review_markdown, output_dir=args.output_dir, generated_at=now)
    if args.notion:
        page_url = create_markdown_notion_page(
            title=f"Morning Market Note {now.strftime('%Y-%m-%d')}",
            markdown=markdown,
        )
        print(page_url)
        if review_markdown:
            review_url = create_markdown_notion_page(
                title=f"Previous Note Review {now.strftime('%Y-%m-%d')}",
                markdown=review_markdown,
            )
            print(review_url)
    if args.print_stdout:
        print(markdown)
        if review_markdown:
            print("\n\n")
            print(review_markdown)
    print(path)
    if review_path:
        print(review_path)


if __name__ == "__main__":
    main()
