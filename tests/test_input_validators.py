"""Tests for input_validators module."""

import pytest

from app.exceptions import InvalidInputError
from app.input_validators import (
    parse_calculation_input,
    parse_number,
    parse_operands,
    validate_operation_name,
)

VALID_OPS = {"add", "subtract", "multiply", "divide", "power", "root", "+", "-", "*", "/", "**"}


class TestParseNumber:
    @pytest.mark.parametrize("raw, expected", [
        ("3",    3.0),
        ("-5",  -5.0),
        ("0",    0.0),
        ("3.14", 3.14),
        (" 42 ", 42.0),
        ("1e3",  1000.0),
    ])
    def test_valid(self, raw, expected):
        assert parse_number(raw) == pytest.approx(expected)

    @pytest.mark.parametrize("raw", ["abc", "", "1.2.3", "one"])
    def test_invalid_raises(self, raw):
        with pytest.raises(InvalidInputError):
            parse_number(raw)

    def test_none_raises(self):
        with pytest.raises(InvalidInputError):
            parse_number(None)


class TestParseOperands:
    def test_valid_pair(self):
        a, b = parse_operands("3", "4")
        assert a == 3.0 and b == 4.0

    def test_negative_pair(self):
        a, b = parse_operands("-1", "-2")
        assert a == -1.0 and b == -2.0

    def test_invalid_first(self):
        with pytest.raises(InvalidInputError):
            parse_operands("x", "2")

    def test_invalid_second(self):
        with pytest.raises(InvalidInputError):
            parse_operands("2", "y")


class TestValidateOperationName:
    @pytest.mark.parametrize("name", ["add", "subtract", "multiply", "divide", "power", "root"])
    def test_valid_names(self, name):
        result = validate_operation_name(name, VALID_OPS)
        assert result == name

    def test_case_insensitive(self):
        assert validate_operation_name("ADD", VALID_OPS) == "add"

    def test_whitespace_stripped(self):
        assert validate_operation_name("  add  ", VALID_OPS) == "add"

    def test_invalid_raises(self):
        with pytest.raises(InvalidInputError):
            validate_operation_name("modulo", VALID_OPS)


class TestParseCalculationInput:
    @pytest.mark.parametrize("parts, expected", [
        (["3", "+", "4"],        (3.0, "+", 4.0)),
        (["10", "subtract", "2"], (10.0, "subtract", 2.0)),
        (["-1", "*", "5"],       (-1.0, "*", 5.0)),
    ])
    def test_valid(self, parts, expected):
        a, op, b = parse_calculation_input(parts)
        assert a == pytest.approx(expected[0])
        assert op == expected[1]
        assert b == pytest.approx(expected[2])

    @pytest.mark.parametrize("parts", [
        ["3", "+"],
        ["3"],
        [],
        ["3", "+", "4", "5"],
    ])
    def test_wrong_length_raises(self, parts):
        with pytest.raises(InvalidInputError):
            parse_calculation_input(parts)

    def test_bad_first_number(self):
        with pytest.raises(InvalidInputError):
            parse_calculation_input(["x", "+", "3"])

    def test_bad_second_number(self):
        with pytest.raises(InvalidInputError):
            parse_calculation_input(["3", "+", "y"])
