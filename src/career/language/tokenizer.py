"""
CareerOS Tokenizer

Stage 1 of the language pipeline:

    Tokenizer -> Intent Detector -> Entity Extractor -> Router -> Service -> Renderer

Turns raw plain-English input into a flat list of Tokens. Does not know
about intents, entities, or commands — it only knows how to split text
into meaningful pieces.

Responsibilities
----------------
- Split on whitespace.
- Treat a quoted phrase ("React Hooks") as a single token, so multi-word
  titles survive intact for later pipeline stages.
- Preserve original casing (entities like company names need it) while
  also exposing a normalized, lowercased, punctuation-stripped form for
  matching.

This module does NOT decide meaning. It has no notion of intents,
verbs, or commands.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# ==============================================================================
# Token
# ==============================================================================


@dataclass(slots=True, frozen=True)
class Token:
    """
    A single unit of tokenized input.

    Attributes
    ----------
    text:
        The token exactly as written, with surrounding quotes removed if
        the token was a quoted phrase. Casing and internal punctuation
        are preserved.

    normalized:
        Lowercased, with leading/trailing punctuation stripped. This is
        the form later pipeline stages should match against.

    index:
        Position of this token in the input, starting at 0.

    quoted:
        True if this token came from a quoted phrase in the input.
    """

    text: str

    normalized: str

    index: int

    quoted: bool = False


# ==============================================================================
# Tokenizer
# ==============================================================================

_TOKEN_PATTERN = re.compile(r'"[^"]*"|\'[^\']*\'|\S+')

_STRIP_CHARS = ".,!?;:\u2026"


class Tokenizer:
    """
    Splits raw input into Tokens.
    """

    @staticmethod
    def tokenize(text: str) -> list[Token]:
        """
        Tokenize a raw string of input.

        Examples
        --------
        >>> Tokenizer.tokenize("apply to factwise")
        [Token(text='apply', ...), Token(text='to', ...), Token(text='factwise', ...)]

        >>> Tokenizer.tokenize('note create "React Hooks" react frontend')
        # "React Hooks" becomes a single token, quoted=True
        """

        text = text.strip()

        if not text:
            return []

        raw_tokens = _TOKEN_PATTERN.findall(text)

        tokens: list[Token] = []

        for index, raw in enumerate(raw_tokens):

            quoted = len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'"

            value = raw[1:-1] if quoted else raw

            normalized = value.strip(_STRIP_CHARS).lower()

            tokens.append(
                Token(
                    text=value,
                    normalized=normalized,
                    index=index,
                    quoted=quoted,
                )
            )

        return tokens

    @staticmethod
    def normalized_words(text: str) -> list[str]:
        """
        Convenience helper: tokenize and return just the normalized forms.

        Useful for intent matching in later pipeline stages, where casing
        and quoting don't matter.
        """

        return [token.normalized for token in Tokenizer.tokenize(text)]

    @staticmethod
    def from_words(words: list[str]) -> list[Token]:
        """
        Build tokens directly from an already-split list of words, such
        as sys.argv.

        Unlike `tokenize`, this does NOT re-parse for quotes. A shell has
        already consumed any quoting before argv reaches Python — e.g.
        `career note create "React Hooks"` arrives as the single argv
        item "React Hooks", quotes already stripped. Rejoining argv with
        spaces and running it back through `tokenize`'s quote-parsing
        regex would re-split that multi-word item into two tokens and
        silently corrupt it. `from_words` treats each incoming item as
        one token, whatever it contains, exactly as the shell delivered
        it.
        """

        tokens: list[Token] = []

        for index, word in enumerate(words):

            normalized = word.strip(_STRIP_CHARS).lower()

            tokens.append(
                Token(
                    text=word,
                    normalized=normalized,
                    index=index,
                    quoted=False,
                )
            )

        return tokens