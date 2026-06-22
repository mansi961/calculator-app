"""Custom exceptions for the calculator application."""


class CalculatorError(Exception):
    """Base exception for calculator errors."""
    pass


class DivisionByZeroError(CalculatorError):
    """Raised when division by zero is attempted."""
    pass


class InvalidOperationError(CalculatorError):
    """Raised when an invalid operation is requested."""
    pass


class InvalidInputError(CalculatorError):
    """Raised when user input is invalid."""
    pass


class NegativeRootError(CalculatorError):
    """Raised when attempting to take the root of a negative number."""
    pass


class ConfigurationError(CalculatorError):
    """Raised when configuration settings are invalid."""
    pass


class HistoryError(CalculatorError):
    """Raised when history operations fail."""
    pass


class NoHistoryError(HistoryError):
    """Raised when undo/redo is attempted with no history available."""
    pass
