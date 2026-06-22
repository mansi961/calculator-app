"""Tests for HistoryManager (Observer pattern + pandas)."""

import os

import pandas as pd
import pytest

from app.calculation import Calculation
from app.exceptions import HistoryError
from app.history import HistoryManager
from app.operations import AddOperation, MultiplyOperation


@pytest.fixture
def tmp_csv(tmp_path):
    """Return a path to a temp CSV that doesn't exist yet."""
    return str(tmp_path / "test_history.csv")


@pytest.fixture
def manager(tmp_csv):
    """Return a fresh HistoryManager with auto_save disabled."""
    return HistoryManager(history_file=tmp_csv, auto_save=False)


class TestHistoryManager:
    def test_starts_empty(self, manager):
        assert len(manager) == 0

    def test_notify_adds_record(self, manager):
        calc = Calculation(2, 3, AddOperation())
        manager.notify_calculation(calc)
        assert len(manager) == 1

    def test_get_all_returns_dataframe(self, manager):
        calc = Calculation(1, 1, AddOperation())
        manager.notify_calculation(calc)
        df = manager.get_all()
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 1

    def test_get_last_limits_rows(self, manager):
        for i in range(1, 6):
            manager.notify_calculation(Calculation(i, 1, AddOperation()))
        df = manager.get_last(3)
        assert len(df) == 3

    def test_get_last_all_when_fewer(self, manager):
        manager.notify_calculation(Calculation(1, 2, AddOperation()))
        df = manager.get_last(10)
        assert len(df) == 1

    def test_clear_removes_all(self, manager):
        manager.notify_calculation(Calculation(1, 1, AddOperation()))
        manager.clear()
        assert len(manager) == 0

    def test_save_creates_file(self, manager, tmp_csv):
        manager.notify_calculation(Calculation(4, 5, MultiplyOperation()))
        manager.save()
        assert os.path.exists(tmp_csv)

    def test_save_and_load_roundtrip(self, tmp_csv):
        m1 = HistoryManager(history_file=tmp_csv, auto_save=False)
        m1.notify_calculation(Calculation(3, 7, AddOperation()))
        m1.save()

        m2 = HistoryManager(history_file=tmp_csv, auto_save=False)
        m2.load()
        assert len(m2) == 1

    def test_load_missing_file_raises(self, tmp_csv):
        m = HistoryManager(history_file=tmp_csv, auto_save=False)
        with pytest.raises(HistoryError):
            m.load()

    def test_auto_save_on_notify(self, tmp_csv):
        m = HistoryManager(history_file=tmp_csv, auto_save=True)
        m.notify_calculation(Calculation(2, 2, MultiplyOperation()))
        assert os.path.exists(tmp_csv)

    def test_columns_present(self, manager):
        manager.notify_calculation(Calculation(1, 2, AddOperation()))
        df = manager.get_all()
        for col in ["operand1", "operand2", "operation", "result", "timestamp"]:
            assert col in df.columns

    @pytest.mark.parametrize("count", [1, 5, 20])
    def test_multiple_calculations(self, manager, count):
        for i in range(count):
            manager.notify_calculation(Calculation(i, 1, AddOperation()))
        assert len(manager) == count

    def test_save_bad_path_raises(self):
        m = HistoryManager(history_file="/nonexistent/path/file.csv", auto_save=False)
        m.notify_calculation(Calculation(1, 1, AddOperation()))
        with pytest.raises(HistoryError):
            m.save()

    def test_load_corrupt_file_raises(self, tmp_csv):
        """Write a non-CSV file to trigger the exception branch in load()."""
        with open(tmp_csv, "w") as f:
            f.write("\x00\x01\x02")  # binary garbage — will still parse as CSV; use bad dtype instead
        # Force a pandas error by making the file a directory name
        import os
        os.makedirs(tmp_csv + "_dir", exist_ok=True)
        m = HistoryManager(history_file=tmp_csv + "_dir", auto_save=False)
        with pytest.raises(HistoryError):
            m.load()
        """HistoryManager loads existing CSV on construction."""
        m1 = HistoryManager(history_file=tmp_csv, auto_save=True)
        m1.notify_calculation(Calculation(9, 3, AddOperation()))
        # Second instance should auto-load the same file.
        m2 = HistoryManager(history_file=tmp_csv, auto_save=False)
        assert len(m2) == 1
