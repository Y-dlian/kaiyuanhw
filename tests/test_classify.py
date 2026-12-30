from datetime import datetime

import pytest

from reposift.classify import (
    classify_commits,
    classify_subject,
    extract_issue_refs,
    is_bot_author,
    kind_counts,
    parse_conventional,
)
from reposift.models import Commit


@pytest.mark.parametrize(
    ("subject", "expected"),
    [
        ("feat(api): add timeout support", "feat"),
        ("fix: correct redirect handling", "fix"),
        ("Fix crash on empty URL", "fix"),
        ("Prevent Response self-reference", "fix"),
        ("Don't lowercase the URL", "fix"),
        ("sessions: fix hooks type", "fix"),
        ("Add tests for URL parsing", "test"),
        ("Start testing on Python 3.13", "test"),
        ("Assert that both cookies were added", "test"),
        ("docs: update readme", "docs"),
        ("Clarify error description", "docs"),
        ("Bump urllib3", "build"),
        ("v2.4.3", "chore"),
        ("reverting 3357", "revert"),
        ("refactor: simplify parser", "refactor"),
        ("perf: cache the response text", "perf"),
        ("style: format imports", "style"),
        ("unknown-change-without-verb", "other"),
    ],
)
def test_classify_subject(subject: str, expected: str) -> None:
    assert classify_subject(subject) == expected


def test_parse_conventional_scope_and_breaking() -> None:
    kind, scope = parse_conventional("feat(api)!: remove legacy endpoint")
    assert kind == "feat"
    assert scope == "api"
    assert parse_conventional("not a conventional subject") == (None, None)


def test_issue_references_are_deduplicated() -> None:
    refs = extract_issue_refs(
        "fix: close #12 and #12",
        "Also see https://github.com/psf/requests/issues/34 and GH-56.",
    )
    assert refs == [12, 34, 56]


@pytest.mark.parametrize(
    ("author", "email", "expected"),
    [
        ("dependabot[bot]", "49699333+dependabot[bot]@users.noreply.github.com", True),
        ("pre-commit-ci[bot]", "66853113+pre-commit-ci[bot]@users.noreply.github.com", True),
        ("Kenneth Reitz", "me@kennethreitz.org", False),
    ],
)
def test_bot_detection(author: str, email: str, expected: bool) -> None:
    assert is_bot_author(author, email) is expected


def test_kind_counts_has_stable_vocabulary() -> None:
    commits = [
        Commit("a", "A", "a@example.com", datetime(2024, 1, 1), "feat: one"),
        Commit("b", "A", "a@example.com", datetime(2024, 1, 2), "fix: two"),
    ]
    classify_commits(commits)
    counts = kind_counts(commits)
    assert counts["feat"] == 1
    assert counts["fix"] == 1
    assert counts["docs"] == 0
