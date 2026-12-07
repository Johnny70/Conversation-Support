"""
MODULE: toolbar
RESPONSIBILITY: Top bar with status text, start/stop button, settings button and level meter.
DEPENDS ON: tkinter, theme, level_meter
EXPOSES: Toolbar
"""

import tkinter
from collections.abc import Callable
from tkinter import ttk

from level_meter import LevelMeter
from theme import ACCENT, BACKGROUND, ERROR, FONT_FAMILY, MUTED, OK, WARN

STATUS_DISPLAY: dict[str, tuple[str, str]] = {
    "stopped": ("Not listening", MUTED),
    "loading": ("Preparing speech recognition… (the first time can take a few minutes)", WARN),
    "listening": ("Listening", OK),
    "hearing": ("Hearing a question…", ACCENT),
    "transcribing": ("Transcribing the question…", ACCENT),
    "thinking": ("Preparing answer hints…", ACCENT),
}
RUNNING_STATUSES: tuple[str, ...] = ("listening", "hearing", "transcribing", "thinking")


class Toolbar(ttk.Frame):
    def __init__(
        self,
        parent: tkinter.Misc,
        speech_threshold: float,
        on_toggle: Callable[[], None],
        on_open_settings: Callable[[], None],
    ) -> None:
        super().__init__(parent)
        self.status_code: str = "stopped"
        self.shown_code: str = ""

        self.dot_label = tkinter.Label(self, text="●", bg=BACKGROUND, font=(FONT_FAMILY, 16))
        self.dot_label.grid(row=0, column=0, padx=(0, 8))
        self.status_label = ttk.Label(self)
        self.status_label.grid(row=0, column=1, sticky="w")
        self.columnconfigure(1, weight=1)
        self.toggle_button = ttk.Button(self, command=on_toggle)
        self.toggle_button.grid(row=0, column=2, padx=(8, 8))
        ttk.Button(self, text="Settings", command=on_open_settings).grid(row=0, column=3)
        self.meter = LevelMeter(self, speech_threshold)
        self.meter.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(10, 0))
        self._show("stopped")

    def is_running(self) -> bool:
        return self.status_code in RUNNING_STATUSES

    def set_status(self, status_code: str) -> None:
        self.status_code = status_code
        self._show(status_code)

    def set_error(self, message: str) -> None:
        self.status_code = "stopped"
        self._show("stopped")
        self.dot_label.configure(fg=ERROR)
        self.status_label.configure(text=message)

    def set_level(self, rms: float, is_collecting: bool) -> None:
        self.meter.set_level(rms)
        if self.status_code == "listening":
            self._show("hearing" if is_collecting else "listening")

    def set_speech_threshold(self, speech_threshold: float) -> None:
        self.meter.set_speech_threshold(speech_threshold)

    def _show(self, display_code: str) -> None:
        if display_code == self.shown_code:
            return
        self.shown_code = display_code
        text, color = STATUS_DISPLAY[display_code]
        self.dot_label.configure(fg=color)
        self.status_label.configure(text=text)
        if self.status_code in RUNNING_STATUSES:
            self.toggle_button.configure(text="Stop", style="TButton", state="normal")
        elif self.status_code == "loading":
            self.toggle_button.configure(text="Start", style="Primary.TButton", state="disabled")
        else:
            self.toggle_button.configure(text="Start", style="Primary.TButton", state="normal")
