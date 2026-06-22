"""Tests for CalcMemento and MementoManager."""

import pytest

from app.calculator_memento import CalcMemento, MementoManager
from app.exceptions import NoHistoryError


class TestCalcMemento:
    def test_stores_state(self):
        m = CalcMemento(state={"last_result": 42.0})
        assert m.get_state() == {"last_result": 42.0}

    def test_get_state_returns_copy(self):
        m = CalcMemento(state={"last_result": 5.0})
        s = m.get_state()
        s["last_result"] = 999
        assert m.get_state()["last_result"] == 5.0

    def test_default_state_is_empty(self):
        m = CalcMemento()
        assert m.get_state() == {}

    @pytest.mark.parametrize("state", [
        {"last_result": 0},
        {"last_result": -99.5},
        {"last_result": None},
        {"x": 1, "y": 2},
    ])
    def test_various_states(self, state):
        m = CalcMemento(state=state)
        assert m.get_state() == state


class TestMementoManager:
    def test_initially_cannot_undo(self):
        mm = MementoManager()
        assert not mm.can_undo

    def test_initially_cannot_redo(self):
        mm = MementoManager()
        assert not mm.can_redo

    def test_save_state_enables_undo(self):
        mm = MementoManager()
        mm.save_state({"last_result": 10})
        assert mm.can_undo

    def test_undo_restores_state(self):
        mm = MementoManager()
        mm.save_state({"last_result": 10})
        state = mm.undo({"last_result": 20})
        assert state == {"last_result": 10}

    def test_undo_enables_redo(self):
        mm = MementoManager()
        mm.save_state({"last_result": 5})
        mm.undo({"last_result": 10})
        assert mm.can_redo

    def test_redo_restores_state(self):
        mm = MementoManager()
        mm.save_state({"last_result": 5})
        mm.undo({"last_result": 10})
        state = mm.redo({"last_result": 5})
        assert state == {"last_result": 10}

    def test_undo_empty_raises(self):
        mm = MementoManager()
        with pytest.raises(NoHistoryError):
            mm.undo({"last_result": 0})

    def test_redo_empty_raises(self):
        mm = MementoManager()
        with pytest.raises(NoHistoryError):
            mm.redo({"last_result": 0})

    def test_save_clears_redo_stack(self):
        mm = MementoManager()
        mm.save_state({"last_result": 1})
        mm.undo({"last_result": 2})
        assert mm.can_redo
        mm.save_state({"last_result": 3})
        assert not mm.can_redo

    def test_undo_count(self):
        mm = MementoManager()
        mm.save_state({"last_result": 1})
        mm.save_state({"last_result": 2})
        assert mm.undo_count() == 2

    def test_redo_count(self):
        mm = MementoManager()
        mm.save_state({"last_result": 1})
        mm.undo({"last_result": 2})
        assert mm.redo_count() == 1

    @pytest.mark.parametrize("n_saves", [1, 3, 5])
    def test_multiple_undos(self, n_saves):
        mm = MementoManager()
        for i in range(n_saves):
            mm.save_state({"last_result": i})
        for _ in range(n_saves):
            mm.undo({"last_result": 99})
        assert not mm.can_undo
