"""Publication-oriented charts generated from the analysis payload."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

NAVY = "#1F3A5F"
TEAL = "#2A9D8F"
AMBER = "#E9C46A"
CORAL = "#E76F51"
SLATE = "#8D99AE"
INK = "#24323D"
GRID = "#D9E1E8"

KIND_LABELS = {
    "feat": "新功能",
    "fix": "缺陷修复",
    "docs": "文档",
    "test": "测试",
    "refactor": "重构",
    "perf": "性能",
    "style": "风格",
    "build": "构建",
    "ci": "持续集成",
    "chore": "维护",
    "revert": "回滚",
    "other": "其他",
}

plt.rcParams.update(
    {
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "figure.dpi": 160,
        "savefig.dpi": 200,
        "axes.edgecolor": "#BFC9D2",
        "axes.labelcolor": INK,
        "xtick.color": "#4A5A68",
        "ytick.color": "#4A5A68",
        "text.color": INK,
        "axes.titleweight": "bold",
        "axes.titlesize": 12,
        "axes.labelsize": 10,
        "legend.fontsize": 8,
        "figure.facecolor": "white",
    }
)


def _style(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color=GRID, linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)


def _save(fig: plt.Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def plot_yearly(summary: dict, path: Path) -> Path:
    rows = [row for row in summary.get("by_year", []) if row["commits"] > 0]
    years = [str(row["year"]) for row in rows]
    commits = [row["commits"] for row in rows]
    ratios = [row["fix_ratio"] * 100 for row in rows]

    fig, ax = plt.subplots(figsize=(8.6, 4.0))
    ax.bar(years, commits, color=NAVY, width=0.68, label="提交数")
    _style(ax)
    ax.set_xlabel("年份")
    ax.set_ylabel("提交数", color=NAVY)
    ax.tick_params(axis="x", rotation=45)
    ax.tick_params(axis="y", labelcolor=NAVY)

    ax2 = ax.twinx()
    ax2.plot(years, ratios, color=CORAL, marker="o", linewidth=1.5, markersize=4, label="缺陷修复占比")
    ax2.set_ylabel("缺陷修复占比（%）", color=CORAL)
    ax2.tick_params(axis="y", labelcolor=CORAL)
    ax2.spines["top"].set_visible(False)
    ax2.set_ylim(0, max(ratios) * 1.35 if ratios else 100)

    ax.set_title("年度提交量与缺陷修复占比")
    handles = [plt.Rectangle((0, 0), 1, 1, color=NAVY), plt.Line2D([0], [0], color=CORAL, marker="o")]
    ax.legend(
        handles,
        ["提交数", "缺陷修复占比"],
        loc="upper center",
        bbox_to_anchor=(0.5, -0.28),
        ncol=2,
        frameon=False,
    )
    return _save(fig, path)


def plot_kinds(summary: dict, path: Path) -> Path:
    counts = summary.get("kind_counts", {})
    rows = [(key, value) for key, value in counts.items() if value > 0]
    rows.sort(key=lambda item: item[1])
    labels = [KIND_LABELS.get(key, key) for key, _ in rows]
    values = [value for _, value in rows]

    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    bars = ax.barh(labels, values, color=TEAL, height=0.65)
    _style(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.7, alpha=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("提交数")
    ax.set_title("提交类型分布")
    for bar, value in zip(bars, values):
        ax.text(bar.get_width() + max(values) * 0.01, bar.get_y() + bar.get_height() / 2,
                f"{value}", va="center", fontsize=8, color=INK)
    ax.set_xlim(0, max(values) * 1.16 if values else 1)
    return _save(fig, path)


def plot_authors(summary: dict, path: Path) -> Path:
    rows = summary.get("top_authors", [])[:10]
    rows = list(reversed(rows))
    labels = [row["author"][:34] for row in rows]
    values = [row["commits"] for row in rows]

    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    bars = ax.barh(labels, values, color=NAVY, height=0.65)
    _style(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.7, alpha=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("提交数")
    ax.set_title("贡献者提交量 Top 10")
    for bar, value in zip(bars, values):
        ax.text(bar.get_width() + max(values) * 0.01, bar.get_y() + bar.get_height() / 2,
                f"{value}", va="center", fontsize=8, color=INK)
    ax.set_xlim(0, max(values) * 1.16 if values else 1)
    return _save(fig, path)


def plot_monthly(summary: dict, path: Path) -> Path:
    rows = summary.get("monthly", [])
    if len(rows) > 60:
        rows = rows[-60:]
    labels = [row["month"] for row in rows]
    values = [row["commits"] for row in rows]
    window = 6
    rolling = []
    for index in range(len(values)):
        start = max(0, index - window + 1)
        window_values = values[start : index + 1]
        rolling.append(sum(window_values) / len(window_values))

    fig, ax = plt.subplots(figsize=(9.0, 3.7))
    ax.bar(labels, values, color="#C9D6E2", width=0.8, label="月度提交数")
    ax.plot(labels, rolling, color=NAVY, linewidth=2.0, label="6 个月移动平均")
    _style(ax)
    ax.set_title("最近 60 个月的提交活动")
    ax.set_ylabel("提交数")
    ax.set_xlabel("月份")
    step = max(1, len(labels) // 10)
    ax.set_xticks(range(0, len(labels), step))
    ax.set_xticklabels(labels[::step], rotation=45)
    ax.legend(loc="upper left", frameon=False)
    return _save(fig, path)


def plot_hotspots(summary: dict, path: Path) -> Path:
    rows = summary.get("hotspots", [])[:10]
    rows = list(reversed(rows))
    labels = [Path(row["path"]).name for row in rows]
    weights = summary.get("hotspot_weights", {})
    features = [
        ("fix_count", "缺陷修复", CORAL),
        ("cyclomatic", "复杂度", AMBER),
        ("commit_count", "提交频度", TEAL),
        ("coverage_gap", "覆盖缺口", SLATE),
    ]

    fig, ax = plt.subplots(figsize=(7.8, 4.7))
    left = np.zeros(len(rows))
    for key, label, color in features:
        values = np.array(
            [
                (row.get("hotspot_features") or {}).get(key, 0.0) * weights.get(key, 0.0)
                for row in rows
            ]
        )
        ax.barh(labels, values, left=left, color=color, label=label, height=0.65)
        left += values
    for index, total in enumerate(left):
        ax.text(total + 1.2, index, f"{total:.1f}", va="center", fontsize=8, color=INK)
    ax.set_xlim(0, 112)
    ax.set_xlabel("热点得分（0–100）")
    ax.set_title("源码文件热点得分构成 Top 10")
    _style(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.7, alpha=0.8)
    ax.grid(axis="y", visible=False)
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.5, -0.32), frameon=False)
    return _save(fig, path)


def plot_coverage_scatter(summary: dict, path: Path) -> Path:
    rows = [
        row
        for row in summary.get("files", [])
        if row.get("role") == "source"
        and row.get("coverage_pct") is not None
        and row.get("cyclomatic") is not None
    ]
    if not rows:
        return _save(plt.subplots(figsize=(6, 3.5))[0], path)

    x = np.array([row["coverage_pct"] for row in rows])
    y = np.array([row["fix_count"] for row in rows])
    sizes = np.array([max(40, row["cyclomatic"] * 8) for row in rows])
    fig, ax = plt.subplots(figsize=(7.6, 4.7))
    ax.scatter(x, y, s=sizes, color=TEAL, alpha=0.66, edgecolors="white", linewidth=1.0)
    cutoff = sorted(y, reverse=True)[min(2, len(y) - 1)]
    offsets = {
        "models.py": (8, 4),
        "sessions.py": (8, -12),
        "utils.py": (-66, -22),
        "__init__.py": (9, 9),
        "help.py": (8, 9),
        "certs.py": (-58, -20),
        "cookies.py": (-62, 22),
    }
    for row in rows:
        if row["fix_count"] >= cutoff or row["coverage_pct"] < 80:
            name = Path(row["path"]).name
            ax.annotate(
                name,
                (row["coverage_pct"], row["fix_count"]),
                textcoords="offset points",
                xytext=offsets.get(name, (6, 5)),
                fontsize=7.5,
                color=INK,
            )
    coverage_stats = summary.get("coverage", {})
    if coverage_stats.get("available"):
        ax.text(
            0.02,
            0.97,
            f"Spearman ρ = {coverage_stats['spearman_fix_coverage']:.3f}，"
            f"p = {coverage_stats['p_fix_coverage']:.3f}",
            transform=ax.transAxes,
            va="top",
            fontsize=8.5,
            color="#4A5A68",
        )
    ax.set_xlabel("测试覆盖率（%）")
    ax.set_ylabel("缺陷修复提交数")
    ax.set_title("测试覆盖率与缺陷修复次数")
    _style(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.7, alpha=0.8)
    return _save(fig, path)


def plot_lorenz(summary: dict, path: Path) -> Path:
    rows = summary.get("authors", [])
    counts = sorted((row["commits"] for row in rows), reverse=True)
    total = sum(counts)
    if not counts or total == 0:
        return _save(plt.subplots(figsize=(5, 4))[0], path)
    cumulative = np.cumsum(counts) / total
    x = np.arange(1, len(cumulative) + 1) / len(cumulative)
    fig, ax = plt.subplots(figsize=(5.4, 4.2))
    ax.plot(x * 100, cumulative * 100, color=NAVY, linewidth=2.0)
    ax.plot([0, 100], [0, 100], color=SLATE, linestyle="--", linewidth=1.0)
    ax.fill_between(x * 100, cumulative * 100, x * 100, color=TEAL, alpha=0.12)
    ax.set_xlabel("贡献者累计占比（%）")
    ax.set_ylabel("提交累计占比（%）")
    ax.set_title("贡献集中度的洛伦兹曲线")
    _style(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.7, alpha=0.8)
    return _save(fig, path)


def generate_charts(summary: dict, out_dir: str | Path) -> dict[str, str]:
    """Generate all figures and return their relative paths."""

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = {
        "yearly": plot_yearly(summary, out / "yearly_activity.png"),
        "kinds": plot_kinds(summary, out / "commit_kinds.png"),
        "authors": plot_authors(summary, out / "authors.png"),
        "monthly": plot_monthly(summary, out / "monthly_activity.png"),
        "hotspots": plot_hotspots(summary, out / "hotspots.png"),
        "coverage": plot_coverage_scatter(summary, out / "coverage_vs_fix.png"),
        "lorenz": plot_lorenz(summary, out / "lorenz.png"),
    }
    return {key: str(path) for key, path in paths.items()}
