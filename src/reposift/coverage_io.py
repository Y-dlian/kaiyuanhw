"""Read ``coverage.py`` JSON output and map it to repository paths."""

from __future__ import annotations

import json
from pathlib import Path

from .models import CoverageInfo


def _normalise_key(path: str) -> str:
    value = path.replace("\\", "/")
    while value.startswith("./"):
        value = value[2:]
    return value


def _relative_to_repo(path: str, repo_root: Path) -> str | None:
    candidate = Path(path)
    try:
        if candidate.is_absolute() or path.startswith(("C:", "c:", "/")):
            return candidate.resolve().relative_to(repo_root.resolve()).as_posix()
    except (OSError, ValueError):
        return None
    return _normalise_key(path)


def _suffix_match(path: str, known: set[str]) -> str | None:
    normalised = _normalise_key(path)
    matches = [item for item in known if normalised.endswith("/" + item) or item.endswith("/" + normalised)]
    if not matches:
        matches = [item for item in known if normalised.endswith(item)]
    if not matches:
        return None
    return max(matches, key=len)


def load_coverage(
    coverage_path: str | Path,
    repo_root: str | Path,
    known_paths: set[str] | None = None,
) -> dict[str, CoverageInfo]:
    """Parse a coverage.py JSON report.

    Coverage may be generated from a different working directory, so keys are
    first made relative to the repository; a longest-suffix fallback handles
    reports produced on another machine.
    """

    root = Path(repo_root).resolve()
    payload = json.loads(Path(coverage_path).read_text(encoding="utf-8"))
    files = payload.get("files", payload if isinstance(payload, dict) else {})
    known = known_paths or set()
    coverage: dict[str, CoverageInfo] = {}
    for raw_path, data in files.items():
        relative = _relative_to_repo(raw_path, root)
        if relative is None or (known and relative not in known):
            relative = _suffix_match(raw_path, known)
        if relative is None:
            relative = _normalise_key(raw_path)
        summary = data.get("summary", {})
        executed_lines = data.get("executed_lines", [])
        missing_lines = data.get("missing_lines", [])
        coverage[relative] = CoverageInfo(
            path=relative,
            percent=float(summary.get("percent_covered", 0.0)),
            executed=len(executed_lines),
            missing=len(missing_lines),
            missing_lines=[int(line) for line in missing_lines],
        )
    return coverage
