"""
Tests for career.utils.frontmatter
"""

from __future__ import annotations

from career.utils import frontmatter


def test_render_produces_yaml_block_and_body() -> None:
    content = frontmatter.render(
        {"title": "React Hooks", "tags": ["react"]},
        body="# React Hooks\n\nBody text.",
    )

    assert content.startswith("---\n")
    assert "title: React Hooks" in content
    assert "Body text." in content


def test_parse_round_trips_render() -> None:
    metadata = {"title": "React Hooks", "tags": ["react", "frontend"]}

    content = frontmatter.render(metadata, body="# React Hooks\n\nBody text.")

    parsed_metadata, parsed_body = frontmatter.parse(content)

    assert parsed_metadata == metadata
    assert parsed_body.strip() == "# React Hooks\n\nBody text."


def test_parse_returns_empty_metadata_when_no_frontmatter() -> None:
    metadata, body = frontmatter.parse("# Just a note\n\nNo frontmatter here.")

    assert metadata == {}
    assert body == "# Just a note\n\nNo frontmatter here."


def test_parse_handles_malformed_frontmatter_gracefully() -> None:
    content = "---\ntitle: Broken"

    metadata, body = frontmatter.parse(content)

    assert metadata == {}
    assert body == content