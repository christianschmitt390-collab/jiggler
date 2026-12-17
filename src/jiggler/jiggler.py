"""Core jiggler logic."""

from __future__ import annotations

import math
import random
import threading
import time
from dataclasses import dataclass
from typing import Callable

from pynput.mouse import Controller as MouseController


@dataclass(frozen=True)
class JiggleConfig:
    """Configuration for the jiggler."""

    interval: float = 60.0
    """Seconds between jiggles."""

    distance: int = 1
    """Pixels to move the cursor."""

    pattern: str = "circle"
    """Jiggle pattern: circle, random, linear."""

    verbose: bool = False
    """Print activity to stdout."""


class Jiggler:
    """Simulates subtle mouse movements to keep the system awake."""

    PATTERNS = {"circle", "random", "linear"}

    def __init__(self, config: JiggleConfig | None = None) -> None:
        self.config = config or JiggleConfig()
        self._mouse = MouseController()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

        if self.config.pattern not in self.PATTERNS:
            raise ValueError(
                f"Unknown pattern {self.config.pattern!r}. "
                f"Choose from: {', '.join(sorted(self.PATTERNS))}"
            )

    def _log(self, message: str) -> None:
        if self.config.verbose:
            print(f"[jiggler] {message}")

    def _jiggle(self) -> None:
        """Perform one jiggle movement."""
        x, y = self._mouse.position
        dx, dy = self._next_delta()

        self._mouse.position = (x + dx, y + dy)
        time.sleep(0.01)
        self._mouse.position = (x, y)

        self._log(f"Jiggled by ({dx:+d}, {dy:+d})")

    def _next_delta(self) -> tuple[int, int]:
        """Calculate the next movement delta based on the pattern."""
        d = self.config.distance

        if self.config.pattern == "random":
            return (random.randint(-d, d), random.randint(-d, d))

        if self.config.pattern == "linear":
            return (d, 0)

        # circle — rotate around current position
        angle = random.uniform(0, 2 * math.pi)
        return (int(d * math.cos(angle)), int(d * math.sin(angle)))

    def _run(self) -> None:
        """Background thread loop."""
        while not self._stop_event.is_set():
            self._jiggle()
            self._stop_event.wait(self.config.interval)

    def start(self) -> None:
        """Start jiggling in a background thread."""
        if self._thread is not None and self._thread.is_alive():
            raise RuntimeError("Jiggler is already running")

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self._log("Started")

    def stop(self) -> None:
        """Signal the background thread to stop and wait for it."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=self.config.interval + 1)
        self._thread = None
        self._log("Stopped")

    def run_blocking(self, on_tick: Callable[[], None] | None = None) -> None:
        """Run jiggling in the current thread until interrupted."""
        self._log(f"Running every {self.config.interval}s "
                  f"(distance={self.config.distance}, pattern={self.config.pattern})")
        self._log("Press Ctrl+C to stop")

        try:
            while True:
                self._jiggle()
                if on_tick:
                    on_tick()
                time.sleep(self.config.interval)
        except KeyboardInterrupt:
            print("\nStopping...")
