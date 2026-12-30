from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest


def git(repo: Path, *args: str, env: dict[str, str] | None = None) -> str:
    process_env = os.environ.copy()
    process_env.update(
        {
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_DATE": "2024-01-01T12:00:00+00:00",
            "GIT_COMMITTER_DATE": "2024-01-01T12:00:00+00:00",
        }
    )
    if env:
        process_env.update(env)
    completed = subprocess.run(
        ["git", *args],
        cwd=str(repo),
        env=process_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return completed.stdout


def commit(repo: Path, message: str, date: str) -> None:
    env = {
        "GIT_AUTHOR_DATE": date,
        "GIT_COMMITTER_DATE": date,
    }
    git(repo, "add", "-A")
    git(repo, "commit", "-m", message, env=env)


@pytest.fixture
def sample_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "sample"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.name", "Test User")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "commit.gpgsign", "false")

    (repo / "a.py").write_text("def f(x):\n    if x:\n        return 1\n    return 0\n", encoding="utf-8")
    commit(repo, "feat: initial implementation", "2024-01-01T12:00:00+00:00")

    (repo / "a.py").write_text(
        "def f(x):\n    if x:\n        return 2\n    return 0\n", encoding="utf-8"
    )
    (repo / "test_a.py").write_text("from a import f\n\ndef test_f():\n    assert f(1) == 2\n", encoding="utf-8")
    commit(repo, "fix: correct return value (#12)", "2024-02-01T12:00:00+00:00")

    git(repo, "mv", "a.py", "b.py")
    commit(repo, "refactor: rename module", "2024-03-01T12:00:00+00:00")

    (repo / "b.py").write_text(
        "def f(x):\n    if x:\n        return 3\n    return 0\n", encoding="utf-8"
    )
    commit(repo, "Fix crash when x is true", "2024-04-01T12:00:00+00:00")
    return repo
