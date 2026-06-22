"""Tests for custom exceptions hierarchy."""

import pytest

from app.exceptions import (
    CalculatorError,
    ConfigurationError,
    DivisionByZeroError,
    HistoryError,
    InvalidInputError,
    InvalidOperationError,
    NegativeRootError,
    NoHistoryError,
)


class TestExceptionHierarchy:
    def test_division_by_zero_is_calculator_error(self):
        assert issubclass(DivisionByZeroError, CalculatorError)

    def test_invalid_operation_is_calculator_error(self):
        assert issubclass(InvalidOperationError, CalculatorError)

    def test_invalid_input_is_calculator_error(self):
        assert issubclass(InvalidInputError, CalculatorError)

    def test_negative_root_is_calculator_error(self):
        assert issubclass(NegativeRootError, CalculatorError)

    def test_configuration_error_is_calculator_error(self):
        assert issubclass(ConfigurationError, CalculatorError)

    def test_history_error_is_calculator_error(self):
        assert issubclass(HistoryError, CalculatorError)

    def test_no_history_is_history_error(self):
        assert issubclass(NoHistoryError, HistoryError)

    def test_all_are_exceptions(self):
        for cls in [
            CalculatorError, DivisionByZeroError, InvalidOperationError,
            InvalidInputError, NegativeRootError, ConfigurationError,
            HistoryError, NoHistoryError,
        ]:
            assert issubclass(cls, Exception)

    @pytest.mark.parametrize("exc_class, message", [
        (DivisionByZeroError,   "div by zero"),
        (InvalidOperationError, "bad op"),
        (InvalidInputError,     "bad input"),
        (NegativeRootError,     "neg root"),
        (ConfigurationError,    "config err"),
        (HistoryError,          "hist err"),
        (NoHistoryError,        "no hist"),
    ])
    def test_exception_message(self, exc_class, message):
        exc = exc_class(message)
        assert str(exc) == message

    def test_raise_and_catch_calculator_error(self):
        with pytest.raises(CalculatorError):
            raise DivisionByZeroError("test")

    def test_raise_and_catch_history_error(self):
        with pytest.raises(HistoryError):
            raise NoHistoryError("test")
