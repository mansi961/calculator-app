# Advanced Calculator — Module 5

A sophisticated command-line calculator built with Python, implementing five design patterns,
pandas-backed history persistence, and full CI via GitHub Actions.

---

## Features

| Feature | Detail |
|---|---|
| **REPL interface** | Continuous `calc>` prompt with full command support |
| **Operations** | add, subtract, multiply, divide, power, root (and symbolic aliases `+  -  *  /  **`) |
| **Design Patterns** | Strategy, Factory, Observer, Memento, Facade |
| **History** | pandas DataFrame → auto-saved to CSV |
| **Undo / Redo** | Memento pattern preserves and restores calculator state |
| **Configuration** | `.env` file + environment variables via `python-dotenv` |
| **Error handling** | Both LBYL and EAFP paradigms; custom exception hierarchy |
| **Tests** | 201 parameterised pytest tests, **100% coverage** |
| **CI** | GitHub Actions enforces 100% coverage on every push |

---

## Project Structure

```
calculator-app/
├── app/
│   ├── __init__.py
│   ├── calculation.py        # Calculation dataclass
│   ├── calculator_config.py  # Configuration (dotenv)
│   ├── calculator_memento.py # Memento pattern (undo/redo)
│   ├── calculator_repl.py    # Facade + REPL entry point
│   ├── exceptions.py         # Custom exception hierarchy
│   ├── history.py            # Observer / pandas history
│   ├── input_validators.py   # Input parsing & validation
│   └── operations.py         # Strategy + Factory patterns
├── tests/
│   ├── test_calculations.py
│   ├── test_calculator_config.py
│   ├── test_calculator_memento.py
│   ├── test_calculator_repl.py
│   ├── test_exceptions.py
│   ├── test_history.py
│   ├── test_input_validators.py
│   └── test_operations.py
├── .coveragerc
├── .env.example
├── .gitignore
├── .github/workflows/python-app.yml
├── requirements.txt
└── README.md
```

---

## Design Patterns

### Strategy — `app/operations.py`
Each arithmetic operation is a concrete strategy implementing the `Operation` abstract base class.
Strategies are swappable at runtime, keeping the calculator decoupled from specific math logic.

### Factory — `app/operations.py` (`OperationFactory`)
`OperationFactory.create("add")` maps a string to the correct `Operation` subclass.
The Calculator never imports concrete operation classes directly.

### Observer — `app/history.py` (`HistoryManager`)
`HistoryManager` is a subscriber. The Calculator (subject) calls
`history_manager.notify_calculation(calc)` after every successful computation,
triggering automatic CSV persistence.

### Memento — `app/calculator_memento.py`
`CalcMemento` snapshots the calculator's state. `MementoManager` maintains
undo / redo stacks so any calculation can be reversed without re-running it.

### Facade — `app/calculator_repl.py` (`Calculator`)
`Calculator` provides a simple API (`calculate`, `undo`, `redo`, `save_history` …)
hiding the complexity of the five subsystems beneath.

---

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/mansi961/calculator-app.git
cd calculator-app

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate      # macOS / Linux
# venv\Scripts\activate       # Windows

# Note: the venv/ folder is listed in .gitignore and is NOT pushed to GitHub.
# Every developer must create their own local virtual environment using the
# steps above. All required packages are listed in requirements.txt.

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) configure via environment
cp .env.example .env
# Edit .env as needed
```

---

## Usage

```bash
python -m app.calculator_repl
```

```
🧮  Advanced Calculator  |  type 'help' for commands

calc> 3 add 4
  = 7
calc> 10 / 4
  = 2.5
calc> 2 ** 8
  = 256
calc> history 5
calc> undo
calc> redo
calc> save
calc> load
calc> clear
calc> exit
```

### Available Commands

| Command | Description |
|---|---|
| `<num> <op> <num>` | Perform a calculation |
| `history [n]` | Show last n results (default 10) |
| `undo` | Undo the last calculation |
| `redo` | Redo the last undone calculation |
| `clear` | Clear in-memory history |
| `save` | Save history to CSV |
| `load` | Load history from CSV |
| `help` | Show help text |
| `exit` / `quit` | Exit the calculator |

---

## Configuration

Copy `.env.example` to `.env` and adjust:

| Variable | Default | Description |
|---|---|---|
| `HISTORY_FILE` | `history.csv` | Path to the CSV history file |
| `AUTO_SAVE` | `true` | Auto-save after every calculation |
| `MAX_HISTORY` | `1000` | Maximum history entries (≥ 1) |
| `PRECISION` | `10` | Decimal precision (0–15) |
| `LOG_LEVEL` | `INFO` | Logging level |

---

## Running Tests

```bash
# All tests
pytest tests/

# With coverage report
pytest --cov=app --cov-config=.coveragerc tests/

# Enforce 100% (same as CI)
pytest --cov=app --cov-config=.coveragerc tests/ && coverage report --fail-under=100
```

---

## Error Handling

**LBYL (Look Before You Leap)** — `DivideOperation.execute` checks `b == 0` before dividing;
`validate_operation_name` checks set membership before proceeding.

**EAFP (Easier to Ask Forgiveness than Permission)** — `parse_number` attempts `float(raw)` and
catches `ValueError`; `RootOperation.execute` wraps the power operation in a try/except.

---

## CI / GitHub Actions

On every push or pull request to `main`, the workflow:

1. Sets up Python 3.x
2. Installs all dependencies from `requirements.txt`
3. Runs `pytest --cov=app tests/`
4. Runs `coverage report --fail-under=100` — build fails if coverage drops below 100%

See `.github/workflows/python-app.yml` for the full configuration.
