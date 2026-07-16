"""
Tests for career.utils.text
"""

from __future__ import annotations

from career.utils.text import slugify


def test_slugify_lowercases_and_hyphenates() -> None:
    assert slugify("React Hooks") == "react-hooks"


def test_slugify_collapses_whitespace() -> None:
    assert slugify("  Multiple   Spaces  ") == "multiple-spaces"


def test_slugify_strips_punctuation() -> None:
    assert slugify("What's New?!") == "whats-new"


def test_slugify_handles_underscores_and_hyphens() -> None:
    assert slugify("already_slug-like") == "already-slug-like"


def test_slugify_empty_string() -> None:
    assert slugify("") == ""