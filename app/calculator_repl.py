"""
Calculator REPL module.

The Calculator class acts as a Facade over the subsystems:
  - OperationFactory  (Factory pattern)
  - Operation subclasses (Strategy pattern)
  - HistoryManager    (Observer pattern)
  - MementoManager    (Memento pattern)
  - CalculatorConfig  (configuration)
  - input_validators  (validation helpers)

The REPL function provides the interactive command-line interface.
"""

from __future__ import annotations

from app.calculation import Calculation
from app.calculator_config import CalculatorConfig
from app.calculator_memento import MementoManager
from app.exceptions import (
    CalculatorError,
    NoHistoryError,
)
from app.history import HistoryManager
from app.input_validators import parse_calculation_input
from app.operations import OPERATION_MAP, OperationFactory


# ── Facade ─────────────────────────────────────────────────────────────────────

class Calculator:
    """
    Facade that coordinates all calculator subsystems.

    Exposes a simple API (calculate, undo, redo, history, clear, save, load)
    hiding the complexity of the individual modules.
    """

    def __init__(self, config: CalculatorConfig | None = None) -> None:
        self.config = config or CalculatorConfig()
        self.history_manager = HistoryManager(
            history_file=self.config.history_file,
            auto_save=self.config.auto_save,
        )
        self.memento_manager = MementoManager()
        self._last_result: float | None = None

    # ── Core calculation ───────────────────────────────────────────────────────

    def calculate(self, a: float, operation_name: str, b: float) -> float:
        """
        Perform a calculation and notify the history observer.

        Saves state for undo before executing, then notifies HistoryManager.
        Returns the result.
        """
        # Save current state (Memento) before the computation.
        self.memento_manager.save_state({"last_result": self._last_result})

        operation = OperationFactory.create(operation_name)
        calc = Calculation(a, b, operation)

        # Notify observer (HistoryManager).
        self.history_manager.notify_calculation(calc)

        self._last_result = calc.result
        return calc.result

    # ── Undo / Redo ────────────────────────────────────────────────────────────

    def undo(self) -> float | None:
        """Restore the previous state. Returns the previous last_result."""
        state = self.memento_manager.undo({"last_result": self._last_result})
        self._last_result = state.get("last_result")
        return self._last_result

    def redo(self) -> float | None:
        """Re-apply the undone state. Returns the restored last_result."""
        state = self.memento_manager.redo({"last_result": self._last_result})
        self._last_result = state.get("last_result")
        return self._last_result

    # ── History helpers ────────────────────────────────────────────────────────

    def get_history(self, n: int = 10):
        """Return the last *n* history records as a DataFrame."""
        return self.history_manager.get_last(n)

    def clear_history(self) -> None:
        """Clear the in-memory history."""
        self.history_manager.clear()

    def save_history(self) -> None:
        """Manually trigger a history save."""
        self.history_manager.save()

    def load_history(self) -> None:
        """Reload history from the configured CSV file."""
        self.history_manager.load()

    @property
    def last_result(self) -> float | None:
        """The result of the most recent calculation."""
        return self._last_result


# ── REPL ───────────────────────────────────────────────────────────────────────

HELP_TEXT = """
╔══════════════════════════════════════════════════════╗
║              Advanced Calculator — Help              ║
╠══════════════════════════════════════════════════════╣
║  <num> <op> <num>  Perform a calculation             ║
║    Operations: add  subtract  multiply  divide       ║
║                power  root   (or symbols +,-,*,/,**) ║
║                                                      ║
║  history [n]       Show last n results (default 10) ║
║  undo              Undo the last calculation         ║
║  redo              Redo the last undone calculation  ║
║  clear             Clear in-memory history           ║
║  save              Save history to CSV               ║
║  load              Load history from CSV             ║
║  help              Show this help message            ║
║  exit / quit       Exit the calculator               ║
╚══════════════════════════════════════════════════════╝
"""

VALID_OPS = set(OPERATION_MAP.keys())


def run_repl(calculator: Calculator | None = None) -> None:  # pragma: no cover
    """
    Start the interactive REPL.

    Accepts an optional pre-configured Calculator instance (useful for testing
    with custom configs). Falls back to a default instance.
    """
    calc = calculator or Calculator()
    print("\n🧮  Advanced Calculator  |  type 'help' for commands\n")

    while True:
        try:
            raw = input("calc> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not raw:
            continue

        command = raw.lower().split()[0]

        # ── Exit ───────────────────────────────────────────────────────────────
        if command in ("exit", "quit"):
            print("Goodbye!")
            break

        # ── Help ───────────────────────────────────────────────────────────────
        elif command == "help":
            print(HELP_TEXT)

        # ── History ────────────────────────────────────────────────────────────
        elif command == "history":
            parts = raw.split()
            n = 10
            if len(parts) > 1:
                try:
                    n = int(parts[1])
                except ValueError:
                    print("Usage: history [number]")
                    continue
            df = calc.get_history(n)
            if df.empty:
                print("No history yet.")
            else:
                print(df.to_string(index=False))

        # ── Undo ───────────────────────────────────────────────────────────────
        elif command == "undo":
            try:
                prev = calc.undo()
                print(f"Undone. Last result is now: {prev}")
            except NoHistoryError as e:
                print(f"Undo failed: {e}")

        # ── Redo ───────────────────────────────────────────────────────────────
        elif command == "redo":
            try:
                restored = calc.redo()
                print(f"Redone. Last result is now: {restored}")
            except NoHistoryError as e:
                print(f"Redo failed: {e}")

        # ── Clear ──────────────────────────────────────────────────────────────
        elif command == "clear":
            calc.clear_history()
            print("History cleared.")

        # ── Save ───────────────────────────────────────────────────────────────
        elif command == "save":
            try:
                calc.save_history()
                print(f"History saved to '{calc.config.history_file}'.")
            except CalculatorError as e:
                print(f"Save failed: {e}")

        # ── Load ───────────────────────────────────────────────────────────────
        elif command == "load":
            try:
                calc.load_history()
                print(f"History loaded from '{calc.config.history_file}'.")
            except CalculatorError as e:
                print(f"Load failed: {e}")

        # ── Calculation ────────────────────────────────────────────────────────
        else:
            try:
                a, op, b = parse_calculation_input(raw.split())
                result = calc.calculate(a, op, b)
                print(f"  = {result}")
            except CalculatorError as e:
                print(f"Error: {e}")
            except Exception as e:
                print(f"Unexpected error: {e}")


if __name__ == "__main__":  # pragma: no cover
    run_repl()
