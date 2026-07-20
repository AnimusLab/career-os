"""
Tests for career.language.entities.EntityExtractor
"""

from __future__ import annotations

import pytest

from career.language.entities import EXTRACTORS, EntityExtractor
from career.language.intents import INTENT_RULES, IntentMatch


# ------------------------------------------------------------------ #
# Drift guard
# ------------------------------------------------------------------ #

def test_every_intent_rule_has_an_extractor() -> None:
    """
    Every intent registered in INTENT_RULES must have a matching entity
    extractor. Catches the case where someone adds a new intent and
    forgets to teach the Entity Extractor about it.
    """

    rule_names = {rule.name for rule in INTENT_RULES}

    missing = rule_names - EXTRACTORS.keys()

    assert not missing, f"Intents missing an extractor: {sorted(missing)}"


def test_extract_raises_for_unregistered_intent() -> None:
    fake_match = IntentMatch(name="not.a.real.intent", tokens=())

    with pytest.raises(ValueError):
        EntityExtractor.extract(fake_match)


# ------------------------------------------------------------------ #
# No-entity intents
# ------------------------------------------------------------------ #

def test_dashboard_has_no_entities() -> None:
    result = EntityExtractor.extract_text("dashboard")

    assert result.entities == {}


def test_note_list_has_no_entities() -> None:
    result = EntityExtractor.extract_text("note list")

    assert result.entities == {}


# ------------------------------------------------------------------ #
# Notes
# ------------------------------------------------------------------ #

def test_note_create_extracts_title_only() -> None:
    result = EntityExtractor.extract_text('note create "React Hooks"')

    assert result.entities == {"title": "React Hooks"}


def test_note_create_extracts_title_and_tags() -> None:
    result = EntityExtractor.extract_text('note create "React Hooks" react frontend')

    assert result.entities == {"title": "React Hooks", "tags": ["react", "frontend"]}


def test_note_open_extracts_unquoted_multiword_title() -> None:
    result = EntityExtractor.extract_text("note open React Hooks")

    assert result.entities == {"title": "React Hooks"}


def test_note_search_extracts_query() -> None:
    result = EntityExtractor.extract_text("note search python")

    assert result.entities == {"query": "python"}


def test_note_archive_extracts_quoted_title() -> None:
    result = EntityExtractor.extract_text('note archive "Old Note"')

    assert result.entities == {"title": "Old Note"}


# ------------------------------------------------------------------ #
# Projects
# ------------------------------------------------------------------ #

def test_project_create_extracts_name() -> None:
    result = EntityExtractor.extract_text("project create CareerOS")

    assert result.entities == {"name": "CareerOS"}


def test_project_status_extracts_name() -> None:
    result = EntityExtractor.extract_text("project status CareerOS")

    assert result.entities == {"name": "CareerOS"}


# ------------------------------------------------------------------ #
# Career (Sprint 2 vision)
# ------------------------------------------------------------------ #

def test_apply_extracts_single_word_company() -> None:
    result = EntityExtractor.extract_text("apply to factwise")

    assert result.entities == {"company": "factwise"}


def test_apply_extracts_multiword_company() -> None:
    result = EntityExtractor.extract_text("apply to browser stack")

    assert result.entities == {"company": "browser stack"}


def test_rejected_extracts_company_from_clean_phrasing() -> None:
    result = EntityExtractor.extract_text("factwise rejected me")

    assert result.entities == {"company": "factwise"}


def test_rejected_extraction_has_known_noise_with_verbose_phrasing() -> None:
    # Honest limitation: career.rejected only requires the single keyword
    # "rejected", so words like "mark" and "got" aren't filtered and leak
    # into the company field. This will be resolved once a proper
    # application.reject intent (requiring "mark" + "rejected" together)
    # replaces this stub in a later sprint.
    result = EntityExtractor.extract_text("mark factwise as rejected")

    assert result.entities == {"company": "mark factwise"}


def test_next_and_today_have_no_entities() -> None:
    assert EntityExtractor.extract_text("show my next priority").entities == {}
    assert EntityExtractor.extract_text("today").entities == {}


# ------------------------------------------------------------------ #
# Unknown intent
# ------------------------------------------------------------------ #

def test_unknown_intent_extracts_no_entities() -> None:
    result = EntityExtractor.extract_text("prepare me for factwise interview")

    assert result.intent == "unknown"
    assert result.entities == {}


# ------------------------------------------------------------------ #
# EntityMatch.get()
# ------------------------------------------------------------------ #

def test_entity_match_get_returns_value() -> None:
    result = EntityExtractor.extract_text("apply to factwise")

    assert result.get("company") == "factwise"


def test_entity_match_get_returns_default_for_missing_key() -> None:
    result = EntityExtractor.extract_text("dashboard")

    assert result.get("company", "unknown") == "unknown"