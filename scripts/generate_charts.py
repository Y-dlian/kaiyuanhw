from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from reposift.charts import generate_charts  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary", default=str(ROOT / "data" / "requests" / "summary.json"))
    parser.add_argument("--out", default=str(ROOT / "data" / "requests" / "figures"))
    args = parser.parse_args()
    summary = json.loads(Path(args.summary).read_text(encoding="utf-8"))
    paths = generate_charts(summary, args.out)
    for key, path in paths.items():
        print(f"{key}: {path}")


if __name__ == "__main__":
    main()
