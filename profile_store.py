"""
MODULE: profile_store
RESPONSIBILITY: Read and write the user's profile text (the only facts the hints may use).
DEPENDS ON: pathlib
EXPOSES: PROFILE_PATH, DEFAULT_PROFILE_TEXT, load_profile(), save_profile(), profile_is_unfilled()
"""

from pathlib import Path

PROFILE_PATH: Path = Path(__file__).parent / "profile.md"

DEFAULT_PROFILE_TEXT: str = """## Roll och erfarenhet
- (t.ex. antal år, branscher, titlar)

## Projekt jag är stolt över
- (projekt, vad jag byggde, teknik, resultat)

## Teknik jag kan
- (språk, ramverk, verktyg, hur jag använder AI i mitt arbete)

## Hur jag jobbar
- (testning, kodgranskning, samarbete)

## Tillgänglighet och önskemål
- (timmar per vecka, ersättning, start)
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
