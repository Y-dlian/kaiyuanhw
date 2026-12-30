from pathlib import Path

import pytest

from reposift.gitlog import GitError, read_commits, repo_metadata


def test_read_commits_metadata_and_changes(sample_repo: Path) -> None:
    commits = read_commits(sample_repo, use_numstat=True)
    assert len(commits) == 4
    assert commits[0].subject == "feat: initial implementation"
    assert commits[0].kind == "feat"
    assert commits[-1].is_fix is True
    assert commits[-1].issue_refs == []
    assert commits[1].issue_refs == [12]
    assert commits[0].changes[0].path == "a.py"
    assert commits[0].changes[0].insertions == 4

    rename_commit = commits[2]
    assert rename_commit.kind == "refactor"
    assert rename_commit.changes[0].status.startswith("R")
    assert rename_commit.changes[0].old_path == "a.py"
    assert rename_commit.changes[0].path == "b.py"


def test_date_filter_is_inclusive(sample_repo: Path) -> None:
    march_and_april = read_commits(sample_repo, since="2024-03-01")
    assert [commit.kind for commit in march_and_april] == ["refactor", "fix"]

    early = read_commits(sample_repo, until="2024-02-28")
    assert len(early) == 2


def test_repository_metadata(sample_repo: Path) -> None:
    meta = repo_metadata(sample_repo)
    assert meta["repo"] == "sample"
    assert len(meta["head"]) == 40
    assert "describe" in meta


def test_invalid_repository_raises(tmp_path: Path) -> None:
    plain = tmp_path / "plain"
    plain.mkdir()
    with pytest.raises(GitError):
        read_commits(plain)
