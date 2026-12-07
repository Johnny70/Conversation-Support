import json
from dataclasses import replace
from pathlib import Path

import pytest

from settings_store import Settings, load_settings, save_settings, validate_settings


def test_missing_file_gives_defaults(tmp_path: Path) -> None:
    assert load_settings(tmp_path / "none.json") == Settings()


def test_save_then_load_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    settings = replace(Settings(), device_name="BlackHole 2ch", font_size=30, always_on_top=False)
    save_settings(path, settings)
    assert load_settings(path) == settings


def test_invalid_value_in_file_gives_defaults(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"font_size": 999}), encoding="utf-8")
    assert load_settings(path) == Settings()


def test_corrupt_file_gives_defaults(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text("{not json", encoding="utf-8")
    assert load_settings(path) == Settings()


def test_unknown_keys_in_file_are_ignored(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"device_name": "Mic", "old_option": 1}), encoding="utf-8")
    assert load_settings(path).device_name == "Mic"


@pytest.mark.parametrize("field,value", [
    ("sensitivity", "Extrem"),
    ("whisper_model", "huge"),
    ("language", "Klingon"),
    ("silence_seconds", 0.1),
    ("font_size", 5),
    ("transparency_percent", 10),
])
def test_validate_rejects_out_of_range(field: str, value: object) -> None:
    with pytest.raises(ValueError):
        validate_settings(replace(Settings(), **{field: value}))
