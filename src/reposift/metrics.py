"""Repository-level metrics and the hotspot ranking model."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

from .astscan import classify_role
from .classify import kind_counts
from .models import Commit, FileInfo, FunctionInfo, CoverageInfo
from .stats import (
    effective_contributors,
    gini,
    partial_spearman,
    percentile_ranks,
    permutation_test_partial_spearman,
    permutation_test_spearman,
    safe_ratio,
    spearman,
    top_k_share,
)

KIND_ORDER = [
    "feat",
    "fix",
    "docs",
    "test",
    "refactor",
    "perf",
    "style",
    "build",
    "ci",
    "chore",
    "revert",
    "other",
]

# Hotspot weights are deliberately simple and auditable.  They are also
# surfaced in summary.json so that a reader can reproduce the ranking or
# replace the weights with an organisation-specific policy.
HOTSPOT_WEIGHTS = {
    "fix_count": 0.40,
    "cyclomatic": 0.25,
    "commit_count": 0.20,
    "coverage_gap": 0.15,
}


def _month_key(value: datetime) -> str:
    return value.strftime("%Y-%m")


def _month_range(first: datetime, last: datetime) -> list[str]:
    current = date(first.year, first.month, 1)
    end = date(last.year, last.month, 1)
    months: list[str] = []
    while current <= end:
        months.append(current.strftime("%Y-%m"))
        current = date(current.year + (current.month // 12), (current.month % 12) + 1, 1)
    return months


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def _human(commits: list[Commit], include_bots: bool) -> list[Commit]:
    if include_bots:
        return commits
    return [commit for commit in commits if not commit.is_bot]


def _rename_aliases(commits: list[Commit]) -> dict[str, str]:
    """Build old-path -> newest-path aliases from rename records."""

    aliases: dict[str, str] = {}
    for commit in commits:
        for change in commit.changes:
            if change.old_path and change.status.startswith("R"):
                aliases[change.old_path] = change.path
    return aliases


def _resolve(path: str, aliases: dict[str, str]) -> str:
    seen: set[str] = set()
    while path in aliases and path not in seen:
        seen.add(path)
        path = aliases[path]
    return path


def build_file_rows(commits: list[Commit]) -> list[dict]:
    """Aggregate commit and line statistics per changed path.

    Renames are resolved to the latest historical path so that, for example,
    the pre-2023 ``requests/models.py`` history and the post-move
    ``src/requests/models.py`` history remain one hotspot.
    """

    aliases = _rename_aliases(commits)
    rows: dict[str, dict] = {}
    for commit in commits:
        for change in commit.changes:
            path = _resolve(change.path, aliases)
            row = rows.setdefault(
                path,
                {
                    "path": path,
                    "role": classify_role(path),
                    "commits": set(),
                    "fix_commits": set(),
                    "authors": set(),
                    "insertions": 0,
                    "deletions": 0,
                    "first": commit.date,
                    "last": commit.date,
                    "statuses": Counter(),
                    "has_line_stats": False,
                },
            )
            row["commits"].add(commit.sha)
            if commit.is_fix:
                row["fix_commits"].add(commit.sha)
            row["authors"].add(commit.author)
            row["statuses"][change.status] += 1
            if change.insertions is not None:
                row["insertions"] += change.insertions
                row["has_line_stats"] = True
            if change.deletions is not None:
                row["deletions"] += change.deletions
                row["has_line_stats"] = True
            row["first"] = min(row["first"], commit.date)
            row["last"] = max(row["last"], commit.date)

    result: list[dict] = []
    for row in rows.values():
        result.append(
            {
                "path": row["path"],
                "role": row["role"],
                "commit_count": len(row["commits"]),
                "fix_count": len(row["fix_commits"]),
                "author_count": len(row["authors"]),
                "insertions": row["insertions"] if row["has_line_stats"] else None,
                "deletions": row["deletions"] if row["has_line_stats"] else None,
                "first_touched": _iso(row["first"]),
                "last_touched": _iso(row["last"]),
                "added_count": row["statuses"].get("A", 0),
                "deleted_count": row["statuses"].get("D", 0),
                "rename_count": sum(
                    count
                    for status, count in row["statuses"].items()
                    if status.startswith(("R", "C"))
                ),
            }
        )
    result.sort(key=lambda item: (-item["fix_count"], -item["commit_count"], item["path"]))
    return result


def summarize(commits: list[Commit], *, include_bots: bool = False) -> dict:
    """Compute the top-level repository profile."""

    people = _human(commits, include_bots)
    if not people:
        people = commits
    authors: dict[str, dict] = {}
    for commit in people:
        entry = authors.setdefault(
            commit.author,
            {
                "author": commit.author,
                "commits": 0,
                "fixes": 0,
                "first": commit.date,
                "last": commit.date,
            },
        )
        entry["commits"] += 1
        entry["fixes"] += int(commit.is_fix)
        entry["first"] = min(entry["first"], commit.date)
        entry["last"] = max(entry["last"], commit.date)

    author_rows = sorted(
        authors.values(), key=lambda item: (-item["commits"], item["author"])
    )
    total_people = len(people)
    total_fixes = sum(commit.is_fix for commit in people)
    author_counts = [row["commits"] for row in author_rows]
    for row in author_rows:
        row["share"] = row["commits"] / total_people if total_people else 0.0
        row["fix_ratio"] = row["fixes"] / row["commits"] if row["commits"] else 0.0
        row["first"] = _iso(row["first"])
        row["last"] = _iso(row["last"])

    monthly = []
    if people:
        by_month: dict[str, list[Commit]] = defaultdict(list)
        for commit in people:
            by_month[_month_key(commit.date)].append(commit)
        for month in _month_range(people[0].date, people[-1].date):
            group = by_month.get(month, [])
            monthly.append(
                {
                    "month": month,
                    "commits": len(group),
                    "fixes": sum(commit.is_fix for commit in group),
                    "authors": len({commit.author for commit in group}),
                    "files_changed": sum(len(commit.changes) for commit in group),
                }
            )

    by_year = []
    if people:
        by_year_map: dict[int, list[Commit]] = defaultdict(list)
        for commit in people:
            by_year_map[commit.date.year].append(commit)
        for year in sorted(by_year_map):
            group = by_year_map[year]
            by_year.append(
                {
                    "year": year,
                    "commits": len(group),
                    "fixes": sum(commit.is_fix for commit in group),
                    "fix_ratio": safe_ratio(
                        sum(commit.is_fix for commit in group), len(group)
                    ),
                    "authors": len({commit.author for commit in group}),
                    "files_changed": sum(len(commit.changes) for commit in group),
                }
            )

    files = build_file_rows(people)
    issue_commits = sum(bool(commit.issue_refs) for commit in people)
    unique_issues = {ref for commit in people for ref in commit.issue_refs}
    changed_paths = {row["path"] for row in files}
    total_files_changed = sum(len(commit.changes) for commit in people)
    line_stats_present = any(commit_changes_line_stats(commit) for commit in people)

    first = people[0].date if people else None
    last = people[-1].date if people else None
    span_days = (last - first).days if first and last else 0

    return {
        "commit_count": len(commits),
        "human_commit_count": total_people,
        "bot_commit_count": len(commits) - len(people) if not include_bots else 0,
        "fix_commit_count": total_fixes,
        "fix_ratio": safe_ratio(total_fixes, total_people),
        "kind_counts": kind_counts(people),
        "feat_commit_count": sum(commit.kind == "feat" for commit in people),
        "other_commit_count": sum(commit.kind == "other" for commit in people),
        "revert_commit_count": sum(commit.kind == "revert" for commit in people),
        "author_count": len(author_rows),
        "bot_author_count": len(
            {commit.author for commit in commits if commit.is_bot}
        ),
        "gini_author": gini(author_counts),
        "top1_author_share": top_k_share(author_counts, 1),
        "top5_author_share": top_k_share(author_counts, 5),
        "effective_contributors": effective_contributors(author_counts),
        "first_commit": _iso(first),
        "last_commit": _iso(last),
        "span_days": span_days,
        "active_months": sum(1 for row in monthly if row["commits"] > 0),
        "commits_per_active_month": safe_ratio(
            total_people, sum(1 for row in monthly if row["commits"] > 0)
        ),
        "files_touched": len(changed_paths),
        "total_file_changes": total_files_changed,
        "avg_files_per_commit": safe_ratio(total_files_changed, total_people),
        "issue_ref_commit_count": issue_commits,
        "issue_ref_ratio": safe_ratio(issue_commits, total_people),
        "unique_issue_refs": len(unique_issues),
        "has_line_stats": line_stats_present,
        "total_insertions": (
            sum(commit_insertions(commit) for commit in people)
            if line_stats_present
            else None
        ),
        "total_deletions": (
            sum(commit_deletions(commit) for commit in people)
            if line_stats_present
            else None
        ),
        "monthly": monthly,
        "by_year": by_year,
        "authors": author_rows,
        "top_authors": author_rows[:15],
        "files": files,
        "top_files": files[:15],
    }


def commit_changes_line_stats(commit: Commit) -> bool:
    return any(
        change.insertions is not None or change.deletions is not None
        for change in commit.changes
    )


def commit_insertions(commit: Commit) -> int:
    return sum(change.insertions or 0 for change in commit.changes)


def commit_deletions(commit: Commit) -> int:
    return sum(change.deletions or 0 for change in commit.changes)


def augment_files(
    file_rows: list[dict],
    ast_files: list[FileInfo],
    coverage: dict[str, CoverageInfo] | None = None,
) -> list[dict]:
    """Join Git, AST, and coverage facts by repository-relative path."""

    ast_by_path = {item.path: item for item in ast_files}
    coverage = coverage or {}
    for row in file_rows:
        ast_info = ast_by_path.get(row["path"])
        if ast_info is not None:
            row.update(
                {
                    "role": ast_info.role,
                    "loc": ast_info.loc,
                    "sloc": ast_info.sloc,
                    "classes": ast_info.classes,
                    "functions": ast_info.functions,
                    "nested_functions": ast_info.nested_functions,
                    "cyclomatic": ast_info.cyclomatic,
                    "complexity_avg": ast_info.complexity_avg,
                    "complexity_max": ast_info.complexity_max,
                    "parse_error": ast_info.parse_error,
                }
            )
        else:
            row.setdefault("role", classify_role(row["path"]))
            row.update(
                {
                    "loc": None,
                    "sloc": None,
                    "classes": None,
                    "functions": None,
                    "nested_functions": None,
                    "cyclomatic": None,
                    "complexity_avg": None,
                    "complexity_max": None,
                    "parse_error": None,
                }
            )
        cov = coverage.get(row["path"])
        if cov is not None:
            row["coverage_pct"] = cov.percent
            row["coverage_executed"] = cov.executed
            row["coverage_missing"] = cov.missing
            row["coverage_gap"] = max(0.0, 1.0 - cov.percent / 100.0)
        else:
            row["coverage_pct"] = None
            row["coverage_executed"] = None
            row["coverage_missing"] = None
            row["coverage_gap"] = None
    return file_rows


def source_python_rows(file_rows: list[dict]) -> list[dict]:
    return [
        row
        for row in file_rows
        if row.get("role") == "source"
        and row["path"].endswith(".py")
        and row.get("cyclomatic") is not None
    ]


def add_hotspot_scores(
    file_rows: list[dict], weights: dict[str, float] | None = None
) -> list[dict]:
    """Rank source files by a weighted percentile model.

    Files lacking coverage receive a zero coverage-gap value; this is a
    conservative choice that avoids treating "unknown" as maximally risky.
    """

    weights = weights or HOTSPOT_WEIGHTS
    cohort = source_python_rows(file_rows)
    if not cohort:
        return file_rows

    features = {
        "fix_count": ["fix_count"],
        "cyclomatic": ["cyclomatic"],
        "commit_count": ["commit_count"],
        "coverage_gap": ["coverage_gap"],
    }
    percentiles: dict[str, list[float]] = {}
    for name, keys in features.items():
        values = []
        for row in cohort:
            value = row.get(keys[0])
            values.append(0.0 if value is None else float(value))
        percentiles[name] = percentile_ranks(values)

    total_weight = sum(weights.values()) or 1.0
    for index, row in enumerate(cohort):
        score = 0.0
        for name, weight in weights.items():
            score += weight * percentiles[name][index]
        row["hotspot_score"] = score / total_weight
        row["hotspot_features"] = {
            name: round(percentiles[name][index], 2) for name in weights
        }
    for row in file_rows:
        row.setdefault("hotspot_score", None)
        row.setdefault("hotspot_features", None)
    file_rows.sort(
        key=lambda item: (
            item.get("hotspot_score") is None,
            -(item.get("hotspot_score") or 0.0),
            item["path"],
        )
    )
    return file_rows


def coverage_analysis(file_rows: list[dict]) -> dict:
    """Correlate file-level coverage with fix history and complexity."""

    cohort = [
        row
        for row in source_python_rows(file_rows)
        if row.get("coverage_pct") is not None
    ]
    if len(cohort) < 3:
        return {"available": False, "n": len(cohort)}
    fixes = [float(row["fix_count"]) for row in cohort]
    coverage = [float(row["coverage_pct"]) for row in cohort]
    complexity = [float(row["cyclomatic"]) for row in cohort]
    changes = [float(row["commit_count"]) for row in cohort]

    return {
        "available": True,
        "n": len(cohort),
        "spearman_fix_coverage": spearman(fixes, coverage),
        "p_fix_coverage": permutation_test_spearman(fixes, coverage),
        "spearman_complexity_coverage": spearman(complexity, coverage),
        "p_complexity_coverage": permutation_test_spearman(complexity, coverage),
        "spearman_fix_complexity": spearman(fixes, complexity),
        "p_fix_complexity": permutation_test_spearman(fixes, complexity),
        "spearman_fix_changes": spearman(fixes, changes),
        "p_fix_changes": permutation_test_spearman(fixes, changes),
        "partial_fix_complexity_given_changes": partial_spearman(
            fixes, complexity, changes
        ),
        "partial_p_fix_complexity_given_changes": permutation_test_partial_spearman(
            fixes, complexity, changes
        ),
        "partial_fix_coverage_given_changes": partial_spearman(
            fixes, coverage, changes
        ),
        "partial_p_fix_coverage_given_changes": permutation_test_partial_spearman(
            fixes, coverage, changes
        ),
        "median_fix": sorted(fixes)[len(fixes) // 2],
        "median_coverage": sorted(coverage)[len(coverage) // 2],
        "lowest_coverage": sorted(
            [
                {
                    "path": row["path"],
                    "coverage_pct": row["coverage_pct"],
                    "fix_count": row["fix_count"],
                    "cyclomatic": row["cyclomatic"],
                }
                for row in cohort
            ],
            key=lambda item: (item["coverage_pct"], -item["fix_count"]),
        )[:8],
        "highest_fix": sorted(
            [
                {
                    "path": row["path"],
                    "fix_count": row["fix_count"],
                    "coverage_pct": row["coverage_pct"],
                    "cyclomatic": row["cyclomatic"],
                }
                for row in cohort
            ],
            key=lambda item: (-item["fix_count"], item["coverage_pct"]),
        )[:8],
    }


def top_functions(functions: list[FunctionInfo], n: int = 15) -> list[dict]:
    result = []
    for function in functions:
        if classify_role(function.path) != "source":
            continue
        result.append(
            {
                "path": function.path,
                "qualname": function.qualname,
                "lineno": function.lineno,
                "end_lineno": function.end_lineno,
                "complexity": function.complexity,
                "nested": function.nested,
            }
        )
    result.sort(key=lambda item: (-item["complexity"], item["path"], item["lineno"]))
    return result[:n]


def file_level_fix_concentration(file_rows: list[dict]) -> dict:
    """How concentrated are fix commits across files?"""

    values = [float(row["fix_count"]) for row in file_rows if row["fix_count"] > 0]
    if not values:
        return {"files_with_fixes": 0, "top10_share": 0.0, "gini_fix": 0.0}
    values.sort(reverse=True)
    total = sum(values)
    return {
        "files_with_fixes": len(values),
        "top10_share": sum(values[:10]) / total if total else 0.0,
        "gini_fix": gini(values),
        "max_fix_count": int(values[0]),
    }


def build_summary(
    commits: list[Commit],
    ast_files: list[FileInfo],
    functions: list[FunctionInfo],
    coverage: dict[str, CoverageInfo] | None,
    *,
    include_bots: bool = False,
    top_n: int = 15,
) -> dict:
    """Build the complete analysis payload."""

    summary = summarize(commits, include_bots=include_bots)
    files = augment_files(summary["files"], ast_files, coverage)
    add_hotspot_scores(files)
    summary["files"] = files
    summary["top_files"] = sorted(
        files, key=lambda item: (-item["fix_count"], -item["commit_count"], item["path"])
    )[:top_n]
    summary["hotspots"] = sorted(
        [row for row in files if row.get("hotspot_score") is not None],
        key=lambda item: (-(item["hotspot_score"] or 0.0), item["path"]),
    )[:top_n]
    summary["top_functions"] = top_functions(functions, n=top_n)
    summary["coverage"] = coverage_analysis(files)
    summary["fix_concentration"] = file_level_fix_concentration(files)
    summary["hotspot_weights"] = dict(HOTSPOT_WEIGHTS)
    summary["function_count"] = len(functions)
    summary["python_file_count"] = len(ast_files)
    summary["source_python_file_count"] = len(source_python_rows(files))
    return summary
