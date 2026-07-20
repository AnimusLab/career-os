"""
CareerOS Intent Detector

Stage 2 of the language pipeline:

    Tokenizer -> Intent Detector -> Entity Extractor -> Router -> Service -> Renderer

Given a list of Tokens, decides which known Intent the input most likely
represents. Detection is pure keyword-set matching — deterministic,
inspectable, and testable. No AI, no fuzzy matching, no external calls.

Per CareerOS Rule #1: if a feature requires AI to function, it's designed
wrong. AI can later suggest better phrasing or handle genuinely ambiguous
input, but the detector itself must always produce the same output for
the same input, every time.
"""

from __future__ import annotations

from dataclasses import dataclass

from career.language.tokenizer import Token, Tokenizer

# ==============================================================================
# Filler Words
# ==============================================================================
#
# Words that carry no intent or entity meaning on their own. They're
# stripped out of `remaining_tokens` so the Entity Extractor (stage 3)
# doesn't have to look at them.

FILLER_WORDS: frozenset[str] = frozenset(
    {
        "a", "an", "the",
        "to", "for", "of", "on", "at", "with", "as", "that",
        "i", "im", "i'm", "me", "my", "mine",
        "is", "am", "are", "was", "were",
        "please", "kindly",
    }
)

UNKNOWN_INTENT: str = "unknown"


# ==============================================================================
# Intent Rule
# ==============================================================================


@dataclass(frozen=True, slots=True)
class IntentRule:
    """
    A single deterministic matching rule.

    A rule matches a set of (normalized) words when:
      - every word in `requires_all` is present, AND
      - at least one word in `requires_any` is present (skipped if empty), AND
      - no word in `excludes` is present.

    `excludes` exists specifically to break ties between low-specificity
    rules — e.g. a bare "today" trigger would otherwise collide with
    "rejected" in the sentence "I got rejected today".
    """

    name: str

    requires_all: frozenset[str] = frozenset()

    requires_any: frozenset[str] = frozenset()

    excludes: frozenset[str] = frozenset()

    def matches(self, words: frozenset[str]) -> bool:

        if not self.requires_all and not self.requires_any:
            return False

        if self.requires_all and not self.requires_all.issubset(words):
            return False

        if self.requires_any and not (self.requires_any & words):
            return False

        if self.excludes and (self.excludes & words):
            return False

        return True

    def score(self, words: frozenset[str]) -> int:
        """
        More required words present = more specific = higher score.
        A `requires_any` match counts for one point.
        """

        matched = len(self.requires_all)

        if self.requires_any:
            matched += 1

        return matched

    def matched_keywords(self, words: frozenset[str]) -> frozenset[str]:

        return (self.requires_all | self.requires_any) & words


# ==============================================================================
# Intent Match
# ==============================================================================


@dataclass(frozen=True, slots=True)
class IntentMatch:
    """
    The result of intent detection.
    """

    name: str

    tokens: tuple[Token, ...]

    matched_keywords: frozenset[str] = frozenset()

    @property
    def remaining_tokens(self) -> tuple[Token, ...]:
        """
        Tokens not consumed by intent keywords or filler words.

        This is what the Entity Extractor (stage 3) should look at.
        """

        return tuple(
            token
            for token in self.tokens
            if token.normalized not in self.matched_keywords
            and token.normalized not in FILLER_WORDS
        )

    @property
    def is_known(self) -> bool:
        return self.name != UNKNOWN_INTENT


# ==============================================================================
# Intent Registry
# ==============================================================================
#
# Ties are broken by score first (more required words wins), then by
# declaration order below. `excludes` resolves the remaining low-specificity
# collisions explicitly rather than relying on order alone.

_SPRINT2_VISION_KEYWORDS: frozenset[str] = frozenset(
    {"apply", "rejected", "next", "priority", "today"}
)

INTENT_RULES: tuple[IntentRule, ...] = (

    # ---- Workspace ----
    IntentRule(name="dashboard.show", requires_any=frozenset({"dashboard", "home"})),
    IntentRule(name="help.show", requires_all=frozenset({"help"})),
    IntentRule(name="version.show", requires_all=frozenset({"version"})),
    IntentRule(name="workspace.init", requires_any=frozenset({"init", "initialize"})),

    # ---- Notes ----
    IntentRule(name="note.create", requires_all=frozenset({"note", "create"})),
    IntentRule(name="note.list", requires_all=frozenset({"note", "list"})),
    IntentRule(name="note.open", requires_all=frozenset({"note", "open"})),
    IntentRule(name="note.search", requires_all=frozenset({"note", "search"})),
    IntentRule(name="note.delete", requires_all=frozenset({"note", "delete"})),
    IntentRule(name="note.archive", requires_all=frozenset({"note", "archive"})),

    # ---- Projects ----
    IntentRule(name="project.create", requires_all=frozenset({"project", "create"})),
    IntentRule(name="project.list", requires_all=frozenset({"project", "list"})),
    IntentRule(name="project.open", requires_all=frozenset({"project", "open"})),
    IntentRule(name="project.status", requires_all=frozenset({"project", "status"})),
    IntentRule(name="project.archive", requires_all=frozenset({"project", "archive"})),

    # ---- Career (Sprint 2 vision) ----
    #
    # These are detection-only for now — there is no Router or Service
    # behind them yet. `excludes` keeps them from stepping on each other
    # since they're all single-keyword, low-specificity rules.
    IntentRule(
        name="career.apply",
        requires_all=frozenset({"apply"}),
    ),
    IntentRule(
        name="career.rejected",
        requires_all=frozenset({"rejected"}),
    ),
    IntentRule(
        name="career.next",
        requires_any=frozenset({"next", "priority"}),
        excludes=_SPRINT2_VISION_KEYWORDS - {"next", "priority"},
    ),
    IntentRule(
        name="career.today",
        requires_all=frozenset({"today"}),
        excludes=_SPRINT2_VISION_KEYWORDS - {"today"},
    ),
)


# ==============================================================================
# Intent Detector
# ==============================================================================


class IntentDetector:
    """
    Detects the best-matching intent for a list of tokens.
    """

    @staticmethod
    def detect(tokens: list[Token]) -> IntentMatch:
        """
        Detect the intent for a list of already-tokenized input.
        """

        words = frozenset(token.normalized for token in tokens if token.normalized)

        best_rule: IntentRule | None = None
        best_score = 0

        for rule in INTENT_RULES:

            if not rule.matches(words):
                continue

            score = rule.score(words)

            if score > best_score:
                best_rule = rule
                best_score = score

        if best_rule is None:
            return IntentMatch(name=UNKNOWN_INTENT, tokens=tuple(tokens))

        return IntentMatch(
            name=best_rule.name,
            tokens=tuple(tokens),
            matched_keywords=best_rule.matched_keywords(words),
        )

    @staticmethod
    def detect_text(text: str) -> IntentMatch:
        """
        Convenience: tokenize raw text and detect its intent in one call.
        """

        return IntentDetector.detect(Tokenizer.tokenize(text))