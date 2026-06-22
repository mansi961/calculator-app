"""
Operations module implementing the Strategy pattern.

Each operation is a strategy that can be swapped interchangeably.
"""

from abc import ABC, abstractmethod
from app.exceptions import DivisionByZeroError, InvalidOperationError, NegativeRootError


class Operation(ABC):
    """Abstract base class (Strategy interface) for all operations."""

    @abstractmethod
    def execute(self, a: float, b: float) -> float:
        """Execute the operation on two operands."""
        pass  # pragma: no cover

    @property
    @abstractmethod
    def symbol(self) -> str:
        """Return the operator symbol."""
        pass  # pragma: no cover


class AddOperation(Operation):
    """Strategy for addition."""

    def execute(self, a: float, b: float) -> float:
        """Return a + b."""
        return a + b

    @property
    def symbol(self) -> str:
        return "+"


class SubtractOperation(Operation):
    """Strategy for subtraction."""

    def execute(self, a: float, b: float) -> float:
        """Return a - b."""
        return a - b

    @property
    def symbol(self) -> str:
        return "-"


class MultiplyOperation(Operation):
    """Strategy for multiplication."""

    def execute(self, a: float, b: float) -> float:
        """Return a * b."""
        return a * b

    @property
    def symbol(self) -> str:
        return "*"


class DivideOperation(Operation):
    """Strategy for division. Raises DivisionByZeroError when b is 0."""

    def execute(self, a: float, b: float) -> float:
        """Return a / b. LBYL: check b before dividing."""
        if b == 0:
            raise DivisionByZeroError("Cannot divide by zero.")
        return a / b

    @property
    def symbol(self) -> str:
        return "/"


class PowerOperation(Operation):
    """Strategy for exponentiation."""

    def execute(self, a: float, b: float) -> float:
        """Return a ** b."""
        return a ** b

    @property
    def symbol(self) -> str:
        return "**"


class RootOperation(Operation):
    """Strategy for nth-root (a^(1/b))."""

    def execute(self, a: float, b: float) -> float:
        """
        Return the b-th root of a.

        EAFP: attempt the operation and catch math errors.
        Raises NegativeRootError for negative base with even root.
        """
        if b == 0:
            raise InvalidOperationError("Root degree cannot be zero.")
        try:
            if a < 0 and b % 2 == 0:
                raise NegativeRootError(
                    f"Cannot take an even root ({b}) of a negative number ({a})."
                )
            return a ** (1 / b)
        except (ValueError, ZeroDivisionError) as e:  # pragma: no cover
            raise InvalidOperationError(f"Root operation failed: {e}") from e  # pragma: no cover

    @property
    def symbol(self) -> str:
        return "root"


# ── Factory Pattern ────────────────────────────────────────────────────────────

OPERATION_MAP: dict[str, type[Operation]] = {
    "add":      AddOperation,
    "+":        AddOperation,
    "subtract": SubtractOperation,
    "-":        SubtractOperation,
    "multiply": MultiplyOperation,
    "*":        MultiplyOperation,
    "divide":   DivideOperation,
    "/":        DivideOperation,
    "power":    PowerOperation,
    "**":       PowerOperation,
    "root":     RootOperation,
}


class OperationFactory:
    """Factory that instantiates the correct Operation strategy from a string."""

    @staticmethod
    def create(operation_name: str) -> Operation:
        """
        Return an Operation instance for the given name.

        Raises InvalidOperationError if the name is unrecognised.
        """
        key = operation_name.strip().lower()
        cls = OPERATION_MAP.get(key)
        if cls is None:
            raise InvalidOperationError(
                f"Unknown operation: '{operation_name}'. "
                f"Valid options: {sorted(set(OPERATION_MAP.keys()))}"
            )
        return cls()
