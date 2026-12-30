"""CSV/JSON export and the human-readable Markdown report."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .models import Commit, FunctionInfo

KIND_LABELS = {
    "feat": "新功能",
    "fix": "缺陷修复",
    "docs": "文档",
    "test": "测试",
    "refactor": "重构",
    "perf": "性能",
    "style": "风格",
    "build": "构建",
    "ci": "持续集成",
    "chore": "维护",
    "revert": "回滚",
    "other": "其他",
}


def _pct(value: float | None, digits: int = 1) -> str:
    if value is None:
        return "—"
    return f"{value * 100:.{digits}f}%"


def _num(value: Any, digits: int = 0) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(_num(cell) for cell in row) + " |")
    return "\n".join(lines)


def _write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _flatten_features(row: dict) -> dict:
    features = row.get("hotspot_features") or {}
    return {
        **row,
        "hotspot_fix_pct": features.get("fix_count"),
        "hotspot_complexity_pct": features.get("cyclomatic"),
        "hotspot_churn_pct": features.get("commit_count"),
        "hotspot_coverage_pct": features.get("coverage_gap"),
    }


def export_tables(
    summary: dict,
    commits: list[Commit],
    functions: list[FunctionInfo],
    out_dir: str | Path,
) -> dict[str, Path]:
    """Write machine-readable tables for reuse and review."""

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    commit_rows = [
        {
            "sha": commit.sha,
            "date": commit.date.isoformat(),
            "author": commit.author,
            "email": commit.email,
            "kind": commit.kind,
            "is_fix": int(commit.is_fix),
            "is_bot": int(commit.is_bot),
            "subject": commit.subject,
            "issue_refs": ";".join(str(ref) for ref in commit.issue_refs),
            "files_changed": len(commit.changes),
            "insertions": sum(change.insertions or 0 for change in commit.changes),
            "deletions": sum(change.deletions or 0 for change in commit.changes),
        }
        for commit in commits
    ]
    commit_fields = [
        "sha",
        "date",
        "author",
        "email",
        "kind",
        "is_fix",
        "is_bot",
        "subject",
        "issue_refs",
        "files_changed",
        "insertions",
        "deletions",
    ]
    _write_csv(out / "commits.csv", commit_rows, commit_fields)

    _write_csv(
        out / "monthly.csv",
        summary.get("monthly", []),
        ["month", "commits", "fixes", "authors", "files_changed"],
    )
    _write_csv(
        out / "yearly.csv",
        summary.get("by_year", []),
        ["year", "commits", "fixes", "fix_ratio", "authors", "files_changed"],
    )
    _write_csv(
        out / "authors.csv",
        summary.get("authors", []),
        ["author", "commits", "fixes", "first", "last", "share", "fix_ratio"],
    )

    file_fields = [
        "path",
        "role",
        "commit_count",
        "fix_count",
        "author_count",
        "insertions",
        "deletions",
        "first_touched",
        "last_touched",
        "added_count",
        "deleted_count",
        "rename_count",
        "loc",
        "sloc",
        "classes",
        "functions",
        "nested_functions",
        "cyclomatic",
        "complexity_avg",
        "complexity_max",
        "parse_error",
        "coverage_pct",
        "coverage_executed",
        "coverage_missing",
        "coverage_gap",
        "hotspot_score",
        "hotspot_fix_pct",
        "hotspot_complexity_pct",
        "hotspot_churn_pct",
        "hotspot_coverage_pct",
    ]
    file_rows = [_flatten_features(row) for row in summary.get("files", [])]
    _write_csv(out / "files.csv", file_rows, file_fields)
    _write_csv(
        out / "hotspots.csv",
        [_flatten_features(row) for row in summary.get("hotspots", [])],
        file_fields,
    )

    function_rows = [
        {
            "path": function.path,
            "qualname": function.qualname,
            "lineno": function.lineno,
            "end_lineno": function.end_lineno,
            "complexity": function.complexity,
            "nested": int(function.nested),
        }
        for function in functions
    ]
    _write_csv(
        out / "functions.csv",
        function_rows,
        ["path", "qualname", "lineno", "end_lineno", "complexity", "nested"],
    )

    payload = dict(summary)
    payload["generated_at"] = datetime.now(timezone.utc).isoformat()
    (out / "summary.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "summary": out / "summary.json",
        "commits": out / "commits.csv",
        "files": out / "files.csv",
        "functions": out / "functions.csv",
    }


def _overview(summary: dict, repo_meta: dict) -> str:
    lines = [
        f"- 仓库：`{repo_meta.get('remote') or repo_meta.get('repo')}`",
        f"- 分析快照：`{repo_meta.get('head')}`（`{repo_meta.get('describe')}`）",
        f"- 分析时间：{summary.get('generated_at', '—')}",
        f"- 提交总数：{summary['commit_count']} 条（不含合并提交），"
        f"其中 {summary['human_commit_count']} 条来自非机器人账号。",
        f"- 时间跨度：{summary['first_commit'][:10] if summary.get('first_commit') else '—'} 至 "
        f"{summary['last_commit'][:10] if summary.get('last_commit') else '—'}，"
        f"活跃月份 {summary['active_months']} 个。",
    ]
    return "\n".join(lines)


def build_markdown_report(
    summary: dict, repo_meta: dict, *, charts_enabled: bool = True
) -> str:
    """Assemble the analysis report from a computed payload."""

    overview = _overview(summary, repo_meta)
    coverage = summary.get("coverage", {})
    concentration = summary.get("fix_concentration", {})

    def figure(alt: str, filename: str) -> str:
        return f"![{alt}](figures/{filename})" if charts_enabled else ""

    yearly_rows = [
        [
            row["year"],
            row["commits"],
            row["fixes"],
            _pct(row["fix_ratio"]),
            row["authors"],
        ]
        for row in summary.get("by_year", [])[-10:]
    ]
    kind_rows = [
        [label, value]
        for label, value in [
            ("新功能", summary["kind_counts"].get("feat", 0)),
            ("缺陷修复", summary["kind_counts"].get("fix", 0)),
            ("文档", summary["kind_counts"].get("docs", 0)),
            ("测试", summary["kind_counts"].get("test", 0)),
            ("重构", summary["kind_counts"].get("refactor", 0)),
            ("性能", summary["kind_counts"].get("perf", 0)),
            ("构建/CI", summary["kind_counts"].get("build", 0) + summary["kind_counts"].get("ci", 0)),
            ("维护", summary["kind_counts"].get("chore", 0)),
            ("其他", summary["kind_counts"].get("other", 0)),
        ]
    ]

    author_rows = [
        [
            row["author"],
            row["commits"],
            _pct(row["share"]),
            row["fixes"],
            _pct(row["fix_ratio"]),
        ]
        for row in summary.get("top_authors", [])[:10]
    ]

    hotspot_rows = [
        [
            row["path"],
            _num(row.get("hotspot_score"), 1),
            row["fix_count"],
            _num(row.get("cyclomatic")),
            _num(row.get("coverage_pct"), 1),
        ]
        for row in summary.get("hotspots", [])[:10]
    ]

    function_rows = [
        [
            f"{row['path']}:{row['lineno']}",
            row["qualname"],
            row["complexity"],
        ]
        for row in summary.get("top_functions", [])[:10]
    ]

    low_cov_rows = [
        [row["path"], _num(row["coverage_pct"], 1), row["fix_count"], _num(row["cyclomatic"])]
        for row in coverage.get("lowest_coverage", [])
    ]

    sections = [
        "# RepoSift 自动分析报告",
        "",
        f"本报告由 RepoSift 自动生成，分析对象为开源 Python 项目 `{repo_meta.get('repo')}`。"
        "分析口径：排除合并提交和机器人账号，按文件路径归并提交；"
        "缺陷修复由提交消息规则识别，覆盖率来自 `coverage.py` 的 JSON 报告。",
        "",
        "## 1 数据快照",
        "",
        overview,
        "",
        "## 2 提交活动",
        "",
        figure("年度提交量与缺陷修复占比", "yearly_activity.png"),
        "",
        _table(["年份", "提交数", "缺陷修复", "修复占比", "活跃作者"], yearly_rows),
        "",
        "## 3 提交类型与缺陷修复",
        "",
        figure("提交类型分布", "commit_kinds.png"),
        "",
        _table(["类别", "提交数"], kind_rows),
        "",
        f"在全部 {summary['human_commit_count']} 条非机器人提交中，"
        f"规则识别出 {summary['fix_commit_count']} 条缺陷修复提交，修复占比为 "
        f"{_pct(summary['fix_ratio'])}；{summary['issue_ref_commit_count']} 条提交引用了 "
        f"{summary['unique_issue_refs']} 个不同的 issue/PR 编号。",
        "",
        "## 4 贡献者结构",
        "",
        figure("贡献者提交量 Top 10", "authors.png"),
        "",
        _table(["贡献者", "提交数", "占比", "修复数", "修复占比"], author_rows),
        "",
        figure("贡献集中度洛伦兹曲线", "lorenz.png"),
        "",
        f"作者层级的 Gini 系数为 {_num(summary['gini_author'], 3)}，"
        f"提交量排名前 1 的贡献者占 {_pct(summary['top1_author_share'])}，"
        f"前 5 名占 {_pct(summary['top5_author_share'])}，"
        f"有效贡献者数量（Shannon 熵的指数）为 {_num(summary['effective_contributors'], 1)}。",
        "",
        "## 5 文件热点",
        "",
        figure("文件热点得分构成", "hotspots.png"),
        "",
        "热点得分是四个百分位特征的加权和：缺陷修复 40%、圈复杂度 25%、提交频度 20%、测试覆盖缺口 15%。"
        "权重可由项目团队根据质量目标调整，并会在 `summary.json` 中记录。",
        "",
        _table(["文件", "热点得分", "修复数", "圈复杂度", "覆盖率（%）"], hotspot_rows),
        "",
        f"有缺陷修复记录的文件共 {concentration.get('files_with_fixes', 0)} 个，"
        f"修复次数排名前 10 的文件贡献了全部修复提交的 {_pct(concentration.get('top10_share'))}。",
        "",
        "## 6 测试覆盖与缺陷修复",
        "",
    ]

    if coverage.get("available"):
        sections.extend(
            [
                figure("测试覆盖率与缺陷修复次数", "coverage_vs_fix.png"),
                "",
                _table(
                    ["变量对", "Spearman ρ", "置换检验 p 值"],
                    [
                        ["修复次数 vs 覆盖率", _num(coverage["spearman_fix_coverage"], 3), _num(coverage["p_fix_coverage"], 3)],
                        ["复杂度 vs 覆盖率", _num(coverage["spearman_complexity_coverage"], 3), _num(coverage["p_complexity_coverage"], 3)],
                        ["修复次数 vs 复杂度", _num(coverage["spearman_fix_complexity"], 3), _num(coverage["p_fix_complexity"], 3)],
                        ["修复次数 vs 提交频度", _num(coverage["spearman_fix_changes"], 3), _num(coverage["p_fix_changes"], 3)],
                        ["修复次数 vs 复杂度（控制提交频度）", _num(coverage.get("partial_fix_complexity_given_changes"), 3), _num(coverage.get("partial_p_fix_complexity_given_changes"), 3)],
                        ["修复次数 vs 覆盖率（控制提交频度）", _num(coverage.get("partial_fix_coverage_given_changes"), 3), _num(coverage.get("partial_p_fix_coverage_given_changes"), 3)],
                    ],
                ),
                "",
                f"有效样本为 {coverage['n']} 个源码文件。覆盖率最低的文件如下：",
                "",
                _table(["文件", "覆盖率（%）", "修复数", "圈复杂度"], low_cov_rows),
                "",
            ]
        )
    else:
        sections.extend(["覆盖率数据不足，未计算相关性。", ""])

    sections.extend(
        [
            "## 7 复杂度",
            "",
            _table(["位置", "函数", "圈复杂度"], function_rows),
            "",
            "## 8 结论",
            "",
            "- 项目的历史活动呈现出明显的阶段性；缺陷修复是长期存在的主要工作类型之一。",
            "- 少量核心文件承担了较高比例的缺陷修复，适合作为回归测试和评审的优先对象。",
            "- 文件级覆盖率与缺陷修复次数的关系需要结合样本量解读；较低的覆盖率与较高的修复频度可能共同指向高风险模块，但并不构成因果结论。",
            "- 后续可以在文件级数据中加入缺陷严重程度、issue 标签和版本发布边界，以改进热点模型的解释力。",
            "",
            "## 复现",
            "",
            "```bash",
            "reposift analyze --repo <requests-path> --out <output-dir> --coverage <coverage.json>",
            "```",
            "",
        ]
    )
    if not charts_enabled:
        sections.append("> 本次生成禁用了图表；启用 matplotlib 后将自动生成 figures/ 下的图片。")
    return "\n".join(sections)


def write_markdown_report(
    summary: dict, repo_meta: dict, out_dir: str | Path, *, charts_enabled: bool = True
) -> Path:
    out = Path(out_dir)
    path = out / "report.md"
    path.write_text(
        build_markdown_report(summary, repo_meta, charts_enabled=charts_enabled),
        encoding="utf-8",
    )
    return path
