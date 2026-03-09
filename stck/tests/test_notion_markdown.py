from stck_briefing.notion import markdown_to_notion_blocks


def test_markdown_links_convert_to_notion_rich_text() -> None:
    blocks = markdown_to_notion_blocks("- [Yahoo](https://finance.yahoo.com) headline")
    rich_text = blocks[0]["bulleted_list_item"]["rich_text"]
    assert rich_text[0]["text"]["content"] == "Yahoo"
    assert rich_text[0]["text"]["link"]["url"] == "https://finance.yahoo.com"
