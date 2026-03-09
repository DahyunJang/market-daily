from __future__ import annotations

import re

import requests
from bs4 import BeautifulSoup


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
    )
}


def fetch_article_text(url: str) -> str:
    response = requests.get(url, headers=DEFAULT_HEADERS, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    # Prefer article-scoped content when present, then fall back to paragraph extraction.
    article = soup.find("article")
    if article is not None:
        text = _extract_text_from_node(article)
        if len(text) >= 200:
            return text

    selectors = [
        '[data-test-locator="article"]',
        '[data-module="ArticleBody"]',
        ".caas-body",
        ".article-body",
        ".article-content",
        ".story-body",
        "main",
    ]
    for selector in selectors:
        node = soup.select_one(selector)
        if node is None:
            continue
        text = _extract_text_from_node(node)
        if len(text) >= 200:
            return text

    paragraphs = [
        _normalize_text(p.get_text(" ", strip=True))
        for p in soup.find_all("p")
    ]
    paragraphs = [p for p in paragraphs if len(p) >= 50]
    return "\n".join(paragraphs[:12])


def _extract_text_from_node(node) -> str:
    paragraphs = [
        _normalize_text(p.get_text(" ", strip=True))
        for p in node.find_all("p")
    ]
    paragraphs = [p for p in paragraphs if len(p) >= 50]
    return "\n".join(paragraphs[:12])


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()
