import pytest

from answer_hints import build_system_prompt


def test_profile_text_is_included_in_prompt() -> None:
    prompt = build_system_prompt("- 10 years of C++")
    assert "- 10 years of C++" in prompt


def test_empty_profile_is_rejected() -> None:
    with pytest.raises(ValueError):
        build_system_prompt("   \n")
