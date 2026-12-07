"""
MODULE: profile_store
RESPONSIBILITY: Read and write the user's profile text (the only facts the hints may use).
DEPENDS ON: pathlib
EXPOSES: PROFILE_PATH, DEFAULT_PROFILE_TEXT, load_profile(), save_profile(), profile_is_unfilled()
"""

from pathlib import Path

PROFILE_PATH: Path = Path(__file__).parent / "profile.md"

DEFAULT_PROFILE_TEXT: str = """## Role and experience
- (e.g. years, industries, job titles)

## Projects I am proud of
- (project, what I built, technology, result)

## Skills
- (languages, frameworks, tools, how I use AI in my work)

## How I work
- (testing, code review, collaboration)

## Availability and wishes
- (hours per week, compensation, start date)
"""


def load_profile(path: Path) -> str:
    """Creates the file from the template if it does not exist yet."""
    if not path.exists():
        path.write_text(DEFAULT_PROFILE_TEXT, encoding="utf-8")
    return path.read_text(encoding="utf-8")


def save_profile(path: Path, profile_text: str) -> None:
    path.write_text(profile_text, encoding="utf-8")


def profile_is_unfilled(profile_text: str) -> bool:
    return profile_text.strip() in ("", DEFAULT_PROFILE_TEXT.strip())
