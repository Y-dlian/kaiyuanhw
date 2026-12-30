from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from reposift.pipeline import run_analysis  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--coverage", default=str(ROOT / "data" / "requests" / "coverage.json"))
    parser.add_argument("--out", default=str(ROOT / "data" / "requests"))
    parser.add_argument("--no-charts", action="store_true")
    parser.add_argument("--top", type=int, default=20)
    args = parser.parse_args()
    summary = run_analysis(
        args.repo,
        args.out,
        coverage_path=args.coverage,
        charts=not args.no_charts,
        top_n=args.top,
    )
    print(
        f"Analyzed {summary['commit_count']} commits; "
        f"{summary['fix_commit_count']} fixes; output={Path(args.out).resolve()}"
    )


if __name__ == "__main__":
    main()
