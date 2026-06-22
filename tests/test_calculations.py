"""Tests for Calculation dataclass."""

import pytest

from app.calculation import Calculation
from app.exceptions import DivisionByZeroError
from app.operations import (
    AddOperation,
    DivideOperation,
    MultiplyOperation,
    SubtractOperation,
    PowerOperation,
    RootOperation,
)


class TestCalculation:
    @pytest.mark.parametrize("a, b, op, expected_result, expected_symbol", [
        (3, 4, AddOperation(),      7,    "+"),
        (10, 6, SubtractOperation(), 4,   "-"),
        (3, 5, MultiplyOperation(),  15,  "*"),
        (10, 4, DivideOperation(),   2.5, "/"),
        (2, 8, PowerOperation(),     256, "**"),
        (27, 3, RootOperation(),     3.0, "root"),
    ])
    def test_result_computed_on_init(self, a, b, op, expected_result, expected_symbol):
        calc = Calculation(a, b, op)
        assert calc.result == pytest.approx(expected_result)
        assert calc.operation.symbol == expected_symbol

    def test_to_dict_keys(self):
        calc = Calculation(2, 3, AddOperation())
        d = calc.to_dict()
        assert set(d.keys()) == {"operand1", "operand2", "operation", "result", "timestamp"}

    def test_to_dict_values(self):
        calc = Calculation(2, 3, AddOperation())
        d = calc.to_dict()
        assert d["operand1"] == 2
        assert d["operand2"] == 3
        assert d["operation"] == "+"
        assert d["result"] == 5

    def test_str_representation(self):
        calc = Calculation(2, 3, AddOperation())
        assert str(calc) == "2 + 3 = 5"

    def test_timestamp_is_string(self):
        calc = Calculation(1, 1, AddOperation())
        assert isinstance(calc.timestamp, str)
        assert len(calc.timestamp) > 0

    def test_division_by_zero_propagates(self):
        with pytest.raises(DivisionByZeroError):
            Calculation(5, 0, DivideOperation())

    @pytest.mark.parametrize("a, b", [
        (0, 0),
        (-1, -1),
        (1_000_000, 2),
        (0.1, 0.2),
    ])
    def test_various_add_inputs(self, a, b):
        calc = Calculation(a, b, AddOperation())
        assert calc.result == pytest.approx(a + b)
