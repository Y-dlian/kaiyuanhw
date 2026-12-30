"""Fetch the pinned requests snapshot used by the case study.

The course environment may have difficulty reaching GitHub directly.  The
script therefore starts from the Gitee mirror, adds the canonical GitHub remote
for provenance, and fetches the latest main branch through a read-only proxy.
The final checkout is pinned to the SHA used in the paper.
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

PINNED_COMMIT = "c184a0aa7339f34552864ca8adcd1b9b5191e9ea"
GITEE = "https://gitee.com/mirrors/requests.git"
GITHUB = "https://github.com/psf/requests.git"
GITHUB_PROXY = "https://ghproxy.net/https://github.com/psf/requests.git"


def run(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dest", required=True, help="destination directory")
    parser.add_argument("--commit", default=PINNED_COMMIT)
    args = parser.parse_args()
    dest = Path(args.dest).expanduser().resolve()

    if not (dest / ".git").exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--quiet", GITEE, str(dest)], check=True)

    # Keep the mirror as origin, but record the canonical upstream explicitly.
    remotes = subprocess.run(
        ["git", "-C", str(dest), "remote"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    if "canonical" not in remotes:
        run(dest, "remote", "add", "canonical", GITHUB)
    if "ghproxy" not in remotes:
        run(dest, "remote", "add", "ghproxy", GITHUB_PROXY)

    run(dest, "fetch", "--quiet", "ghproxy", "main")
    run(dest, "fetch", "--quiet", "ghproxy", "--tags")
    run(dest, "checkout", "--quiet", "--detach", args.commit)
    head = subprocess.run(
        ["git", "-C", str(dest), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    print(f"checked out {head} in {dest}")


if __name__ == "__main__":
    main()
