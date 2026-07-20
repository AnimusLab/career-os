"""
Tests for career.language.intents.IntentDetector
"""

from __future__ import annotations

from career.language.intents import UNKNOWN_INTENT, IntentDetector


# ------------------------------------------------------------------ #
# Workspace intents
# ------------------------------------------------------------------ #

def test_detects_dashboard() -> None:
    match = IntentDetector.detect_text("dashboard")

    assert match.name == "dashboard.show"
    assert match.is_known is True


def test_detects_dashboard_via_home_alias() -> None:
    match = IntentDetector.detect_text("home")

    assert match.name == "dashboard.show"


def test_detects_help() -> None:
    assert IntentDetector.detect_text("help").name == "help.show"


def test_detects_version() -> None:
    assert IntentDetector.detect_text("version").name == "version.show"


def test_detects_init_via_synonym() -> None:
    assert IntentDetector.detect_text("initialize").name == "workspace.init"


# ------------------------------------------------------------------ #
# Note intents — resource-first and verb-first ordering
# ------------------------------------------------------------------ #

def test_detects_note_create_resource_first() -> None:
    match = IntentDetector.detect_text('note create "React Hooks"')

    assert match.name == "note.create"


def test_detects_note_list() -> None:
    assert IntentDetector.detect_text("note list").name == "note.list"


def test_detects_note_search() -> None:
    assert IntentDetector.detect_text("note search python").name == "note.search"


def test_detects_note_archive() -> None:
    assert IntentDetector.detect_text('note archive "Old Note"').name == "note.archive"


def test_note_create_beats_career_next_on_specificity() -> None:
    # "Next Steps" as an unquoted title shouldn't be hijacked by the
    # low-specificity career.next rule — note.create has two required
    # words matched (note + create) vs career.next's one (next).
    match = IntentDetector.detect_text("note create Next Steps")

    assert match.name == "note.create"


def test_quoted_title_protects_against_keyword_collision() -> None:
    # Quoting "Next Steps" keeps it as a single token ("next steps"), so
    # it never even offers the standalone word "next" for career.next to
    # match against.
    match = IntentDetector.detect_text('note open "Next Steps"')

    assert match.name == "note.open"
    assert "next" not in match.matched_keywords


# ------------------------------------------------------------------ #
# Project intents
# ------------------------------------------------------------------ #

def test_detects_project_create() -> None:
    assert IntentDetector.detect_text("project create CareerOS").name == "project.create"


def test_detects_project_status() -> None:
    assert IntentDetector.detect_text("project status CareerOS").name == "project.status"


def test_detects_project_archive() -> None:
    assert IntentDetector.detect_text("project archive CareerOS").name == "project.archive"


# ------------------------------------------------------------------ #
# Career (Sprint 2 vision) intents
# ------------------------------------------------------------------ #

def test_detects_apply() -> None:
    match = IntentDetector.detect_text("apply to factwise")

    assert match.name == "career.apply"


def test_detects_next_priority_phrasing() -> None:
    match = IntentDetector.detect_text("show my next priority")

    assert match.name == "career.next"


def test_rejected_wins_over_today_when_both_present() -> None:
    # This is the exact collision this rule set is designed to resolve:
    # both "rejected" and "today" are single-keyword triggers, and this
    # sentence contains both words. "rejected" must win — it's declared
    # first, and career.today explicitly excludes it.
    match = IntentDetector.detect_text("i got rejected today")

    assert match.name == "career.rejected"


def test_today_alone_still_matches() -> None:
    match = IntentDetector.detect_text("today")

    assert match.name == "career.today"


def test_apply_wins_over_today_when_both_present() -> None:
    match = IntentDetector.detect_text("apply to factwise today")

    assert match.name == "career.apply"


# ------------------------------------------------------------------ #
# Unknown intent
# ------------------------------------------------------------------ #

def test_unknown_intent_for_unrecognized_input() -> None:
    match = IntentDetector.detect_text("prepare me for factwise interview")

    assert match.name == UNKNOWN_INTENT
    assert match.is_known is False


def test_unknown_intent_for_empty_input() -> None:
    match = IntentDetector.detect_text("")

    assert match.name == UNKNOWN_INTENT


# ------------------------------------------------------------------ #
# remaining_tokens
# ------------------------------------------------------------------ #

def test_remaining_tokens_strips_intent_keyword_and_filler() -> None:
    match = IntentDetector.detect_text("apply to factwise")

    remaining = [token.normalized for token in match.remaining_tokens]

    assert remaining == ["factwise"]


def test_remaining_tokens_keeps_quoted_entity_intact() -> None:
    match = IntentDetector.detect_text('note create "React Hooks" react frontend')

    remaining = [token.text for token in match.remaining_tokens]

    assert remaining == ["React Hooks", "react", "frontend"]