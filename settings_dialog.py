"""
MODULE: settings_dialog
RESPONSIBILITY: Modal dialog where the user changes all settings, grouped in labelled sections.
DEPENDS ON: tkinter, settings_store, theme
EXPOSES: SettingsDialog

LAYOUT: column 0 = setting name, column 1 = control, the row below holds a short grey explanation.
"""

import tkinter
from collections.abc import Callable
from dataclasses import replace
from tkinter import messagebox, ttk

from settings_store import (
    FONT_SIZE_LIMITS,
    SENSITIVITY_THRESHOLDS,
    SILENCE_SECONDS_LIMITS,
    TRANSPARENCY_PERCENT_LIMITS,
    WHISPER_MODELS,
    Settings,
    validate_settings,
)
from theme import BACKGROUND, BODY_FONT_SIZE, FONT_FAMILY

DIALOG_PADDING_PIXELS: int = 24
NAME_COLUMN_MIN_WIDTH: int = 190
HINT_WRAP_PIXELS: int = 360
SLIDER_LENGTH_PIXELS: int = 240
VALUE_LABEL_WIDTH_CHARS: int = 6
COMBOBOX_FONT: tuple[str, int] = (FONT_FAMILY, BODY_FONT_SIZE)


class SettingsDialog:
    def __init__(
        self,
        parent: tkinter.Misc,
        settings: Settings,
        list_devices: Callable[[], list[str]],
        on_edit_profile: Callable[[], None],
    ) -> None:
        self.original = settings
        self.list_devices = list_devices
        self.result: Settings | None = None
        self.next_row: int = 0
        self.window = tkinter.Toplevel(parent)
        self.window.title("Settings")
        self.window.configure(bg=BACKGROUND)
        self.window.transient(parent)
        self.window.resizable(False, False)

        self.device_var = tkinter.StringVar(value=settings.device_name)
        self.sensitivity_var = tkinter.StringVar(value=settings.sensitivity)
        self.silence_var = tkinter.DoubleVar(value=settings.silence_seconds)
        self.whisper_var = tkinter.StringVar(value=settings.whisper_model)
        self.font_var = tkinter.DoubleVar(value=settings.font_size)
        self.transparency_var = tkinter.DoubleVar(value=settings.transparency_percent)
        self.topmost_var = tkinter.BooleanVar(value=settings.always_on_top)

        self.body = ttk.Frame(self.window, padding=DIALOG_PADDING_PIXELS)
        self.body.pack(fill="both", expand=True)
        self.body.columnconfigure(0, minsize=NAME_COLUMN_MIN_WIDTH)
        self.body.columnconfigure(1, weight=1)

        self._add_section("Audio", first=True)
        self._build_device_setting()
        self._build_choice_setting("Sensitivity", self.sensitivity_var, list(SENSITIVITY_THRESHOLDS),
                                   "Raise if questions are not picked up. The bar in the main window shows when speech is detected.")
        self._build_slider_setting("Pause after question", self.silence_var, SILENCE_SECONDS_LIMITS, "{:.1f} s",
                                   "How long the agent must be silent before the question counts as finished.")
        self._build_choice_setting("Speech recognition", self.whisper_var, list(WHISPER_MODELS),
                                   "small is the most accurate but slower. Choose base if it feels sluggish.")

        self._add_section("Appearance")
        self._build_slider_setting("Text size", self.font_var, FONT_SIZE_LIMITS, "{:.0f}", "")
        self._build_slider_setting("Transparency", self.transparency_var, TRANSPARENCY_PERCENT_LIMITS, "{:.0f} %", "")
        control = self._add_setting("Window", "")
        ttk.Checkbutton(control, text="Keep on top", variable=self.topmost_var).pack(anchor="w")

        self._add_section("Profile")
        control = self._add_setting("Your details", "The answer hints are built only on what you write here.")
        ttk.Button(control, text="Edit profile…", command=on_edit_profile).pack(anchor="w")

        buttons = ttk.Frame(self.body)
        buttons.grid(row=self.next_row, column=0, columnspan=2, sticky="e", pady=(28, 0))
        ttk.Button(buttons, text="Cancel", command=self.window.destroy).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="Save", style="Primary.TButton", command=self._save).pack(side="left")
        self.window.bind("<Escape>", lambda event: self.window.destroy())
        self.window.bind("<Return>", lambda event: self._save())

    def show(self) -> Settings | None:
        """Blocks until closed. Returns the new settings, or None if cancelled."""
        self.window.grab_set()
        self.window.wait_window()
        return self.result

    def _add_section(self, title: str, first: bool = False) -> None:
        top_gap: int = 0 if first else 24
        ttk.Label(self.body, text=title.upper(), style="Section.TLabel").grid(
            row=self.next_row, column=0, columnspan=2, sticky="w", pady=(top_gap, 4))
        ttk.Separator(self.body).grid(row=self.next_row + 1, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        self.next_row += 2

    def _add_setting(self, name: str, hint: str) -> ttk.Frame:
        """Adds the name, an empty control frame and the hint row. Returns the control frame to fill."""
        ttk.Label(self.body, text=name).grid(row=self.next_row, column=0, sticky="w", pady=(10, 0))
        control = ttk.Frame(self.body)
        control.grid(row=self.next_row, column=1, sticky="ew", pady=(10, 0))
        if hint:
            ttk.Label(self.body, text=hint, style="Muted.TLabel", wraplength=HINT_WRAP_PIXELS, justify="left").grid(
                row=self.next_row + 1, column=1, sticky="w", pady=(4, 0))
        self.next_row += 2
        return control

    def _build_device_setting(self) -> None:
        control = self._add_setting("Audio source", "Choose BlackHole 2ch to capture the agent's voice.")
        self.device_box = ttk.Combobox(control, textvariable=self.device_var, state="readonly",
                                       values=self.list_devices(), font=COMBOBOX_FONT)
        self.device_box.pack(side="left", fill="x", expand=True)
        ttk.Button(control, text="Refresh", command=self._refresh_devices).pack(side="left", padx=(8, 0))

    def _refresh_devices(self) -> None:
        self.device_box.configure(values=self.list_devices())

    def _build_choice_setting(self, name: str, variable: tkinter.StringVar, choices: list[str], hint: str) -> None:
        control = self._add_setting(name, hint)
        ttk.Combobox(control, textvariable=variable, values=choices, state="readonly",
                     width=12, font=COMBOBOX_FONT).pack(anchor="w")

    def _build_slider_setting(self, name: str, variable: tkinter.DoubleVar, limits: tuple[float, float],
                              value_format: str, hint: str) -> None:
        control = self._add_setting(name, hint)
        value_label = ttk.Label(control, text=value_format.format(variable.get()),
                                width=VALUE_LABEL_WIDTH_CHARS, anchor="e")
        value_label.pack(side="right")
        ttk.Scale(control, from_=limits[0], to=limits[1], variable=variable, length=SLIDER_LENGTH_PIXELS,
                  command=lambda raw: value_label.configure(text=value_format.format(float(raw)))
                  ).pack(side="left", fill="x", expand=True, padx=(0, 8))

    def _save(self) -> None:
        if not self.device_var.get():
            messagebox.showwarning("Choose audio source", "Choose which audio source to listen to.", parent=self.window)
            return
        new_settings = replace(
            self.original,
            device_name=self.device_var.get(),
            sensitivity=self.sensitivity_var.get(),
            silence_seconds=round(self.silence_var.get(), 1),
            whisper_model=self.whisper_var.get(),
            font_size=round(self.font_var.get()),
            transparency_percent=round(self.transparency_var.get()),
            always_on_top=self.topmost_var.get(),
        )
        validate_settings(new_settings)
        self.result = new_settings
        self.window.destroy()
