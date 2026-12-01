"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run ShelfSense retail sales analytics")
    parser.add_argument("--input", required=True, help="Path to UCI Online Retail .xlsx or .csv")
    parser.add_argument("--database", default="data/processed/shelfsense.sqlite",
                        help="SQLite output path")
    parser.add_argument("--output-dir", default="reports",
                        help="CSV, JSON and chart output directory")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    try:
        report = run_pipeline(args.input, args.database, args.output_dir)
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    print(json.dumps(report, indent=2))
    print(f"\nSQLite warehouse: {Path(args.database).resolve()}")
    print(f"Reports: {Path(args.output_dir).resolve()}")


if __name__ == "__main__":
    main()
