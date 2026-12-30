"""Command line interface for RepoSift."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .pipeline import VERSION, run_analysis


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reposift",
        description="Mine Git history, Python AST, and coverage data for a repository.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="analyze one repository")
    analyze.add_argument("--repo", required=True, help="path inside a Git working tree")
    analyze.add_argument("--out", required=True, help="output directory")
    analyze.add_argument("--coverage", help="coverage.py JSON report")
    analyze.add_argument("--since", help="inclusive start date (YYYY-MM-DD)")
    analyze.add_argument("--until", help="inclusive end date (YYYY-MM-DD)")
    analyze.add_argument("--include-bots", action="store_true")
    analyze.add_argument("--include-merges", action="store_true")
    analyze.add_argument("--no-numstat", action="store_true")
    analyze.add_argument("--no-charts", action="store_true")
    analyze.add_argument("--top", type=int, default=15, help="number of rows in top lists")

    subparsers.add_parser("version", help="print the tool version")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "version":
        print(f"RepoSift {VERSION}")
        return 0

    try:
        summary = run_analysis(
            args.repo,
            args.out,
            coverage_path=args.coverage,
            since=args.since,
            until=args.until,
            include_bots=args.include_bots,
            include_merges=args.include_merges,
            use_numstat=not args.no_numstat,
            charts=not args.no_charts,
            top_n=args.top,
        )
    except Exception as exc:  # pragma: no cover - exercised through the CLI test
        print(f"reposift: error: {exc}", file=sys.stderr)
        return 1

    print(
        f"Analyzed {summary['commit_count']} commits "
        f"({summary['author_count']} authors, {summary['fix_commit_count']} fixes)"
    )
    print(f"Output: {Path(args.out).resolve()}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
