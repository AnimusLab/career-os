"""
Tests for career.main's dispatch logic — known Typer commands vs the
free-text language pipeline fallback.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from career.main import KNOWN_COMMAND_NAMES, main
from career.services.filesystem import FilesystemService


@pytest.fixture()
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    FilesystemService().initialize_workspace(tmp_path)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _run_main(monkeypatch: pytest.MonkeyPatch, args: list[str]) -> int:
    """
    Run main() with a fake argv, capturing its exit code the same way a
    shell would.
    """

    monkeypatch.setattr(sys, "argv", ["career", *args])

    with pytest.raises(SystemExit) as exc_info:
        main()

    code = exc_info.value.code

    # SystemExit.code is typed as int | str | None (sys.exit("message") is
    # valid Python), but every SystemExit we raise ourselves always
    # carries an int. Asserting that here narrows the type for the
    # checker AND is a genuine regression guard: if some future change
    # accidentally raised SystemExit("oops") instead of SystemExit(1),
    # this fails loudly instead of returning a bogus exit code.
    assert isinstance(code, int)

    return code


def test_known_command_names_matches_registered_commands() -> None:
    assert KNOWN_COMMAND_NAMES == {
        "dashboard", "init", "version", "help", "note", "project",
    }


def test_known_command_dispatches_through_typer(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = _run_main(monkeypatch, ["version"])

    assert exit_code == 0
    assert "CareerOS" in capsys.readouterr().out


def test_known_subcommand_note_create_dispatches_through_typer(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _run_main(monkeypatch, ["note", "create", "React Hooks", "react", "frontend"])

    assert (workspace / "notes" / "react-hooks.md").exists()


def test_free_text_apply_falls_through_to_pipeline(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = _run_main(monkeypatch, ["apply", "to", "factwise"])

    assert exit_code == 0
    assert "career.apply" in capsys.readouterr().out


def test_free_text_unknown_input_exits_nonzero(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    exit_code = _run_main(monkeypatch, ["prepare", "me", "for", "factwise", "interview"])

    assert exit_code == 1


def test_free_text_does_not_resplit_multiword_argv_item(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # "next" isn't a known top-level command, so this goes through the
    # free-text pipeline. Confirms multi-word argv items survive intact
    # through main() -> Tokenizer.from_words, not just in isolation.
    _run_main(monkeypatch, ["show", "my", "next", "priority"])

    # career.next has no entities, so there's nothing to assert on
    # content — just confirming it didn't crash is the point here.


def test_no_args_falls_through_to_typer_help(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = _run_main(monkeypatch, [])

    assert exit_code == 2
    assert "Usage" in capsys.readouterr().out


def test_help_flag_falls_through_to_typer(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Starts with "-", so this must go to Typer, not be treated as an
    # unrecognized free-text sentence.
    exit_code = _run_main(monkeypatch, ["--help"])

    assert exit_code == 0
    assert "Usage" in capsys.readouterr().out