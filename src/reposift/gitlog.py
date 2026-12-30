"""Git history mining built on the Git command line.

Using the ``git`` executable (rather than a re-implementation of the object
database) keeps the tool compatible with every repository Git can read and
matches the way Git internals were taught in the course.  Two passes are used:
one for commit metadata and one for the changed paths (and, optionally, line
statistics).  The passes are joined by commit SHA.
"""

from __future__ import annotations

import os
import subprocess
from datetime import date, datetime, timezone
from pathlib import Path

from .classify import classify_commits
from .models import Commit, FileChange


class GitError(RuntimeError):
    """Raised when a Git command fails."""


def _git(args: list[str], cwd: Path, check: bool = True) -> str:
    env = os.environ.copy()
    env.setdefault("GIT_TERMINAL_PROMPT", "0")
    env.setdefault("GIT_OPTIONAL_LOCKS", "0")
    completed = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        check=False,
    )
    if check and completed.returncode != 0:
        message = completed.stderr.strip() or completed.stdout.strip()
        raise GitError(f"git {' '.join(args)} failed: {message}")
    return completed.stdout


def find_repo_root(path: str | Path) -> Path:
    """Resolve ``path`` to a Git working tree root."""

    candidate = Path(path).expanduser().resolve()
    root = _git(["rev-parse", "--show-toplevel"], candidate).strip()
    return Path(root)


def repo_metadata(repo: str | Path) -> dict[str, str | None]:
    """Return a small, stable description of the analyzed snapshot."""

    root = find_repo_root(repo)
    head = _git(["rev-parse", "HEAD"], root).strip()
    canonical = _git(
        ["config", "--get", "remote.canonical.url"], root, check=False
    ).strip()
    origin = _git(["config", "--get", "remote.origin.url"], root, check=False).strip()
    remote = canonical or origin
    describe = _git(["describe", "--tags", "--always", "--dirty"], root, check=False).strip()
    name = Path(remote.rstrip("/")).stem if remote else root.name
    return {
        "repo": name or root.name,
        "path": str(root),
        "head": head,
        "describe": describe or head[:12],
        "remote": remote or None,
    }


def _in_date_range(value: datetime, since: str | None, until: str | None) -> bool:
    day = value.date()
    if since:
        if day < date.fromisoformat(since[:10]):
            return False
    if until:
        if day > date.fromisoformat(until[:10]):
            return False
    return True


def _parse_metadata(output: str) -> dict[str, tuple[str, str, str, datetime, str, str]]:
    records: dict[str, tuple[str, str, str, datetime, str, str]] = {}
    for record in output.split("\x1e"):
        record = record.strip("\n")
        if not record:
            continue
        fields = record.split("\x1f", 5)
        if len(fields) < 5:
            continue
        sha, author, email, date_text, subject = fields[:5]
        body = fields[5] if len(fields) > 5 else ""
        try:
            when = datetime.fromisoformat(date_text)
        except ValueError:
            # A handful of historical commits contain malformed timezone
            # offsets (e.g. "+518:00").  The wall-clock timestamp is still
            # useful for longitudinal analysis, so parse it without the
            # offset rather than dropping the commit.
            when = datetime.strptime(
                date_text[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S"
            )
        # Normalise to naive UTC so that aware and malformed historical dates
        # can be sorted and grouped together without TypeError.
        if when.tzinfo is not None:
            when = when.astimezone(timezone.utc).replace(tzinfo=None)
        records[sha] = (sha, author, email, when, subject, body.strip())
    return records


def _parse_name_status(output: str) -> dict[str, list[FileChange]]:
    changes: dict[str, list[FileChange]] = {}
    for record in output.split("\x1e"):
        lines = [line for line in record.splitlines() if line.strip()]
        if not lines:
            continue
        sha = lines[0].strip()
        items: list[FileChange] = []
        for line in lines[1:]:
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            status = parts[0].strip()
            if status.startswith(("R", "C")) and len(parts) >= 3:
                old_path, path = parts[1], parts[2]
            else:
                old_path, path = None, parts[-1]
            items.append(FileChange(path=path, status=status, old_path=old_path))
        changes[sha] = items
    return changes


def _parse_numstat(output: str) -> dict[str, dict[str, tuple[int | None, int | None]]]:
    stats: dict[str, dict[str, tuple[int | None, int | None]]] = {}
    for record in output.split("\x1e"):
        lines = [line for line in record.splitlines() if line.strip()]
        if not lines:
            continue
        sha = lines[0].strip()
        per_file: dict[str, tuple[int | None, int | None]] = {}
        for line in lines[1:]:
            parts = line.split("\t")
            if len(parts) != 3:
                continue
            added, deleted, path = parts
            per_file[path] = (
                None if added == "-" else int(added),
                None if deleted == "-" else int(deleted),
            )
        stats[sha] = per_file
    return stats


def read_commits(
    repo: str | Path,
    *,
    since: str | None = None,
    until: str | None = None,
    include_merges: bool = False,
    use_numstat: bool = False,
) -> list[Commit]:
    """Read and classify commits from a Git repository.

    Parameters
    ----------
    repo:
        Any path inside the working tree.
    since, until:
        Inclusive ISO dates (``YYYY-MM-DD``) used to bound history.
    include_merges:
        Include merge commits.  Merge diffs are not expanded, so their changed
        path lists are empty unless Git emits a conflict resolution diff.
    use_numstat:
        Ask Git for per-file added/deleted line counts.  This requires the
        corresponding blobs and is noticeably slower on partial clones.
    """

    root = find_repo_root(repo)
    base_args = ["log", "--format=%x1e%H%x1f%an%x1f%ae%x1f%aI%x1f%s%x1f%b"]
    if not include_merges:
        base_args.append("--no-merges")
    if since:
        base_args.append(f"--since={since}")
    if until:
        base_args.append(f"--until={until}")

    metadata_output = _git(base_args, root)
    metadata = _parse_metadata(metadata_output)

    # Rename detection is essential for hotspot analysis: a directory move
    # otherwise looks like a delete plus an unrelated add history.
    name_args = ["log", "--name-status", "-M", "--format=%x1e%H"]
    if not include_merges:
        name_args.append("--no-merges")
    if since:
        name_args.append(f"--since={since}")
    if until:
        name_args.append(f"--until={until}")
    changes = _parse_name_status(_git(name_args, root))

    line_stats: dict[str, dict[str, tuple[int | None, int | None]]] = {}
    if use_numstat:
        stat_args = ["log", "--numstat", "-M", "--format=%x1e%H"]
        if not include_merges:
            stat_args.append("--no-merges")
        if since:
            stat_args.append(f"--since={since}")
        if until:
            stat_args.append(f"--until={until}")
        line_stats = _parse_numstat(_git(stat_args, root))

    commits: list[Commit] = []
    for sha, (_, author, email, when, subject, body) in metadata.items():
        if not _in_date_range(when, since, until):
            continue
        commit_changes = changes.get(sha, [])
        if sha in line_stats:
            for change in commit_changes:
                if change.path in line_stats[sha]:
                    change.insertions, change.deletions = line_stats[sha][change.path]
        commits.append(
            Commit(
                sha=sha,
                author=author,
                email=email,
                date=when,
                subject=subject,
                body=body,
                changes=commit_changes,
            )
        )
    commits.sort(key=lambda item: item.date)
    return classify_commits(commits)


def iter_commits_newest_first(commits: list[Commit]) -> list[Commit]:
    """Return a reversed view without mutating the input list."""

    return list(reversed(commits))
