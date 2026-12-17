"""Command-line interface for jiggler."""

from __future__ import annotations

import argparse
import sys

from jiggler.jiggler import JiggleConfig, Jiggler


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="jiggler",
        description="Keep your system awake by simulating subtle mouse movements.",
    )
    parser.add_argument(
        "-i", "--interval",
        type=float,
        default=60.0,
        help="Seconds between jiggles (default: 60)",
    )
    parser.add_argument(
        "-d", "--distance",
        type=int,
        default=1,
        help="Pixel distance to move (default: 1)",
    )
    parser.add_argument(
        "-p", "--pattern",
        choices=["circle", "random", "linear"],
        default="circle",
        help="Movement pattern (default: circle)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Print each jiggle to stdout",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    config = JiggleConfig(
        interval=args.interval,
        distance=args.distance,
        pattern=args.pattern,
        verbose=args.verbose,
    )

    jiggler = Jiggler(config)
    jiggler.run_blocking()
    return 0


if __name__ == "__main__":
    sys.exit(main())
