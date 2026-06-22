"""
History module.

Uses a pandas DataFrame as the in-memory store for calculation records.
Supports auto-save to CSV and load from CSV.
Implements the Observer pattern: HistoryManager acts as a subscriber
that gets notified whenever a new calculation is performed.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

import pandas as pd

from app.exceptions import HistoryError

if TYPE_CHECKING:  # pragma: no cover
    from app.calculation import Calculation


class HistoryManager:
    """
    Manages calculation history using a pandas DataFrame.

    Observer role: the Calculator (subject) calls notify_calculation()
    whenever a new Calculation is produced.
    """

    COLUMNS = ["operand1", "operand2", "operation", "result", "timestamp"]

    def __init__(self, history_file: str = "history.csv", auto_save: bool = True) -> None:
        self.history_file = history_file
        self.auto_save = auto_save
        self._df: pd.DataFrame = pd.DataFrame(columns=self.COLUMNS)
        self._load_if_exists()

    # ── Observer interface ─────────────────────────────────────────────────────

    def notify_calculation(self, calculation: "Calculation") -> None:
        """Called by the Calculator subject after each successful computation."""
        record = pd.DataFrame([calculation.to_dict()])
        self._df = pd.concat([self._df, record], ignore_index=True)
        if self.auto_save:
            self.save()

    # ── Public API ─────────────────────────────────────────────────────────────

    def save(self) -> None:
        """Persist the in-memory DataFrame to CSV."""
        try:
            self._df.to_csv(self.history_file, index=False)
        except OSError as e:
            raise HistoryError(f"Could not save history to '{self.history_file}': {e}") from e

    def load(self) -> None:
        """Load history from the configured CSV file."""
        if not os.path.exists(self.history_file):
            raise HistoryError(f"History file '{self.history_file}' does not exist.")
        try:
            self._df = pd.read_csv(self.history_file)
        except Exception as e:
            raise HistoryError(f"Could not load history: {e}") from e

    def clear(self) -> None:
        """Wipe the in-memory history (does NOT delete the CSV file)."""
        self._df = pd.DataFrame(columns=self.COLUMNS)

    def get_all(self) -> pd.DataFrame:
        """Return a copy of the full history DataFrame."""
        return self._df.copy()

    def get_last(self, n: int = 10) -> pd.DataFrame:
        """Return the last *n* records."""
        return self._df.tail(n).copy()

    def __len__(self) -> int:
        return len(self._df)

    # ── Private helpers ────────────────────────────────────────────────────────

    def _load_if_exists(self) -> None:
        """Silently load history on startup if the CSV already exists."""
        if os.path.exists(self.history_file):
            try:
                self._df = pd.read_csv(self.history_file)
            except Exception:  # pragma: no cover — file exists but is unreadable/corrupt
                self._df = pd.DataFrame(columns=self.COLUMNS)  # pragma: no cover
