import json
from pathlib import Path

from reposift.coverage_io import load_coverage


def test_load_coverage_handles_absolute_relative_and_suffix(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    report = {
        "files": {
            str(repo / "src" / "pkg" / "a.py"): {
                "summary": {"percent_covered": 90.0},
                "executed_lines": [1, 2, 3],
                "missing_lines": [4],
            },
            "src/pkg/b.py": {
                "summary": {"percent_covered": 50.0},
                "executed_lines": [1],
                "missing_lines": [2, 3],
            },
            "/other/machine/repo/src/pkg/c.py": {
                "summary": {"percent_covered": 75.0},
                "executed_lines": [1, 2],
                "missing_lines": [3],
            },
        }
    }
    path = tmp_path / "coverage.json"
    path.write_text(json.dumps(report), encoding="utf-8")

    coverage = load_coverage(
        path,
        repo,
        known_paths={"src/pkg/a.py", "src/pkg/b.py", "src/pkg/c.py"},
    )
    assert coverage["src/pkg/a.py"].percent == 90.0
    assert coverage["src/pkg/a.py"].executed == 3
    assert coverage["src/pkg/a.py"].missing == 1
    assert coverage["src/pkg/b.py"].percent == 50.0
    assert coverage["src/pkg/c.py"].percent == 75.0
