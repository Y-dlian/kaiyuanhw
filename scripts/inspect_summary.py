import json
from pathlib import Path

summary = json.loads(
    Path("RepoSift/data/requests/summary.json").read_text(encoding="utf-8")
)
for key in [
    "commit_count",
    "human_commit_count",
    "bot_commit_count",
    "fix_commit_count",
    "fix_ratio",
    "author_count",
    "gini_author",
    "top1_author_share",
    "top5_author_share",
    "effective_contributors",
    "active_months",
    "files_touched",
    "avg_files_per_commit",
    "issue_ref_commit_count",
    "has_line_stats",
    "total_insertions",
    "total_deletions",
    "kind_counts",
]:
    print(key, summary[key])
print("top authors")
for author in summary["top_authors"][:8]:
    print(author["author"], author["commits"], round(author["share"], 3), author["fixes"])
print("top files")
for row in summary["top_files"][:10]:
    print(
        row["path"],
        row["fix_count"],
        row["commit_count"],
        row.get("cyclomatic"),
        row.get("coverage_pct"),
    )
print("coverage", summary["coverage"])
print("fix concentration", summary["fix_concentration"])
print("hotspots")
for row in summary["hotspots"][:10]:
    print(row["path"], round(row["hotspot_score"], 1), row["fix_count"], row.get("cyclomatic"), row.get("coverage_pct"))
