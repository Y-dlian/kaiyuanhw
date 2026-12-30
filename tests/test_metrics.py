from datetime import datetime

import pytest

from reposift.metrics import (
    HOTSPOT_WEIGHTS,
    add_hotspot_scores,
    augment_files,
    build_file_rows,
    build_summary,
    coverage_analysis,
    source_python_rows,
    summarize,
)
from reposift.models import Commit, CoverageInfo, FileChange, FileInfo


def make_commit(
    sha: str,
    author: str,
    date: datetime,
    kind: str,
    changes: list[FileChange],
    *,
    is_bot: bool = False,
    issues: list[int] | None = None,
) -> Commit:
    return Commit(
        sha=sha,
        author=author,
        email=f"{author.lower().replace(' ', '.')}@example.com",
        date=date,
        subject=f"{kind}: message",
        changes=changes,
        kind=kind,
        is_fix=kind == "fix",
        is_bot=is_bot,
        issue_refs=issues or [],
    )


def test_summarize_excludes_bots_and_computes_activity() -> None:
    commits = [
        make_commit(
            "a",
            "Alice",
            datetime(2024, 1, 1),
            "feat",
            [FileChange("src/a.py", "A", insertions=5, deletions=0)],
        ),
        make_commit(
            "b",
            "Alice",
            datetime(2024, 2, 1),
            "fix",
            [FileChange("src/a.py", "M", insertions=1, deletions=2)],
            issues=[1],
        ),
        make_commit(
            "c",
            "Bob",
            datetime(2024, 3, 1),
            "fix",
            [FileChange("src/b.py", "M", insertions=0, deletions=1)],
        ),
        make_commit(
            "bot",
            "dependabot[bot]",
            datetime(2024, 3, 2),
            "chore",
            [FileChange("requirements.txt", "M", insertions=1, deletions=1)],
            is_bot=True,
        ),
    ]
    summary = summarize(commits)
    assert summary["commit_count"] == 4
    assert summary["human_commit_count"] == 3
    assert summary["bot_commit_count"] == 1
    assert summary["fix_commit_count"] == 2
    assert summary["fix_ratio"] == 2 / 3
    assert summary["author_count"] == 2
    assert summary["active_months"] == 3
    assert summary["issue_ref_commit_count"] == 1
    assert summary["has_line_stats"] is True
    assert summary["total_insertions"] == 6
    assert summary["total_deletions"] == 3
    assert summary["gini_author"] > 0
    assert summary["top1_author_share"] == 2 / 3


def test_rename_history_is_merged_into_latest_path() -> None:
    commits = [
        make_commit("1", "A", datetime(2024, 1, 1), "feat", [FileChange("a.py", "A")]),
        make_commit("2", "A", datetime(2024, 1, 2), "fix", [FileChange("a.py", "M")]),
        make_commit(
            "3",
            "A",
            datetime(2024, 1, 3),
            "refactor",
            [FileChange("b.py", "R100", old_path="a.py")],
        ),
        make_commit("4", "A", datetime(2024, 1, 4), "fix", [FileChange("b.py", "M")]),
    ]
    rows = build_file_rows(commits)
    assert len(rows) == 1
    assert rows[0]["path"] == "b.py"
    assert rows[0]["commit_count"] == 4
    assert rows[0]["fix_count"] == 2


def test_augment_and_hotspot_scores() -> None:
    file_rows = [
        {
            "path": "src/a.py",
            "role": "source",
            "commit_count": 10,
            "fix_count": 4,
            "author_count": 2,
            "insertions": 10,
            "deletions": 2,
            "first_touched": "2024-01-01",
            "last_touched": "2024-02-01",
            "added_count": 1,
            "deleted_count": 0,
            "rename_count": 0,
        },
        {
            "path": "src/b.py",
            "role": "source",
            "commit_count": 3,
            "fix_count": 0,
            "author_count": 1,
            "insertions": 2,
            "deletions": 0,
            "first_touched": "2024-01-01",
            "last_touched": "2024-01-01",
            "added_count": 1,
            "deleted_count": 0,
            "rename_count": 0,
        },
    ]
    ast_files = [
        FileInfo("src/a.py", "source", 20, 15, 1, 2, 0, 8, 4.0, 6),
        FileInfo("src/b.py", "source", 10, 8, 0, 1, 0, 2, 2.0, 2),
    ]
    coverage = {
        "src/a.py": CoverageInfo("src/a.py", 70.0, 7, 3, [1, 2, 3]),
        "src/b.py": CoverageInfo("src/b.py", 95.0, 19, 1, [20]),
    }
    augment_files(file_rows, ast_files, coverage)
    add_hotspot_scores(file_rows, weights=HOTSPOT_WEIGHTS)
    first = next(row for row in file_rows if row["path"] == "src/a.py")
    assert first["hotspot_score"] is not None
    assert 0 <= first["hotspot_score"] <= 100
    assert first["coverage_gap"] == pytest.approx(0.3)
    assert source_python_rows(file_rows)


def test_coverage_analysis_returns_correlation() -> None:
    rows = [
        {
            "path": f"src/f{index}.py",
            "role": "source",
            "commit_count": 5 + index,
            "fix_count": index,
            "cyclomatic": 2 + index,
            "coverage_pct": 60 + index * 10,
            "coverage_gap": 0.4 - index * 0.1,
        }
        for index in range(4)
    ]
    result = coverage_analysis(rows)
    assert result["available"] is True
    assert result["n"] == 4
    assert "spearman_fix_coverage" in result
    assert 0 <= result["p_fix_coverage"] <= 1


def test_build_summary_integrates_all_sources() -> None:
    commits = [
        make_commit(
            "1",
            "A",
            datetime(2024, 1, 1),
            "fix",
            [FileChange("src/a.py", "M", insertions=1, deletions=1)],
        ),
        make_commit(
            "2",
            "B",
            datetime(2024, 2, 1),
            "fix",
            [FileChange("src/b.py", "M", insertions=2, deletions=0)],
        ),
        make_commit(
            "3",
            "B",
            datetime(2024, 3, 1),
            "feat",
            [FileChange("src/c.py", "A", insertions=3, deletions=0)],
        ),
    ]
    ast_files = [
        FileInfo("src/a.py", "source", 10, 8, 0, 1, 0, 2, 2.0, 2),
        FileInfo("src/b.py", "source", 10, 8, 0, 1, 0, 2, 2.0, 2),
        FileInfo("src/c.py", "source", 10, 8, 0, 1, 0, 3, 3.0, 3),
    ]
    coverage = {
        "src/a.py": CoverageInfo("src/a.py", 80.0, 8, 2),
        "src/b.py": CoverageInfo("src/b.py", 60.0, 6, 4),
        "src/c.py": CoverageInfo("src/c.py", 90.0, 9, 1),
    }
    summary = build_summary(commits, ast_files, [], coverage, top_n=5)
    assert summary["fix_commit_count"] == 2
    assert summary["coverage"]["available"] is True
    assert summary["hotspots"]
    assert summary["top_functions"] == []
