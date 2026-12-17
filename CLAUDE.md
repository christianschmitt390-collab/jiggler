# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Jiggler is a Python CLI utility that keeps a system awake by simulating imperceptible mouse movements. It uses `pynput` for cross-platform mouse control and supports multiple movement patterns (circle, random, linear).

## Common Commands

```bash
# Install in editable mode (required before running)
pip install -e .

# Run the CLI
jiggler
python -m jiggler

# Run all tests
pytest

# Run a single test file or test class
pytest tests/test_jiggler.py
pytest tests/test_jiggler.py::TestJiggleConfig

# Type check
mypy src/jiggler
```

## Architecture

The codebase is split into three layers:

1. **`JiggleConfig`** (`src/jiggler/jiggler.py`) — A frozen `@dataclass` holding `interval`, `distance`, `pattern`, and `verbose`. Passed into `Jiggler` on construction.

2. **`Jiggler`** (`src/jiggler/jiggler.py`) — The core engine. It wraps `pynput.mouse.Controller` and offers two execution modes:
   - **Background thread**: `start()` / `stop()` — runs a daemon thread that jiggles on an interval until signaled to stop.
   - **Blocking**: `run_blocking()` — runs in the caller's thread, catching `KeyboardInterrupt` for graceful shutdown.

   A jiggle consists of: read current position → move by `(dx, dy)` → sleep 10 ms → move back to origin. The delta is computed by `_next_delta()` based on the configured pattern. Tests mock `MouseController` entirely to avoid real cursor movement.

3. **CLI** (`src/jiggler/cli.py`) — Thin `argparse` wrapper that builds a `JiggleConfig` from command-line flags and calls `Jiggler.run_blocking()`.

## Entry Points

- Console script: `jiggler` → `jiggler.cli:main`
- Module: `python -m jiggler` → same as above
- Programmatic: instantiate `Jiggler(JiggleConfig(...))` and call `start()` or `run_blocking()`

## Testing Notes

- Tests live in `tests/test_jiggler.py`.
- `pynput.mouse.Controller` is always mocked in tests via `@patch("jiggler.jiggler.MouseController")`; the mock is configured with a `position` attribute.
- Lifecycle tests use very short intervals (e.g., `0.01`) so they complete quickly.
- The project uses `src/` layout; tests import from `jiggler.*` (the installed package), not relative paths.
