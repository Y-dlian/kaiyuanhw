from pathlib import Path

from reposift.cli import main
from reposift.pipeline import run_analysis


def test_pipeline_writes_outputs(sample_repo: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    summary = run_analysis(sample_repo, out, charts=False, use_numstat=True)
    assert summary["commit_count"] == 4
    assert summary["fix_commit_count"] == 2
    assert (out / "summary.json").exists()
    assert (out / "commits.csv").exists()
    assert (out / "files.csv").exists()
    assert (out / "functions.csv").exists()
    assert (out / "report.md").exists()
    report = (out / "report.md").read_text(encoding="utf-8")
    assert "RepoSift 自动分析报告" in report
    assert "数据快照" in report


def test_cli_version(capsys) -> None:
    assert main(["version"]) == 0
    assert "RepoSift" in capsys.readouterr().out


def test_cli_analyze(sample_repo: Path, tmp_path: Path, capsys) -> None:
    out = tmp_path / "cli-out"
    code = main(
        [
            "analyze",
            "--repo",
            str(sample_repo),
            "--out",
            str(out),
            "--no-charts",
            "--no-numstat",
        ]
    )
    assert code == 0
    assert "Analyzed 4 commits" in capsys.readouterr().out
    assert (out / "report.md").exists()
