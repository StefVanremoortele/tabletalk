"""
cli.py - Command-line interface for TableTalk.
"""

from __future__ import annotations

import argparse

from tabletalk.app import run_main
from tabletalk.config.loader import get_config_path
from tabletalk.playground.controller import run_playground


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TableNinja Voice Controller")
    parser.add_argument(
        "--playground",
        action="store_true",
        help="Run microphone/recognition playground (no keystrokes)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config_path = get_config_path()
    if args.playground:
        run_playground(config_path)
        return
    run_main(config_path)
