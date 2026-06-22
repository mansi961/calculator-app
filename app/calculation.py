"""
Calculation module.

A Calculation represents a single arithmetic computation — two operands,
an operation strategy, and the computed result.
"""

from dataclasses import dataclass, field
from datetime import datetime

from app.operations import Operation


@dataclass
class Calculation:
    """
    Stores a single calculation record.

    Attributes:
        operand1: First operand.
        operand2: Second operand.
        operation: The strategy object used for computation.
        result:    Computed result (auto-populated on post_init).
        timestamp: ISO-format timestamp of when the calculation was created.
    """

    operand1: float
    operand2: float
    operation: Operation
    result: float = field(init=False)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def __post_init__(self) -> None:
        """Eagerly compute and store the result."""
        self.result = self.operation.execute(self.operand1, self.operand2)

    def __str__(self) -> str:
        return (
            f"{self.operand1} {self.operation.symbol} {self.operand2} = {self.result}"
        )

    def to_dict(self) -> dict:
        """Serialise to a plain dict (for pandas / CSV)."""
        return {
            "operand1":  self.operand1,
            "operand2":  self.operand2,
            "operation": self.operation.symbol,
            "result":    self.result,
            "timestamp": self.timestamp,
        }
