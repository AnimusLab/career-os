"""
CareerOS Entity Extractor

Stage 3 of the language pipeline:

    Tokenizer -> Intent Detector -> Entity Extractor -> Router -> Service -> Renderer

Given an IntentMatch, pulls the structured entities that intent expects
out of its `remaining_tokens`. One extractor function per intent name —
deterministic and inspectable, same as the Intent Detector. No guessing.

Every intent registered in career.language.intents.INTENT_RULES must have
a matching extractor here. Adding a new intent without registering its
extractor is a bug, and this module fails loudly (ValueError) rather than
silently returning wrong or empty entities — consistent with Rule #1.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from career.language.intents import UNKNOWN_INTENT, IntentDetector, IntentMatch
from career.language.tokenizer import Token

Entities = dict[str, object]
ExtractorFn = Callable[[tuple[Token, ...]], Entities]


# ==============================================================================
# Entity Match
# ==============================================================================


@dataclass(frozen=True, slots=True)
class EntityMatch:
    """
    The result of entity extraction for a single detected intent.
    """

    intent: str

    entities: Entities

    tokens: tuple[Token, ...]

    def get(self, key: str, default: object = None) -> object:
        return self.entities.get(key, default)

    def get_str(self, key: str) -> str | None:
        """
        Fetch an entity that should be a string.

        Every extractor in this module that populates a scalar field
        (title, name, company, query) always puts a str there — but
        EntityMatch.entities is typed as dict[str, object], since some
        fields (tags) are lists instead. This narrows the type properly
        via isinstance rather than a bare cast, so callers get a real
        `str | None` instead of `object`.
        """

        value = self.entities.get(key)

        return value if isinstance(value, str) else None

    def get_list(self, key: str) -> list[str] | None:
        """
        Fetch an entity that should be a list of strings (e.g. tags).
        """

        value = self.entities.get(key)

        return value if isinstance(value, list) else None


# ==============================================================================
# Extraction Helpers
# ==============================================================================
#
# Each helper is a pure function: remaining tokens in, entities dict out.
# They know nothing about intents, routing, or services.

def _join(tokens: tuple[Token, ...]) -> str:
    """
    Join tokens back into a single string, using each token's original
    (unnormalized) text so casing is preserved for things like company
    and note names.
    """

    return " ".join(token.text for token in tokens).strip()


def _single(field_name: str) -> ExtractorFn:
    """
    Build an extractor that joins every remaining token into one field.

    Used for entities that are always a single name/phrase: a company,
    a note title, a search query.
    """

    def extractor(tokens: tuple[Token, ...]) -> Entities:

        value = _join(tokens)

        return {field_name: value} if value else {}

    return extractor


def _title_and_tags(tokens: tuple[Token, ...]) -> Entities:
    """
    First remaining token is the title, everything after it is a tag.

    Matches `career note create "React Hooks" react frontend`, where the
    quoted phrase is one token and the rest are separate tag tokens.
    """

    if not tokens:
        return {}

    title_token, *rest = tokens

    entities: Entities = {"title": title_token.text}

    if rest:
        entities["tags"] = [token.text for token in rest]

    return entities


def _none(tokens: tuple[Token, ...]) -> Entities:
    """
    Intents that need no entities at all — dashboard, help, version, etc.
    """

    return {}


# ==============================================================================
# Extractor Registry
# ==============================================================================
#
# Keys must exactly match career.language.intents.INTENT_RULES names.
# See test_every_intent_rule_has_an_extractor for the drift guard.

EXTRACTORS: dict[str, ExtractorFn] = {

    # ---- Workspace ----
    "dashboard.show": _none,
    "help.show": _none,
    "version.show": _none,
    "workspace.init": _none,

    # ---- Notes ----
    "note.create": _title_and_tags,
    "note.list": _none,
    "note.open": _single("title"),
    "note.search": _single("query"),
    "note.delete": _single("title"),
    "note.archive": _single("title"),

    # ---- Projects ----
    "project.create": _single("name"),
    "project.list": _none,
    "project.open": _single("name"),
    "project.status": _single("name"),
    "project.archive": _single("name"),

    # ---- Career (Sprint 2 vision) ----
    "career.apply": _single("company"),
    "career.rejected": _single("company"),
    "career.next": _none,
    "career.today": _none,
}


# ==============================================================================
# Entity Extractor
# ==============================================================================


class EntityExtractor:
    """
    Extracts entities for an already-detected intent.
    """

    @staticmethod
    def extract(match: IntentMatch) -> EntityMatch:
        """
        Extract entities from an IntentMatch's remaining tokens.

        Raises
        ------
        ValueError
            If `match.name` has no registered extractor. This should only
            happen if a new intent was added to INTENT_RULES without a
            matching extractor being registered here — a development-time
            bug, not a runtime user error.
        """

        if match.name == UNKNOWN_INTENT:
            return EntityMatch(intent=match.name, entities={}, tokens=match.remaining_tokens)

        try:
            extractor = EXTRACTORS[match.name]
        except KeyError as exc:
            raise ValueError(
                f"No entity extractor registered for intent '{match.name}'. "
                "Add one to career.language.entities.EXTRACTORS."
            ) from exc

        entities = extractor(match.remaining_tokens)

        return EntityMatch(intent=match.name, entities=entities, tokens=match.remaining_tokens)

    @staticmethod
    def extract_text(text: str) -> EntityMatch:
        """
        Convenience: run the full Tokenizer -> Intent Detector ->
        Entity Extractor chain in one call.
        """

        return EntityExtractor.extract(IntentDetector.detect_text(text))