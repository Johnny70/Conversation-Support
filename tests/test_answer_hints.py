import pytest

from answer_hints import build_system_prompt


def test_profile_text_is_included_in_prompt() -> None:
    prompt = build_system_prompt("- 10 years of C++", "Auto")
    assert "- 10 years of C++" in prompt


def test_empty_profile_is_rejected() -> None:
    with pytest.raises(ValueError):
        build_system_prompt("   \n", "Auto")


def test_auto_language_follows_the_question() -> None:
    prompt = build_system_prompt("- x", "Auto")
    assert "same language as the question" in prompt


def test_fixed_language_is_named_in_prompt() -> None:
    prompt = build_system_prompt("- x", "Swedish")
    assert "interview is held in Swedish" in prompt
    assert "same language as the question" not in prompt
