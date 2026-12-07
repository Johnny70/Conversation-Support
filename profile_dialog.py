"""
MODULE: profile_dialog
RESPONSIBILITY: Modal editor for the profile text.
DEPENDS ON: tkinter, theme
EXPOSES: ProfileDialog
"""

import tkinter
from tkinter import messagebox, ttk

from theme import BACKGROUND, BODY_FONT_SIZE, FONT_FAMILY, PANEL, TEXT

DIALOG_GEOMETRY: str = "620x560"
INTRO_TEXT: str = (
    "Only write things that are true. The answer hints are built only on this text, "
    "and changes apply from the next question."
)


class ProfileDialog:
    def __init__(self, parent: tkinter.Misc, initial_text: str) -> None:
        self.result: str | None = None
        self.window = tkinter.Toplevel(parent)
        self.window.title("Your profile")
        self.window.configure(bg=BACKGROUND)
        self.window.geometry(DIALOG_GEOMETRY)
        self.window.transient(parent)

        ttk.Label(self.window, text=INTRO_TEXT, style="Muted.TLabel", wraplength=560).pack(
            anchor="w", padx=16, pady=(16, 8)
        )
        text_frame = ttk.Frame(self.window)
        text_frame.pack(fill="both", expand=True, padx=16)
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")
        self.text_box = tkinter.Text(
            text_frame, bg=PANEL, fg=TEXT, insertbackground=TEXT, wrap="word", undo=True,
            font=(FONT_FAMILY, BODY_FONT_SIZE), borderwidth=0, highlightthickness=0, padx=10, pady=10,
            yscrollcommand=scrollbar.set,
        )
        self.text_box.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.text_box.yview)
        self.text_box.insert("1.0", initial_text)

        buttons = ttk.Frame(self.window)
        buttons.pack(fill="x", padx=16, pady=16)
        ttk.Button(buttons, text="Save", style="Primary.TButton", command=self._save).pack(side="right")
        ttk.Button(buttons, text="Cancel", command=self.window.destroy).pack(side="right", padx=(0, 8))
        self.window.bind("<Escape>", lambda event: self.window.destroy())

    def show(self) -> str | None:
        """Blocks until closed. Returns the new text, or None if cancelled."""
        self.window.grab_set()
        self.text_box.focus_set()
        self.window.wait_window()
        return self.result

    def _save(self) -> None:
        new_text: str = self.text_box.get("1.0", "end").strip()
        if not new_text:
            messagebox.showwarning("Profile is empty", "Write something about yourself before saving.", parent=self.window)
            return
        self.result = new_text + "\n"
        self.window.destroy()
