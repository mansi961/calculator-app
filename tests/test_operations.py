"""Tests for operations module (Strategy + Factory patterns)."""

import pytest

from app.exceptions import (
    DivisionByZeroError,
    InvalidOperationError,
    NegativeRootError,
)
from app.operations import (
    AddOperation,
    DivideOperation,
    MultiplyOperation,
    OperationFactory,
    PowerOperation,
    RootOperation,
    SubtractOperation,
)


# ── Strategy tests ─────────────────────────────────────────────────────────────

class TestAddOperation:
    @pytest.mark.parametrize("a, b, expected", [
        (2, 3, 5),
        (-1, 1, 0),
        (0, 0, 0),
        (1.5, 2.5, 4.0),
        (-5, -3, -8),
    ])
    def test_execute(self, a, b, expected):
        assert AddOperation().execute(a, b) == expected

    def test_symbol(self):
        assert AddOperation().symbol == "+"


class TestSubtractOperation:
    @pytest.mark.parametrize("a, b, expected", [
        (5, 3, 2),
        (0, 0, 0),
        (-1, -1, 0),
        (10, 15, -5),
        (3.5, 1.5, 2.0),
    ])
    def test_execute(self, a, b, expected):
        assert SubtractOperation().execute(a, b) == expected

    def test_symbol(self):
        assert SubtractOperation().symbol == "-"


class TestMultiplyOperation:
    @pytest.mark.parametrize("a, b, expected", [
        (2, 3, 6),
        (0, 100, 0),
        (-2, 3, -6),
        (-2, -3, 6),
        (1.5, 2, 3.0),
    ])
    def test_execute(self, a, b, expected):
        assert MultiplyOperation().execute(a, b) == expected

    def test_symbol(self):
        assert MultiplyOperation().symbol == "*"


class TestDivideOperation:
    @pytest.mark.parametrize("a, b, expected", [
        (10, 2, 5.0),
        (7, 2, 3.5),
        (-6, 3, -2.0),
        (0, 5, 0.0),
        (1, 4, 0.25),
    ])
    def test_execute(self, a, b, expected):
        assert DivideOperation().execute(a, b) == expected

    def test_divide_by_zero(self):
        with pytest.raises(DivisionByZeroError):
            DivideOperation().execute(5, 0)

    def test_symbol(self):
        assert DivideOperation().symbol == "/"


class TestPowerOperation:
    @pytest.mark.parametrize("a, b, expected", [
        (2, 3, 8),
        (5, 0, 1),
        (0, 5, 0),
        (2, -1, 0.5),
        (9, 0.5, 3.0),
    ])
    def test_execute(self, a, b, expected):
        assert PowerOperation().execute(a, b) == pytest.approx(expected)

    def test_symbol(self):
        assert PowerOperation().symbol == "**"


class TestRootOperation:
    @pytest.mark.parametrize("a, b, expected", [
        (9, 2, 3.0),
        (27, 3, 3.0),
        (16, 4, 2.0),
        (1, 100, 1.0),
        (0, 2, 0.0),
    ])
    def test_execute(self, a, b, expected):
        assert RootOperation().execute(a, b) == pytest.approx(expected)

    def test_zero_degree_raises(self):
        with pytest.raises(InvalidOperationError):
            RootOperation().execute(9, 0)

    def test_negative_even_root_raises(self):
        with pytest.raises(NegativeRootError):
            RootOperation().execute(-4, 2)

    def test_negative_odd_root_returns_value(self):
        # Python's ** on a negative float with fractional exponent yields a complex number;
        # confirm the operation completes without raising and returns a complex result.
        result = RootOperation().execute(-8, 3)
        # The magnitude of the cube root of -8 should be 2.
        import cmath
        assert cmath.isclose(abs(result), 2.0, rel_tol=1e-6)

    def test_symbol(self):
        assert RootOperation().symbol == "root"


# ── Factory tests ──────────────────────────────────────────────────────────────

class TestOperationFactory:
    @pytest.mark.parametrize("name, expected_class", [
        ("add",      AddOperation),
        ("+",        AddOperation),
        ("subtract", SubtractOperation),
        ("-",        SubtractOperation),
        ("multiply", MultiplyOperation),
        ("*",        MultiplyOperation),
        ("divide",   DivideOperation),
        ("/",        DivideOperation),
        ("power",    PowerOperation),
        ("**",       PowerOperation),
        ("root",     RootOperation),
        ("ADD",      AddOperation),   # case insensitive
        ("  add  ",  AddOperation),   # whitespace stripped
    ])
    def test_create_valid(self, name, expected_class):
        op = OperationFactory.create(name)
        assert isinstance(op, expected_class)

    def test_create_invalid_raises(self):
        with pytest.raises(InvalidOperationError):
            OperationFactory.create("modulo")

    def test_create_empty_raises(self):
        with pytest.raises(InvalidOperationError):
            OperationFactory.create("")
