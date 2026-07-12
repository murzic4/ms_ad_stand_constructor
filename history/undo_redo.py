from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class HistoryAction:
    description: str
    execute_fn: Callable[[], None]
    undo_fn: Callable[[], None]


class HistoryManager:
    def __init__(self, max_depth: int = 200):
        self._undo_stack: list[HistoryAction] = []
        self._redo_stack: list[HistoryAction] = []
        self._max_depth = max_depth
        self._on_change: Callable[[], None] | None = None

    def set_on_change(self, callback: Callable[[], None]):
        self._on_change = callback

    def execute(self, action: HistoryAction):
        try:
            action.execute_fn()
        except Exception:
            return
        self._undo_stack.append(action)
        self._redo_stack.clear()
        if len(self._undo_stack) > self._max_depth:
            self._undo_stack.pop(0)
        if self._on_change:
            self._on_change()

    def undo(self) -> str | None:
        if not self._undo_stack:
            return None
        action = self._undo_stack.pop()
        action.undo_fn()
        self._redo_stack.append(action)
        if self._on_change:
            self._on_change()
        return action.description

    def redo(self) -> str | None:
        if not self._redo_stack:
            return None
        action = self._redo_stack.pop()
        action.execute_fn()
        self._undo_stack.append(action)
        if self._on_change:
            self._on_change()
        return action.description

    @property
    def can_undo(self) -> bool:
        return len(self._undo_stack) > 0

    @property
    def can_redo(self) -> bool:
        return len(self._redo_stack) > 0

    @property
    def undo_description(self) -> str | None:
        if self._undo_stack:
            return self._undo_stack[-1].description
        return None

    @property
    def redo_description(self) -> str | None:
        if self._redo_stack:
            return self._redo_stack[-1].description
        return None

    def clear(self):
        self._undo_stack.clear()
        self._redo_stack.clear()
        if self._on_change:
            self._on_change()
