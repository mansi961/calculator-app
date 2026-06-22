"""
Memento pattern implementation.

CalcMemento  – stores a snapshot of the Calculator's state (last result).
MementoManager – manages the undo / redo stacks.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from app.exceptions import NoHistoryError


@dataclass
class CalcMemento:
    """
    A snapshot of the calculator's state at a point in time.

    Currently captures the last computed result; extend the `state`
    dict to capture additional state fields as needed.
    """

    state: dict = field(default_factory=dict)

    def get_state(self) -> dict:
        """Return the stored state snapshot."""
        return dict(self.state)


class MementoManager:
    """
    Maintains undo and redo stacks of CalcMemento objects.

    The Calculator (originator) calls save_state() before each operation
    and restore_state() / redo_state() for undo / redo commands.
    """

    def __init__(self) -> None:
        self._undo_stack: list[CalcMemento] = []
        self._redo_stack: list[CalcMemento] = []

    # ── Public interface ───────────────────────────────────────────────────────

    def save_state(self, state: dict) -> None:
        """Push a new memento onto the undo stack; clears redo stack."""
        self._undo_stack.append(CalcMemento(state=dict(state)))
        self._redo_stack.clear()

    def undo(self, current_state: dict) -> dict:
        """
        Pop the most recent memento from the undo stack.

        Pushes *current_state* onto the redo stack so it can be restored.
        Raises NoHistoryError when the undo stack is empty.
        """
        if not self._undo_stack:
            raise NoHistoryError("Nothing to undo.")
        self._redo_stack.append(CalcMemento(state=dict(current_state)))
        memento = self._undo_stack.pop()
        return memento.get_state()

    def redo(self, current_state: dict) -> dict:
        """
        Pop the most recent memento from the redo stack.

        Pushes *current_state* back onto the undo stack.
        Raises NoHistoryError when the redo stack is empty.
        """
        if not self._redo_stack:
            raise NoHistoryError("Nothing to redo.")
        self._undo_stack.append(CalcMemento(state=dict(current_state)))
        memento = self._redo_stack.pop()
        return memento.get_state()

    # ── Introspection ──────────────────────────────────────────────────────────

    @property
    def can_undo(self) -> bool:
        """True when there is at least one state to undo to."""
        return bool(self._undo_stack)

    @property
    def can_redo(self) -> bool:
        """True when there is at least one state to redo."""
        return bool(self._redo_stack)

    def undo_count(self) -> int:
        """Return the number of states on the undo stack."""
        return len(self._undo_stack)

    def redo_count(self) -> int:
        """Return the number of states on the redo stack."""
        return len(self._redo_stack)
