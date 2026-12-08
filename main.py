"""Entry point for the Syntecxhub To-Do List Manager CLI."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cli import run_cli

DEFAULT_DATA_FILE = Path(__file__).resolve().parent / "tasks.json"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Menu-driven CLI To-Do List Manager with JSON persistence."
    )
    parser.add_argument(
        "-f",
        "--file",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help=f"Path to the JSON tasks file (default: {DEFAULT_DATA_FILE.name}).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Application entry point."""
    args = parse_args(argv)
    return run_cli(args.file)


if __name__ == "__main__":
    sys.exit(main())
