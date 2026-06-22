"""Tests for the Calculator Facade class."""

import pytest

from app.calculator_config import CalculatorConfig
from app.calculator_repl import Calculator
from app.exceptions import (
    DivisionByZeroError,
    InvalidOperationError,
    NoHistoryError,
)


@pytest.fixture
def calc(tmp_path, monkeypatch):
    """Return a Calculator with a temp CSV and auto_save off."""
    monkeypatch.setenv("HISTORY_FILE", str(tmp_path / "hist.csv"))
    monkeypatch.setenv("AUTO_SAVE", "false")
    for key in ["MAX_HISTORY", "PRECISION", "LOG_LEVEL"]:
        monkeypatch.delenv(key, raising=False)
    cfg = CalculatorConfig()
    return Calculator(config=cfg)


class TestCalculatorFacade:
    # ── Basic arithmetic ───────────────────────────────────────────────────────

    @pytest.mark.parametrize("a, op, b, expected", [
        (3,  "add",      4,  7),
        (10, "subtract", 3,  7),
        (3,  "multiply", 4,  12),
        (10, "divide",   4,  2.5),
        (2,  "power",    8,  256),
        (27, "root",     3,  3.0),
        (5,  "+",        5,  10),
        (5,  "-",        3,  2),
        (4,  "*",        3,  12),
        (9,  "/",        3,  3.0),
    ])
    def test_calculate(self, calc, a, op, b, expected):
        result = calc.calculate(a, op, b)
        assert result == pytest.approx(expected)

    def test_last_result_updated(self, calc):
        calc.calculate(3, "add", 4)
        assert calc.last_result == 7

    def test_last_result_initially_none(self, calc):
        assert calc.last_result is None

    def test_division_by_zero_raises(self, calc):
        with pytest.raises(DivisionByZeroError):
            calc.calculate(5, "divide", 0)

    def test_invalid_operation_raises(self, calc):
        with pytest.raises(InvalidOperationError):
            calc.calculate(5, "modulo", 3)

    # ── History ────────────────────────────────────────────────────────────────

    def test_history_grows_with_calculations(self, calc):
        calc.calculate(1, "add", 2)
        calc.calculate(3, "add", 4)
        df = calc.get_history(10)
        assert len(df) == 2

    def test_clear_history(self, calc):
        calc.calculate(1, "add", 1)
        calc.clear_history()
        assert len(calc.get_history()) == 0

    def test_save_and_load_history(self, calc):
        calc.calculate(5, "multiply", 3)
        calc.save_history()
        calc.clear_history()
        assert len(calc.get_history()) == 0
        calc.load_history()
        assert len(calc.get_history()) == 1

    def test_load_missing_file_raises(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HISTORY_FILE", str(tmp_path / "missing.csv"))
        monkeypatch.setenv("AUTO_SAVE", "false")
        for key in ["MAX_HISTORY", "PRECISION", "LOG_LEVEL"]:
            monkeypatch.delenv(key, raising=False)
        cfg = CalculatorConfig()
        c = Calculator(config=cfg)
        from app.exceptions import HistoryError
        with pytest.raises(HistoryError):
            c.load_history()

    # ── Undo / Redo ────────────────────────────────────────────────────────────

    def test_undo_reverts_last_result(self, calc):
        calc.calculate(2, "add", 3)  # last_result = 5
        calc.calculate(10, "add", 0) # last_result = 10
        calc.undo()
        assert calc.last_result == 5

    def test_undo_when_empty_raises(self, calc):
        with pytest.raises(NoHistoryError):
            calc.undo()

    def test_redo_after_undo(self, calc):
        calc.calculate(4, "add", 4)  # last_result = 8
        calc.undo()
        calc.redo()
        assert calc.last_result == 8

    def test_redo_when_empty_raises(self, calc):
        with pytest.raises(NoHistoryError):
            calc.redo()

    def test_undo_returns_previous(self, calc):
        calc.calculate(1, "add", 1)
        prev = calc.undo()
        assert prev is None  # state before first calculation

    def test_redo_returns_restored(self, calc):
        calc.calculate(3, "add", 3)
        calc.undo()
        restored = calc.redo()
        assert restored == 6

    # ── Default config ─────────────────────────────────────────────────────────

    def test_default_constructor(self, monkeypatch):
        """Calculator() with no args should work (uses default config)."""
        monkeypatch.setenv("AUTO_SAVE", "false")
        monkeypatch.setenv("HISTORY_FILE", "/tmp/default_test_hist.csv")
        for key in ["MAX_HISTORY", "PRECISION", "LOG_LEVEL"]:
            monkeypatch.delenv(key, raising=False)
        c = Calculator()
        assert c.last_result is None
