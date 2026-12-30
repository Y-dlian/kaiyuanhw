"""Shared data models for RepoSift.

The project deliberately keeps the models small and dependency-free so that the
mining pipeline can be tested without installing the plotting stack.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class FileChange:
    """A single path touched by a commit."""

    path: str
    status: str = "M"
    old_path: str | None = None
    insertions: int | None = None
    deletions: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "status": self.status,
            "old_path": self.old_path,
            "insertions": self.insertions,
            "deletions": self.deletions,
        }


@dataclass(slots=True)
class Commit:
    """Commit metadata plus the paths changed by the commit."""

    sha: str
    author: str
    email: str
    date: datetime
    subject: str
    body: str = ""
    changes: list[FileChange] = field(default_factory=list)
    kind: str = "other"
    is_bot: bool = False
    issue_refs: list[int] = field(default_factory=list)
    is_fix: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "sha": self.sha,
            "author": self.author,
            "email": self.email,
            "date": self.date.isoformat(),
            "subject": self.subject,
            "body": self.body,
            "changes": [change.to_dict() for change in self.changes],
            "kind": self.kind,
            "is_bot": self.is_bot,
            "issue_refs": list(self.issue_refs),
            "is_fix": self.is_fix,
        }


@dataclass(slots=True)
class FunctionInfo:
    """A Python function or method discovered by :mod:`ast`."""

    path: str
    name: str
    qualname: str
    lineno: int
    end_lineno: int
    complexity: int
    nested: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "name": self.name,
            "qualname": self.qualname,
            "lineno": self.lineno,
            "end_lineno": self.end_lineno,
            "complexity": self.complexity,
            "nested": self.nested,
        }


@dataclass(slots=True)
class FileInfo:
    """Static metrics for one Python file."""

    path: str
    role: str
    loc: int
    sloc: int
    classes: int
    functions: int
    nested_functions: int
    cyclomatic: int
    complexity_avg: float
    complexity_max: int
    parse_error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "role": self.role,
            "loc": self.loc,
            "sloc": self.sloc,
            "classes": self.classes,
            "functions": self.functions,
            "nested_functions": self.nested_functions,
            "cyclomatic": self.cyclomatic,
            "complexity_avg": self.complexity_avg,
            "complexity_max": self.complexity_max,
            "parse_error": self.parse_error,
        }


@dataclass(slots=True)
class CoverageInfo:
    """Line-coverage summary for one Python file."""

    path: str
    percent: float
    executed: int
    missing: int
    missing_lines: list[int] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "percent": self.percent,
            "executed": self.executed,
            "missing": self.missing,
            "missing_lines": list(self.missing_lines),
        }
