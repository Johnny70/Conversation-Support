"""
MODULE: theme
RESPONSIBILITY: Colours, font family and ttk styling shared by all windows.
DEPENDS ON: tkinter
EXPOSES: colour constants, FONT_FAMILY, apply_theme()
"""

import tkinter
from tkinter import ttk

BACKGROUND: str = "#14181d"
PANEL: str = "#1c2229"
PANEL_HOVER: str = "#2a333d"
TEXT: str = "#f2f5f7"
MUTED: str = "#8a99a8"
ACCENT: str = "#4aa3ff"
ACCENT_HOVER: str = "#6bb6ff"
ACCENT_TEXT: str = "#08121c"
OK: str = "#3ecf8e"
WARN: str = "#f5a623"
ERROR: str = "#ff6b6b"
FONT_FAMILY: str = "Helvetica"
BODY_FONT_SIZE: int = 13


def apply_theme(root: tkinter.Misc) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")
    root.configure(bg=BACKGROUND)
    body_font = (FONT_FAMILY, BODY_FONT_SIZE)

    style.configure(".", background=BACKGROUND, foreground=TEXT, fieldbackground=PANEL, font=body_font)
    style.configure("TLabel", background=BACKGROUND, foreground=TEXT)
    style.configure("Muted.TLabel", foreground=MUTED, font=(FONT_FAMILY, BODY_FONT_SIZE - 1))
    style.configure("TButton", background=PANEL, foreground=TEXT, padding=(12, 6), borderwidth=0, focuscolor=PANEL)
    style.map("TButton", background=[("active", PANEL_HOVER), ("disabled", BACKGROUND)], foreground=[("disabled", MUTED)])
    style.configure("Primary.TButton", background=ACCENT, foreground=ACCENT_TEXT)
    style.map("Primary.TButton", background=[("active", ACCENT_HOVER), ("disabled", PANEL)], foreground=[("disabled", MUTED)])
    style.configure(
        "TCheckbutton", background=BACKGROUND, foreground=TEXT, indicatorbackground=PANEL,
        indicatorforeground=ACCENT_TEXT, indicatormargin=(0, 0, 8, 0), focuscolor=BACKGROUND,
    )
    style.map(
        "TCheckbutton", indicatorbackground=[("selected", ACCENT), ("active", PANEL_HOVER)],
        background=[("active", BACKGROUND)],
    )
    style.configure("TEntry", fieldbackground=PANEL, foreground=TEXT, insertcolor=TEXT, borderwidth=0, padding=6)
    style.configure("TCombobox", fieldbackground=PANEL, background=PANEL, foreground=TEXT, arrowcolor=TEXT, borderwidth=0, padding=4)
    style.map("TCombobox", fieldbackground=[("readonly", PANEL)], foreground=[("readonly", TEXT)])
    style.configure("Section.TLabel", foreground=ACCENT, font=(FONT_FAMILY, BODY_FONT_SIZE - 2, "bold"))
    style.configure("TSeparator", background=PANEL_HOVER)
    style.configure(
        "Horizontal.TScale", background=ACCENT, troughcolor=PANEL, lightcolor=ACCENT, darkcolor=ACCENT,
        bordercolor=PANEL, sliderlength=20, sliderrelief="flat",
    )
    root.option_add("*TCombobox*Listbox.font", (FONT_FAMILY, BODY_FONT_SIZE))
    root.option_add("*TCombobox*Listbox.background", PANEL)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground", ACCENT_TEXT)
