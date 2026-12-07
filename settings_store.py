"""
MODULE: settings_store
RESPONSIBILITY: Define the user settings, validate them, and load/save them as JSON.
DEPENDS ON: json, dataclasses, pathlib
EXPOSES: Settings, SETTINGS_PATH, SENSITIVITY_THRESHOLDS, WHISPER_MODELS, limits, validate_settings(), load_settings(), save_settings()
"""

import json
import logging
from dataclasses import asdict, dataclass, fields
from pathlib import Path

logger = logging.getLogger("samtalsstod.settings")

SETTINGS_PATH: Path = Path(__file__).parent / "settings.json"

SENSITIVITY_THRESHOLDS: dict[str, float] = {"Low": 0.02, "Medium": 0.01, "High": 0.005}
LANGUAGE_CODES: dict[str, str | None] = {
    "Auto": None,
    "English": "en",
    "Swedish": "sv",
}
WHISPER_MODELS: tuple[str, ...] = ("tiny", "base", "small")
SILENCE_SECONDS_LIMITS: tuple[float, float] = (0.6, 3.0)
FONT_SIZE_LIMITS: tuple[int, int] = (14, 40)
TRANSPARENCY_PERCENT_LIMITS: tuple[int, int] = (50, 100)


@dataclass(frozen=True)
class Settings:
    device_name: str = ""
    sensitivity: str = "Medium"
    silence_seconds: float = 1.2
    whisper_model: str = "small"
    language: str = "Auto"
    font_size: int = 22
    transparency_percent: int = 95
    always_on_top: bool = True
    window_geometry: str = "640x540+100+100"


def validate_settings(settings: Settings) -> None:
    """Raises ValueError with a readable message if any value is out of range."""
    if settings.sensitivity not in SENSITIVITY_THRESHOLDS:
        raise ValueError(f"sensitivity must be one of {list(SENSITIVITY_THRESHOLDS)}, got {settings.sensitivity!r}")
    if settings.language not in LANGUAGE_CODES:
        raise ValueError(f"language must be one of {list(LANGUAGE_CODES)}, got {settings.language!r}")
    if settings.whisper_model not in WHISPER_MODELS:
        raise ValueError(f"whisper_model must be one of {WHISPER_MODELS}, got {settings.whisper_model!r}")
    low, high = SILENCE_SECONDS_LIMITS
    if not low <= settings.silence_seconds <= high:
        raise ValueError(f"silence_seconds must be between {low} and {high}, got {settings.silence_seconds}")
    low_font, high_font = FONT_SIZE_LIMITS
    if not low_font <= settings.font_size <= high_font:
        raise ValueError(f"font_size must be between {low_font} and {high_font}, got {settings.font_size}")
    low_alpha, high_alpha = TRANSPARENCY_PERCENT_LIMITS
    if not low_alpha <= settings.transparency_percent <= high_alpha:
        raise ValueError(f"transparency_percent must be between {low_alpha} and {high_alpha}")


def load_settings(path: Path) -> Settings:
    """Returns default settings if the file is missing or invalid (invalid is logged)."""
    if not path.exists():
        return Settings()
    try:
        raw: dict = json.loads(path.read_text(encoding="utf-8"))
        known_names: set[str] = {field.name for field in fields(Settings)}
        settings = Settings(**{name: value for name, value in raw.items() if name in known_names})
        validate_settings(settings)
        return settings
    except (OSError, json.JSONDecodeError, TypeError, ValueError, AttributeError):
        logger.exception("could not read settings from %s, using defaults", path)
        return Settings()


def save_settings(path: Path, settings: Settings) -> None:
    validate_settings(settings)
    path.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
