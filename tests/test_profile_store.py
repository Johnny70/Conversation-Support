from pathlib import Path

from profile_store import DEFAULT_PROFILE_TEXT, load_profile, profile_is_unfilled, save_profile


def test_load_creates_template_when_missing(tmp_path: Path) -> None:
    path = tmp_path / "profile.md"
    assert load_profile(path) == DEFAULT_PROFILE_TEXT
    assert path.exists()


def test_save_then_load_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "profile.md"
    save_profile(path, "- 10 år C++\n")
    assert load_profile(path) == "- 10 år C++\n"


def test_template_and_empty_text_count_as_unfilled() -> None:
    assert profile_is_unfilled(DEFAULT_PROFILE_TEXT)
    assert profile_is_unfilled("  \n")


def test_edited_text_counts_as_filled() -> None:
    assert not profile_is_unfilled("- 10 år C++")
