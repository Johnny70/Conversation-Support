import pytest

from history import PENDING_HINTS_TEXT, History


def test_empty_history_has_no_current_entry() -> None:
    history = History()
    assert history.current() is None
    assert not history.can_go_previous()
    assert not history.can_go_next()


def test_new_question_is_pending_and_current() -> None:
    history = History()
    history.add_pending("Vem är du?")
    assert history.current().question == "Vem är du?"
    assert history.current().hints == PENDING_HINTS_TEXT


def test_complete_latest_sets_hints() -> None:
    history = History()
    history.add_pending("Fråga")
    history.complete_latest("Svar")
    assert history.current().hints == "Svar"


def test_complete_latest_on_empty_history_raises() -> None:
    with pytest.raises(ValueError):
        History().complete_latest("Svar")


def test_navigation_between_entries() -> None:
    history = History()
    history.add_pending("ett")
    history.add_pending("två")
    assert history.can_go_previous()
    history.go_previous()
    assert history.current().question == "ett"
    assert history.can_go_next()
    history.go_next()
    assert history.current().question == "två"


def test_new_question_jumps_to_newest_even_when_viewing_older() -> None:
    history = History()
    history.add_pending("ett")
    history.add_pending("två")
    history.go_previous()
    history.add_pending("tre")
    assert history.current().question == "tre"
