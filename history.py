"""
MODULE: history
RESPONSIBILITY: Keep the list of asked questions with their hints, and the position being viewed.
DEPENDS ON: dataclasses
EXPOSES: HistoryEntry, History, PENDING_HINTS_TEXT
"""

from dataclasses import dataclass

PENDING_HINTS_TEXT: str = "…"


@dataclass
class HistoryEntry:
    question: str
    hints: str


class History:
    def __init__(self) -> None:
        self.entries: list[HistoryEntry] = []
        self.position: int = -1

    def add_pending(self, question: str) -> None:
        """Adds a new question and moves the view to it."""
        self.entries.append(HistoryEntry(question=question, hints=PENDING_HINTS_TEXT))
        self.position = len(self.entries) - 1

    def complete_latest(self, hints: str) -> None:
        if not self.entries:
            raise ValueError("complete_latest called on empty history")
        self.entries[-1].hints = hints

    def current(self) -> HistoryEntry | None:
        if self.position < 0:
            return None
        return self.entries[self.position]

    def can_go_previous(self) -> bool:
        return self.position > 0

    def can_go_next(self) -> bool:
        return 0 <= self.position < len(self.entries) - 1

    def go_previous(self) -> None:
        if self.can_go_previous():
            self.position -= 1

    def go_next(self) -> None:
        if self.can_go_next():
            self.position += 1
