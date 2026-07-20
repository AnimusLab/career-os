"""
Tests for career.language.tokenizer.Tokenizer
"""

from __future__ import annotations

from career.language.tokenizer import Tokenizer


def test_tokenize_simple_sentence() -> None:
    tokens = Tokenizer.tokenize("apply to factwise")

    assert [token.text for token in tokens] == ["apply", "to", "factwise"]
    assert [token.normalized for token in tokens] == ["apply", "to", "factwise"]
    assert [token.index for token in tokens] == [0, 1, 2]
    assert all(token.quoted is False for token in tokens)


def test_tokenize_empty_string_returns_empty_list() -> None:
    assert Tokenizer.tokenize("") == []
    assert Tokenizer.tokenize("   ") == []


def test_tokenize_collapses_extra_whitespace() -> None:
    tokens = Tokenizer.tokenize("show   my    next priority")

    assert [token.text for token in tokens] == ["show", "my", "next", "priority"]


def test_tokenize_preserves_original_casing_in_text() -> None:
    tokens = Tokenizer.tokenize("apply to FactWise")

    assert tokens[-1].text == "FactWise"
    assert tokens[-1].normalized == "factwise"


def test_tokenize_double_quoted_phrase_becomes_single_token() -> None:
    tokens = Tokenizer.tokenize('note create "React Hooks" react frontend')

    assert len(tokens) == 5
    assert tokens[2].text == "React Hooks"
    assert tokens[2].normalized == "react hooks"
    assert tokens[2].quoted is True
    assert tokens[3].quoted is False


def test_tokenize_single_quoted_phrase_becomes_single_token() -> None:
    tokens = Tokenizer.tokenize("project open 'Career OS'")

    assert tokens[-1].text == "Career OS"
    assert tokens[-1].quoted is True


def test_tokenize_strips_trailing_punctuation_in_normalized_only() -> None:
    tokens = Tokenizer.tokenize("i got rejected today.")

    assert tokens[-1].text == "today."
    assert tokens[-1].normalized == "today"


def test_tokenize_indices_are_sequential_even_with_quotes() -> None:
    tokens = Tokenizer.tokenize('apply to "Browser Stack" today')

    assert [token.index for token in tokens] == [0, 1, 2, 3]


def test_normalized_words_helper() -> None:
    words = Tokenizer.normalized_words("Show My Next Priority!")

    assert words == ["show", "my", "next", "priority"]


def test_tokenize_handles_unmatched_quote_as_plain_token() -> None:
    # A stray quote with no closing pair shouldn't crash the tokenizer.
    tokens = Tokenizer.tokenize('apply to "factwise')

    assert [token.text for token in tokens] == ["apply", "to", '"factwise']