from __future__ import annotations

import argparse
from datetime import datetime

from .llm_agent import generate_and_write_llm_briefing
from .notion import create_markdown_notion_page


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an LLM-based Yahoo Finance morning market briefing.")
    parser.add_argument("--limit", type=int, default=15, help="Number of Yahoo Finance headlines to load.")
    parser.add_argument("--model", default="gpt-4o-mini", help="OpenAI model name.")
    parser.add_argument("--output-dir", default="output", help="Directory where the generated markdown will be written.")
    parser.add_argument("--print", action="store_true", dest="print_stdout", help="Print markdown to stdout.")
    parser.add_argument("--notion", action="store_true", help="Create a Notion page with the generated briefing.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    markdown, path = generate_and_write_llm_briefing(
        limit=args.limit,
        model=args.model,
        output_dir=args.output_dir,
    )
    if args.notion:
        page_url = create_markdown_notion_page(
            title=f"Morning Market Briefing LLM {datetime.now().strftime('%Y-%m-%d')}",
            markdown=markdown,
        )
        print(page_url)
    if args.print_stdout:
        print(markdown)
    print(path)


if __name__ == "__main__":
    main()
