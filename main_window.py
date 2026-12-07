"""
MODULE: main_window
RESPONSIBILITY: The application window: wires toolbar, answer panel, test-question box, dialogs and pipeline events.
DEPENDS ON: toolbar, answer_panel, settings_dialog, profile_dialog, pipeline, settings_store, profile_store, audio_capture, theme
EXPOSES: MainWindow
"""

import logging
import queue
import tkinter
from dataclasses import replace
from tkinter import messagebox, ttk

import audio_capture
from answer_panel import AnswerPanel
from pipeline import Pipeline
from profile_dialog import ProfileDialog
from profile_store import PROFILE_PATH, load_profile, profile_is_unfilled, save_profile
from settings_dialog import SettingsDialog
from settings_store import LANGUAGE_CODES, SENSITIVITY_THRESHOLDS, SETTINGS_PATH, Settings, save_settings
from theme import apply_theme
from toolbar import Toolbar

logger = logging.getLogger("samtalsstod.window")

EVENT_POLL_INTERVAL_MS: int = 100
MIN_WINDOW_WIDTH: int = 520
MIN_WINDOW_HEIGHT: int = 420
WINDOW_PADDING_PIXELS: int = 16


class MainWindow:
    def __init__(self, pipeline: Pipeline, events: "queue.Queue[tuple[str, object]]", settings: Settings) -> None:
        self.pipeline = pipeline
        self.events = events
        self.settings = settings

        self.root = tkinter.Tk()
        self.root.title("Conversation Support")
        self.root.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        self.root.geometry(settings.window_geometry)
        apply_theme(self.root)

        frame = ttk.Frame(self.root, padding=WINDOW_PADDING_PIXELS)
        frame.pack(fill="both", expand=True)
        self.toolbar = Toolbar(
            frame, SENSITIVITY_THRESHOLDS[settings.sensitivity], list(LANGUAGE_CODES), settings.language,
            self._change_language, self._toggle_listening, self._open_settings,
        )
        self.toolbar.pack(fill="x", pady=(0, 16))
        self.panel = AnswerPanel(frame, settings.font_size)
        self.panel.pack(fill="both", expand=True)

        ttk.Label(frame, text="Try without audio – type a question:", style="Muted.TLabel").pack(anchor="w", pady=(16, 4))
        test_row = ttk.Frame(frame)
        test_row.pack(fill="x")
        self.question_entry = ttk.Entry(test_row)
        self.question_entry.pack(side="left", fill="x", expand=True)
        self.question_entry.bind("<Return>", lambda event: self._ask_typed_question())
        ttk.Button(test_row, text="Ask", command=self._ask_typed_question).pack(side="left", padx=(8, 0))

        self._apply_display_settings()
        self.root.protocol("WM_DELETE_WINDOW", self._close)

    def run(self) -> None:
        self.root.after(EVENT_POLL_INTERVAL_MS, self._poll_events)
        self.root.after(200, self._first_run_steps)
        self.root.mainloop()

    def _first_run_steps(self) -> None:
        """Profile first, then audio source, then start listening on its own."""
        if profile_is_unfilled(load_profile(PROFILE_PATH)):
            messagebox.showinfo(
                "Start with your profile",
                "First write your real details. The answer hints are built only on what you write here.",
                parent=self.root,
            )
            self._edit_profile()
        if self.settings.device_name not in audio_capture.list_input_devices():
            self._open_settings()
        self._start_listening()

    def _apply_display_settings(self) -> None:
        self.root.attributes("-topmost", self.settings.always_on_top)
        self.root.attributes("-alpha", self.settings.transparency_percent / 100)
        self.panel.set_hint_font_size(self.settings.font_size)
        self.toolbar.set_speech_threshold(SENSITIVITY_THRESHOLDS[self.settings.sensitivity])

    def _change_language(self, language_name: str) -> None:
        self.settings = replace(self.settings, language=language_name)
        self.pipeline.set_language(language_name)
        self._save_settings()

    def _save_settings(self) -> None:
        try:
            save_settings(SETTINGS_PATH, self.settings)
        except OSError:
            logger.exception("could not save settings to %s", SETTINGS_PATH)

    def _toggle_listening(self) -> None:
        if self.toolbar.is_running():
            self.pipeline.stop()
        else:
            self._start_listening()

    def _start_listening(self) -> None:
        if not self.settings.device_name:
            self._open_settings()
        if self.settings.device_name:
            self.pipeline.start(self.settings)

    def _open_settings(self) -> None:
        new_settings = SettingsDialog(
            self.root, self.settings, audio_capture.list_input_devices, self._edit_profile
        ).show()
        if new_settings is None:
            return
        was_running: bool = self.toolbar.is_running()
        self.settings = new_settings
        self._save_settings()
        self._apply_display_settings()
        if was_running:
            self.pipeline.stop()
            self.pipeline.start(new_settings)

    def _edit_profile(self) -> None:
        new_text = ProfileDialog(self.root, load_profile(PROFILE_PATH)).show()
        if new_text is not None:
            save_profile(PROFILE_PATH, new_text)

    def _ask_typed_question(self) -> None:
        question_text: str = self.question_entry.get().strip()
        if not question_text:
            return
        self.question_entry.delete(0, "end")
        self.pipeline.ask(question_text)

    def _poll_events(self) -> None:
        while True:
            try:
                kind, payload = self.events.get_nowait()
            except queue.Empty:
                break
            self._handle_event(kind, payload)
        self.root.after(EVENT_POLL_INTERVAL_MS, self._poll_events)

    def _handle_event(self, kind: str, payload: object) -> None:
        if kind == "status":
            self.toolbar.set_status(str(payload))
        elif kind == "level":
            rms, is_collecting = payload
            self.toolbar.set_level(rms, is_collecting)
        elif kind == "question":
            self.panel.add_pending_question(str(payload))
        elif kind == "hints":
            self.panel.set_hints(str(payload))
        elif kind == "error":
            self.toolbar.set_error(str(payload))
        else:
            logger.error("unknown event kind %r", kind)

    def _close(self) -> None:
        self.pipeline.stop()
        self.settings = replace(self.settings, window_geometry=self.root.geometry())
        self._save_settings()
        self.root.destroy()
