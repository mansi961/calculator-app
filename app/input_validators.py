"""
Input validation module.

Provides functions to parse and validate raw user input strings before
they are passed into the calculator subsystem.
"""

from app.exceptions import InvalidInputError


def parse_number(raw: str) -> float:
    """
    Parse a string into a float.

    EAFP style: attempt conversion and raise InvalidInputError on failure.
    """
    try:
        return float(raw.strip())
    except (ValueError, AttributeError):
        raise InvalidInputError(f"'{raw}' is not a valid number.")


def parse_operands(a_str: str, b_str: str) -> tuple[float, float]:
    """Parse two strings into floats, returning them as a tuple."""
    return parse_number(a_str), parse_number(b_str)


def validate_operation_name(name: str, valid_names: set[str]) -> str:
    """
    Validate that *name* is among the accepted operation names.

    LBYL style: check membership before proceeding.
    Returns the lower-cased, stripped name if valid.
    Raises InvalidInputError otherwise.
    """
    cleaned = name.strip().lower()
    if cleaned not in valid_names:
        raise InvalidInputError(
            f"'{name}' is not a recognised operation. "
            f"Choose from: {sorted(valid_names)}"
        )
    return cleaned


def parse_calculation_input(parts: list[str]) -> tuple[float, str, float]:
    """
    Parse a tokenised user command of the form [num, op, num].

    Returns (operand1, operation_name, operand2).
    Raises InvalidInputError on bad structure.
    """
    if len(parts) != 3:
        raise InvalidInputError(
            "Expected format: <number> <operation> <number>  "
            f"(got {len(parts)} token(s))"
        )
    a = parse_number(parts[0])
    op = parts[1].strip()
    b = parse_number(parts[2])
    return a, op, b
