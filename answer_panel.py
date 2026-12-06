"""
MODULE: answer_panel
RESPONSIBILITY: Show the question and its hints in large text, with back/forward through earlier questions.
DEPENDS ON: tkinter, history, theme
EXPOSES: AnswerPanel
"""

import tkinter
from tkinter import ttk

from history import History
from theme import BACKGROUND, FONT_FAMILY, MUTED, TEXT

EMPTY_STATE_TEXT: str = "Väntar på första frågan.\nTryck Starta, eller skriv en testfråga nedanför."
QUESTION_FONT_SIZE: int = 14
MIN_WRAP_PIXELS: int = 200
SIDE_PADDING_PIXELS: int = 8


class AnswerPanel(ttk.Frame):
    def __init__(self, parent: tkinter.Misc, hint_font_size: int) -> None:
        super().__init__(parent)
        self.history = History()
        self.question_label = tkinter.Label(
            self, fg=MUTED, bg=BACKGROUND, font=(FONT_FAMILY, QUESTION_FONT_SIZE), justify="left", anchor="w",
        )
        self.question_label.pack(fill="x", padx=SIDE_PADDING_PIXELS, pady=(0, 10))
        self.hint_label = tkinter.Label(
            self, fg=TEXT, bg=BACKGROUND, font=(FONT_FAMILY, hint_font_size, "bold"), justify="left", anchor="nw",
        )
        self.hint_label.pack(fill="both", expand=True, padx=SIDE_PADDING_PIXELS)

        navigation = ttk.Frame(self)
        navigation.pack(fill="x", pady=(8, 0))
        self.previous_button = ttk.Button(navigation, text="‹ Föregående", command=self._go_previous)
        self.previous_button.pack(side="left")
        self.position_label = ttk.Label(navigation, style="Muted.TLabel", width=8, anchor="center")
        self.position_label.pack(side="left", padx=8)
        self.next_button = ttk.Button(navigation, text="Nästa ›", command=self._go_next)
        self.next_button.pack(side="left")

        self.bind("<Configure>", self._update_wraplength)
        self._render()

    def add_pending_question(self, question_text: str) -> None:
        self.history.add_pending(question_text)
        self._render()

    def set_hints(self, hint_text: str) -> None:
        self.history.complete_latest(hint_text)
        self._render()

    def set_hint_font_size(self, hint_font_size: int) -> None:
        self.hint_label.configure(font=(FONT_FAMILY, hint_font_size, "bold"))

    def _go_previous(self) -> None:
        self.history.go_previous()
        self._render()

    def _go_next(self) -> None:
        self.history.go_next()
        self._render()

    def _update_wraplength(self, event: tkinter.Event) -> None:
        wrap_pixels: int = max(MIN_WRAP_PIXELS, event.width - 2 * SIDE_PADDING_PIXELS)
        self.question_label.configure(wraplength=wrap_pixels)
        self.hint_label.configure(wraplength=wrap_pixels)

    def _render(self) -> None:
        entry = self.history.current()
        if entry is None:
            self.question_label.configure(text="")
            self.hint_label.configure(text=EMPTY_STATE_TEXT, fg=MUTED)
            self.position_label.configure(text="")
        else:
            self.question_label.configure(text=f"“{entry.question}”")
            self.hint_label.configure(text=entry.hints, fg=TEXT)
            self.position_label.configure(text=f"{self.history.position + 1} av {len(self.history.entries)}")
        self.previous_button.configure(state="normal" if self.history.can_go_previous() else "disabled")
        self.next_button.configure(state="normal" if self.history.can_go_next() else "disabled")
