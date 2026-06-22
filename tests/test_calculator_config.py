"""Tests for CalculatorConfig."""

import pytest

from app.calculator_config import CalculatorConfig
from app.exceptions import ConfigurationError


class TestCalculatorConfig:
    def test_defaults(self, monkeypatch):
        # Clear relevant env vars so defaults apply.
        for key in ["HISTORY_FILE", "AUTO_SAVE", "MAX_HISTORY", "PRECISION", "LOG_LEVEL"]:
            monkeypatch.delenv(key, raising=False)
        cfg = CalculatorConfig()
        assert cfg.history_file == "history.csv"
        assert cfg.auto_save is True
        assert cfg.max_history == 1000
        assert cfg.precision == 10
        assert cfg.log_level == "INFO"

    def test_custom_history_file(self, monkeypatch):
        monkeypatch.setenv("HISTORY_FILE", "my_calc.csv")
        cfg = CalculatorConfig()
        assert cfg.history_file == "my_calc.csv"

    @pytest.mark.parametrize("raw, expected", [
        ("true",  True),
        ("True",  True),
        ("1",     True),
        ("yes",   True),
        ("false", False),
        ("0",     False),
        ("no",    False),
    ])
    def test_auto_save_bool_parsing(self, monkeypatch, raw, expected):
        monkeypatch.setenv("AUTO_SAVE", raw)
        cfg = CalculatorConfig()
        assert cfg.auto_save is expected

    def test_max_history_custom(self, monkeypatch):
        monkeypatch.setenv("MAX_HISTORY", "500")
        cfg = CalculatorConfig()
        assert cfg.max_history == 500

    def test_max_history_invalid_raises(self, monkeypatch):
        monkeypatch.setenv("MAX_HISTORY", "abc")
        with pytest.raises(ConfigurationError):
            CalculatorConfig()

    def test_max_history_below_min_raises(self, monkeypatch):
        monkeypatch.setenv("MAX_HISTORY", "0")
        with pytest.raises(ConfigurationError):
            CalculatorConfig()

    def test_precision_custom(self, monkeypatch):
        monkeypatch.setenv("PRECISION", "5")
        cfg = CalculatorConfig()
        assert cfg.precision == 5

    def test_precision_invalid_raises(self, monkeypatch):
        monkeypatch.setenv("PRECISION", "x")
        with pytest.raises(ConfigurationError):
            CalculatorConfig()

    def test_precision_above_max_raises(self, monkeypatch):
        monkeypatch.setenv("PRECISION", "20")
        with pytest.raises(ConfigurationError):
            CalculatorConfig()

    def test_precision_below_min_raises(self, monkeypatch):
        monkeypatch.setenv("PRECISION", "-1")
        with pytest.raises(ConfigurationError):
            CalculatorConfig()

    def test_log_level_custom(self, monkeypatch):
        monkeypatch.setenv("LOG_LEVEL", "debug")
        cfg = CalculatorConfig()
        assert cfg.log_level == "DEBUG"

    def test_log_level_invalid_raises(self, monkeypatch):
        monkeypatch.setenv("LOG_LEVEL", "VERBOSE")
        with pytest.raises(ConfigurationError):
            CalculatorConfig()

    def test_repr(self, monkeypatch):
        for key in ["HISTORY_FILE", "AUTO_SAVE", "MAX_HISTORY", "PRECISION", "LOG_LEVEL"]:
            monkeypatch.delenv(key, raising=False)
        cfg = CalculatorConfig()
        r = repr(cfg)
        assert "CalculatorConfig" in r
        assert "history_file" in r
