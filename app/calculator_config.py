"""
Configuration module.

Reads settings from environment variables (and an optional .env file)
using python-dotenv. Validates critical values and raises ConfigurationError
for anything that is out of range.
"""

import os

from dotenv import load_dotenv

from app.exceptions import ConfigurationError

load_dotenv()  # Load .env if present; silently ignored when absent.


class CalculatorConfig:
    """Centralised configuration for the calculator application."""

    def __init__(self) -> None:
        self.history_file: str = os.getenv("HISTORY_FILE", "history.csv")
        self.auto_save: bool = self._parse_bool("AUTO_SAVE", default=True)
        self.max_history: int = self._parse_int("MAX_HISTORY", default=1000, min_val=1)
        self.precision: int = self._parse_int("PRECISION", default=10, min_val=0, max_val=15)
        self.log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()
        self._validate()

    # ── Helpers ────────────────────────────────────────────────────────────────

    @staticmethod
    def _parse_bool(key: str, *, default: bool) -> bool:
        """Parse a boolean env var (true/1/yes → True)."""
        raw = os.getenv(key)
        if raw is None:
            return default
        return raw.strip().lower() in {"true", "1", "yes"}

    @staticmethod
    def _parse_int(
        key: str,
        *,
        default: int,
        min_val: int | None = None,
        max_val: int | None = None,
    ) -> int:
        """Parse an integer env var and validate its range."""
        raw = os.getenv(key)
        if raw is None:
            return default
        try:
            value = int(raw)
        except ValueError:
            raise ConfigurationError(
                f"Environment variable '{key}' must be an integer, got '{raw}'."
            )
        if min_val is not None and value < min_val:
            raise ConfigurationError(
                f"Environment variable '{key}' must be >= {min_val}, got {value}."
            )
        if max_val is not None and value > max_val:
            raise ConfigurationError(
                f"Environment variable '{key}' must be <= {max_val}, got {value}."
            )
        return value

    def _validate(self) -> None:
        """Raise ConfigurationError for invalid combinations."""
        valid_log_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if self.log_level not in valid_log_levels:
            raise ConfigurationError(
                f"LOG_LEVEL must be one of {valid_log_levels}, got '{self.log_level}'."
            )

    def __repr__(self) -> str:
        return (
            f"CalculatorConfig("
            f"history_file={self.history_file!r}, "
            f"auto_save={self.auto_save}, "
            f"max_history={self.max_history}, "
            f"precision={self.precision}, "
            f"log_level={self.log_level!r})"
        )
