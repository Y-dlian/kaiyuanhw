"""End-to-end orchestration of the RepoSift analysis pipeline."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from . import astscan, gitlog, metrics, report
from .coverage_io import load_coverage

VERSION = "0.2.0"


def run_analysis(
    repo: str | Path,
    out_dir: str | Path,
    *,
    coverage_path: str | Path | None = None,
    since: str | None = None,
    until: str | None = None,
    include_bots: bool = False,
    include_merges: bool = False,
    use_numstat: bool = True,
    charts: bool = True,
    top_n: int = 15,
) -> dict:
    """Run mining, static analysis, joins, exports, charts, and reporting."""

    root = gitlog.find_repo_root(repo)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    repo_meta = gitlog.repo_metadata(root)
    commits = gitlog.read_commits(
        root,
        since=since,
        until=until,
        include_merges=include_merges,
        use_numstat=use_numstat,
    )
    ast_files, functions = astscan.scan_repository(root)
    coverage = None
    if coverage_path:
        coverage = load_coverage(
            coverage_path, root, {item.path for item in ast_files}
        )

    summary = metrics.build_summary(
        commits,
        ast_files,
        functions,
        coverage,
        include_bots=include_bots,
        top_n=top_n,
    )
    summary["repo"] = repo_meta
    summary["generated_at"] = datetime.now(timezone.utc).isoformat()
    summary["analysis"] = {
        "tool_version": VERSION,
        "since": since,
        "until": until,
        "include_bots": include_bots,
        "include_merges": include_merges,
        "use_numstat": use_numstat,
        "top_n": top_n,
        "coverage_source": str(coverage_path) if coverage_path else None,
    }

    report.export_tables(summary, commits, functions, out)

    charts_ok = False
    if charts:
        try:
            from .charts import generate_charts

            generate_charts(summary, out / "figures")
            charts_ok = True
        except ImportError:
            charts_ok = False

    report.write_markdown_report(
        summary, repo_meta, out, charts_enabled=charts_ok
    )
    return summary
