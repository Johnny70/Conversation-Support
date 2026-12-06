"""
MODULE: level_meter
RESPONSIBILITY: Thin bar showing the live audio level, with a tick where speech is detected.
DEPENDS ON: tkinter, theme
EXPOSES: LevelMeter
"""

import tkinter

from theme import MUTED, OK, PANEL, TEXT

METER_HEIGHT_PIXELS: int = 8
FULL_SCALE_IN_THRESHOLDS: int = 4  # the bar is full at 4x the speech threshold; the tick sits at 1x


class LevelMeter(tkinter.Canvas):
    def __init__(self, parent: tkinter.Misc, speech_threshold: float) -> None:
        super().__init__(parent, height=METER_HEIGHT_PIXELS, bg=PANEL, highlightthickness=0)
        self.speech_threshold: float = speech_threshold
        self.level: float = 0.0
        self.bind("<Configure>", lambda event: self._redraw())

    def set_speech_threshold(self, speech_threshold: float) -> None:
        self.speech_threshold = speech_threshold
        self._redraw()

    def set_level(self, level: float) -> None:
        self.level = level
        self._redraw()

    def _redraw(self) -> None:
        self.delete("all")
        width: int = self.winfo_width()
        full_scale: float = self.speech_threshold * FULL_SCALE_IN_THRESHOLDS
        filled_fraction: float = min(1.0, self.level / full_scale)
        bar_color: str = OK if self.level >= self.speech_threshold else MUTED
        self.create_rectangle(0, 0, width * filled_fraction, METER_HEIGHT_PIXELS, fill=bar_color, width=0)
        tick_x: float = width / FULL_SCALE_IN_THRESHOLDS
        self.create_line(tick_x, 0, tick_x, METER_HEIGHT_PIXELS, fill=TEXT)
