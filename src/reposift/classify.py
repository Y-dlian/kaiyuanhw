"""Rule-based classification of commit messages.

The classifier is intentionally transparent.  It uses (1) Conventional Commit
prefixes when present and (2) a small set of ordered lexical rules otherwise.
The rules are deterministic, cheap, and can be audited in the accompanying
thesis.  They are not meant to replace a learned model.
"""

from __future__ import annotations

import re
from collections import Counter

from .models import Commit

# Conventional Commit types and their normalised names.
_CONVENTIONAL = {
    "feat": "feat",
    "feature": "feat",
    "fix": "fix",
    "bugfix": "fix",
    "hotfix": "fix",
    "docs": "docs",
    "doc": "docs",
    "test": "test",
    "tests": "test",
    "refactor": "refactor",
    "perf": "perf",
    "performance": "perf",
    "style": "style",
    "build": "build",
    "ci": "ci",
    "chore": "chore",
    "revert": "revert",
}

_CONVENTIONAL_RE = re.compile(
    r"^(?P<type>[A-Za-z]+)(?:\((?P<scope>[^)]*)\))?(?P<breaking>!)?:\s*(?P<desc>.+)$"
)

_ISSUE_RE = re.compile(
    r"(?:#|GH-|gh-)(\d+)|https?://github\.com/[^/\s]+/[^/\s]+/issues/(\d+)"
)

_BOT_RE = re.compile(
    r"\[bot\]|dependabot|pre-commit-ci|renovate|github-actions", re.IGNORECASE
)

_TEST_RE = re.compile(
    r"^\W*(?:tests?|testing|start\s+testing|stop\s+inheriting)\b|"
    r"^\W*(?:add|remove|update)\s+(?:a\s+)?tests?\b",
    re.IGNORECASE,
)
_DOCS_RE = re.compile(
    r"^\W*(?:docs?|documentation|readme|changelog|clarify)\b|"
    r"^\W*(?:update|add|fix|improve|remove)\s+(?:the\s+)?"
    r"(?:docs?|documentation|readme|changelog)\b",
    re.IGNORECASE,
)
_CI_RE = re.compile(
    r"^\W*(?:ci|travis|github(?: actions?)?|workflows?)\b", re.IGNORECASE
)
_CI_ANY_RE = re.compile(r"\b(?:travis|appveyor|github\s+actions?)\b", re.IGNORECASE)
_BUILD_RE = re.compile(
    r"^\W*(?:build|packaging|deps|dependencies|bump|release)\b", re.IGNORECASE
)
_PERF_RE = re.compile(
    r"^\W*(?:perf|performance|optimize|optimise|speed\s+up|cache)\b", re.IGNORECASE
)
_REFACTOR_RE = re.compile(
    r"^\W*(?:refactor|cleanup|clean\s+up|simplify|restructure|reorganize)\b",
    re.IGNORECASE,
)
_STYLE_RE = re.compile(
    r"^\W*(?:style|format|lint|typo|whitespace)\b", re.IGNORECASE
)
_FIX_RE = re.compile(
    r"^\W*(?:fix|fixes|fixed|bug|bugfix|hotfix|correct|corrects|don'?t|do\s+not)\b",
    re.IGNORECASE,
)
_FEAT_RE = re.compile(
    r"^\W*(?:add|adds|added|implement|implements|introduce|introduces|support|"
    r"new|allow|allows|enable|enables|provide|provides|create|creates|auto)\b",
    re.IGNORECASE,
)
_REVERT_RE = re.compile(r"^\W*revert(?:ing|ed|s)?\b", re.IGNORECASE)
_RELEASE_RE = re.compile(r"^\W*v?\d+\.\d+(?:\.\d+)?\b", re.IGNORECASE)
_CHORE_RE = re.compile(
    r"^\W*(?:chore|update|updates|updated|drop|remove|move|rename|change|use|"
    r"switch|set|improve|tweak|avoid|handle|make|keep|ensure|ignore|"
    r"increase|upgrade|migrate|inline|disable|port|polish|consider|no\s+more)\b",
    re.IGNORECASE,
)
_SCOPED_FIX_RE = re.compile(
    r"^\W*[a-z][a-z0-9_.-]*:\s*(?:fix|fixes|fixed|bug|bugfix|hotfix)\b",
    re.IGNORECASE,
)
_FIX_ANY_RE = re.compile(
    r"\b(?:fix|fixes|fixed|bug|bugfix|hotfix|crash|regression|incorrect|wrong|"
    r"mishandl\w*|broken|failure|fails|fail|prevent|prevents|preserve|preserves|"
    r"avoid|avoids|correction|corrects)\b",
    re.IGNORECASE,
)
_TEST_ANY_RE = re.compile(
    r"\btests?\b|\btesting\b|\btest[- ]case\b|\bunit[- ]tests?\b|^\W*assert\b",
    re.IGNORECASE,
)
_DOCS_ANY_RE = re.compile(
    r"\bdocs?\b|\bdocumentation\b|\breadme\b|\bchangelog\b|\bwording\b|"
    r"\bauthors\b|\bhistory\b|\bfaq\b|\bsphinx\b|\.rst\b|\bcomments?\b|"
    r"\bquickstart\b|\bcontributing\b|\brelease\s+(?:info|notes?)\b",
    re.IGNORECASE,
)
_STYLE_ANY_RE = re.compile(
    r"\b(?:typo|misspell\w*|spelling|whitespace|pep8|flake8|lint)\b", re.IGNORECASE
)
_RELEASE_INFO_RE = re.compile(r"\brelease\s+information\b", re.IGNORECASE)
_REFACTOR_ANY_RE = re.compile(
    r"^\W*(?:cleaner|cleaning|parameterize|port)\b|\bcleanup\b|\bclean\s+up\b|"
    r"\brearrang\w*\b|\breorder\w*\b",
    re.IGNORECASE,
)
_FIX_RELEASE_RE = re.compile(
    r"^\W*release\s+(?!the\s+v?\d|v?\d)", re.IGNORECASE
)


def parse_conventional(subject: str) -> tuple[str | None, str | None]:
    """Return ``(kind, scope)`` for a Conventional Commit subject."""

    match = _CONVENTIONAL_RE.match(subject.strip())
    if not match:
        return None, None
    raw = match.group("type").lower()
    return _CONVENTIONAL.get(raw), match.group("scope")


def classify_subject(subject: str) -> str:
    """Classify a commit subject into a coarse change type.

    The order is important: test, documentation and maintenance rules are
    checked before the generic "add/implement" rule so that, for example,
    ``Add tests for URL parsing`` is labelled as a test change rather than a
    feature.
    """

    subject = subject.strip()
    if not subject:
        return "other"

    kind, _ = parse_conventional(subject)
    if kind:
        return kind

    for kind, pattern in (
        ("revert", _REVERT_RE),
        ("chore", _RELEASE_RE),
        ("test", _TEST_RE),
        ("test", _TEST_ANY_RE),
        ("docs", _DOCS_ANY_RE),
        ("docs", _DOCS_RE),
        ("chore", _RELEASE_INFO_RE),
        ("ci", _CI_RE),
        ("ci", _CI_ANY_RE),
        ("fix", _FIX_RELEASE_RE),
        ("build", _BUILD_RE),
        ("perf", _PERF_RE),
        ("refactor", _REFACTOR_ANY_RE),
        ("refactor", _REFACTOR_RE),
        ("style", _STYLE_ANY_RE),
        ("style", _STYLE_RE),
        ("fix", _SCOPED_FIX_RE),
        ("fix", _FIX_RE),
        ("fix", _FIX_ANY_RE),
        ("feat", _FEAT_RE),
        ("chore", _CHORE_RE),
    ):
        if pattern.search(subject):
            return kind

    # A closing reference in the subject is strong evidence of a bug fix even
    # when the wording is unusual, e.g. "Close #123".
    if re.search(r"^\W*(?:close|closes|closed|resolve|resolves)\s+#\d+", subject, re.I):
        return "fix"

    return "other"


def extract_issue_refs(subject: str, body: str = "") -> list[int]:
    """Extract issue/PR numbers from a commit message."""

    text = f"{subject}\n{body}"
    refs: set[int] = set()
    for match in _ISSUE_RE.finditer(text):
        value = match.group(1) or match.group(2)
        if value:
            refs.add(int(value))
    return sorted(refs)


def is_bot_author(author: str, email: str = "") -> bool:
    """Heuristic detection of automation accounts."""

    return bool(_BOT_RE.search(f"{author} {email}"))


def classify_commit(commit: Commit) -> Commit:
    """Populate the derived fields of a commit in place and return it."""

    commit.kind = classify_subject(commit.subject)
    commit.is_fix = commit.kind == "fix"
    commit.issue_refs = extract_issue_refs(commit.subject, commit.body)
    commit.is_bot = is_bot_author(commit.author, commit.email)
    return commit


def classify_commits(commits: list[Commit]) -> list[Commit]:
    for commit in commits:
        classify_commit(commit)
    return commits


def kind_counts(commits: list[Commit]) -> dict[str, int]:
    """Count labels, always returning the full vocabulary for stable tables."""

    counts = Counter(commit.kind for commit in commits)
    vocabulary = [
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
    return {kind: counts.get(kind, 0) for kind in vocabulary}
