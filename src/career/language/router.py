"""
CareerOS Router

Stage 4 of the language pipeline:

    Tokenizer -> Intent Detector -> Entity Extractor -> Router -> Service -> Renderer

Given an EntityMatch, calls the concrete command function responsible for
that intent, translating extracted entities into that function's
arguments.

The Router carries NO business logic of its own — it only knows how to
map an intent name to a callable and how to shape entities into that
callable's parameters. The actual work (and, for now, the printing) lives
in career.commands.*, the exact same functions Typer already calls
directly. That means `career apply to factwise` and its explicit Typer
equivalent (once Applications exists) will always produce identical
output — one source of truth per action, never two.

Known simplification: Service and Renderer aren't split into separate
stages yet. career.commands.note.create(), for example, both writes the
note AND prints the confirmation. Splitting "do the thing" from "describe
the thing" is real future work, not something papered over here.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, NoReturn

import typer

from career.commands import dashboard, init, note, projects, version
from career.language.entities import EntityMatch
from career.language.intents import INTENT_RULES, UNKNOWN_INTENT
from career.services.terminal import TerminalService

terminal = TerminalService()

RouteFn = Callable[[EntityMatch], None]


class MissingEntityError(Exception):
    """
    Raised by a route handler when a required entity wasn't extracted
    (e.g. "note open" with no title). Caught by Router.route and reported
    as handled=False — the guard clause already printed the explanation.
    """


# ==============================================================================
# Route Result
# ==============================================================================


@dataclass(frozen=True, slots=True)
class RouteResult:
    """
    What happened when the Router handled a match.
    """

    intent: str

    handled: bool


# ==============================================================================
# Route Handlers
# ==============================================================================
#
# Each handler pulls what it needs off the EntityMatch and calls the real
# command function with explicit arguments. Command functions are Typer
# commands under the hood, so their unset defaults are typer.ArgumentInfo
# sentinel objects, not usable Python values — every argument they need
# must be passed explicitly here, never omitted.

def _missing(field: str, example: str) -> NoReturn:
    terminal.error(f"I need a {field} for that. Try: {example}")
    raise MissingEntityError(field)


def _route_dashboard(match: EntityMatch) -> None:
    dashboard.dashboard()


def _route_version(match: EntityMatch) -> None:
    version.version()


def _route_init(match: EntityMatch) -> None:
    init.init(path=Path.cwd())


def _route_note_create(match: EntityMatch) -> None:

    title = match.get_str("title")

    if not title:
        _missing("title", 'career note create "My Title"')

    tags = match.get_list("tags") or []

    note.create(title=title, tags=tags)


def _route_note_list(match: EntityMatch) -> None:
    note.list_notes()


def _route_note_open(match: EntityMatch) -> None:

    title = match.get_str("title")

    if not title:
        _missing("title", 'career note open "My Title"')

    note.open_note(title=title)


def _route_note_search(match: EntityMatch) -> None:

    query = match.get_str("query")

    if not query:
        _missing("search term", "career note search python")

    note.search(query=query)


def _route_note_delete(match: EntityMatch) -> None:

    title = match.get_str("title")

    if not title:
        _missing("title", 'career note delete "My Title"')

    note.delete(title=title)


def _route_note_archive(match: EntityMatch) -> None:

    title = match.get_str("title")

    if not title:
        _missing("title", 'career note archive "My Title"')

    note.archive(title=title)


def _route_project_create(match: EntityMatch) -> None:

    name = match.get_str("name")

    if not name:
        _missing("name", "career project create CareerOS")

    projects.create(name=name)


def _route_project_list(match: EntityMatch) -> None:
    projects.list_projects()


def _route_project_open(match: EntityMatch) -> None:

    name = match.get_str("name")

    if not name:
        _missing("name", "career project open CareerOS")

    projects.open_project(name=name)


def _route_project_status(match: EntityMatch) -> None:

    name = match.get_str("name")

    if not name:
        _missing("name", "career project status CareerOS")

    projects.status(name=name)


def _route_project_archive(match: EntityMatch) -> None:

    name = match.get_str("name")

    if not name:
        _missing("name", "career project archive CareerOS")

    projects.archive(name=name)


def _not_yet_implemented(intent_name: str) -> RouteFn:
    """
    Placeholder for intents the Intent Detector already recognizes but no
    Service exists for yet (career.apply, career.rejected, career.next,
    career.today). Honest, not silent — the person gets told exactly
    where this stands rather than getting nothing.
    """

    def handler(match: EntityMatch) -> None:
        terminal.warning(
            f"I understood that as '{intent_name}', but there's no service "
            "built for it yet. Coming in a later sprint."
        )

    return handler


# ==============================================================================
# Route Registry
# ==============================================================================
#
# Keys must match career.language.intents.INTENT_RULES names, with one
# deliberate exception: "help.show" isn't here. It needs the live
# CommandRegistry, which only exists inside main.py — routing it through
# a module-level dict here would mean either a circular import or a stale
# registry. main.py passes its own handler in via `help_handler` instead.
# See test_router.py::test_every_intent_rule_is_routed_or_is_help.

ROUTES: dict[str, RouteFn] = {

    "dashboard.show": _route_dashboard,
    "version.show": _route_version,
    "workspace.init": _route_init,

    "note.create": _route_note_create,
    "note.list": _route_note_list,
    "note.open": _route_note_open,
    "note.search": _route_note_search,
    "note.delete": _route_note_delete,
    "note.archive": _route_note_archive,

    "project.create": _route_project_create,
    "project.list": _route_project_list,
    "project.open": _route_project_open,
    "project.status": _route_project_status,
    "project.archive": _route_project_archive,

    "career.apply": _not_yet_implemented("career.apply"),
    "career.rejected": _not_yet_implemented("career.rejected"),
    "career.next": _not_yet_implemented("career.next"),
    "career.today": _not_yet_implemented("career.today"),
}

HELP_INTENT: str = "help.show"


# ==============================================================================
# Router
# ==============================================================================


class Router:
    """
    Routes an EntityMatch to the command function that handles it.
    """

    @staticmethod
    def route(match: EntityMatch, *, help_handler: RouteFn | None = None) -> RouteResult:
        """
        Route a single EntityMatch.

        Parameters
        ----------
        match:
            The detected intent and its extracted entities.

        help_handler:
            Injected by main.py so `career help` (typed as free text) can
            reach the live CommandRegistry without the Router importing
            main.py. See the ROUTES comment above for why.
        """

        if match.intent == UNKNOWN_INTENT:

            terminal.error(
                "I didn't understand that. Try `career help` to see what I can do."
            )

            return RouteResult(intent=match.intent, handled=False)

        if match.intent == HELP_INTENT:

            if help_handler is not None:
                help_handler(match)
            else:
                terminal.info("Run `career help` to see available commands.")

            return RouteResult(intent=match.intent, handled=True)

        handler = ROUTES.get(match.intent)

        if handler is None:
            raise ValueError(
                f"No route registered for intent '{match.intent}'. "
                "Add one to career.language.router.ROUTES."
            )

        try:
            handler(match)

        except MissingEntityError:
            # _missing() already printed the explanation.
            return RouteResult(intent=match.intent, handled=False)

        except typer.Exit as exc:
            # Command functions raise typer.Exit(0) for a handled non-error
            # stop (e.g. "note already exists") and typer.Exit(1) for a
            # real failure. Either way, the function already printed its
            # own message — the Router's job is just to not let a normal
            # Click control-flow exception escape and crash the caller.
            return RouteResult(intent=match.intent, handled=(exc.exit_code == 0))

        return RouteResult(intent=match.intent, handled=True)

    @staticmethod
    def unrouted_intents() -> frozenset[str]:
        """
        Intent names in INTENT_RULES with no entry in ROUTES, other than
        the deliberate help.show exception. Used by the drift-guard test.
        """

        rule_names = {rule.name for rule in INTENT_RULES}

        return frozenset(rule_names - ROUTES.keys() - {HELP_INTENT})