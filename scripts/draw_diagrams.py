from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

NAVY = "#1F3A5F"
TEAL = "#2A9D8F"
AMBER = "#E9C46A"
CORAL = "#E76F51"
SLATE = "#8D99AE"
LIGHT = "#F4F7FA"
WHITE = "#FFFFFF"

plt.rcParams.update(
    {
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
    }
)


def box(ax, x, y, w, h, text, fill=WHITE, edge=NAVY, size=10, weight="normal"):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.15,rounding_size=1.2",
        linewidth=1.2,
        edgecolor=edge,
        facecolor=fill,
        zorder=2,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=size,
        fontweight=weight,
        color="#24323D",
        zorder=3,
        linespacing=1.5,
    )
    return patch


def arrow(ax, start, end, color=SLATE):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=13,
            linewidth=1.4,
            color=color,
            shrinkA=3,
            shrinkB=3,
            zorder=1,
        )
    )


def architecture(out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    box(ax, 27, 86, 46, 10, "命令行入口 / Python API\nreposift analyze · version", fill=NAVY, edge=NAVY, size=10, weight="bold")
    ax.texts[-1].set_color("white")
    box(ax, 24, 68, 52, 10, "分析流水线 Pipeline\n参数校验 · 日期过滤 · 任务编排", fill=LIGHT, edge=TEAL, size=10, weight="bold")

    box(ax, 5, 44, 27, 13, "Git 历史挖掘器\n提交元数据 · 变更路径\n重命名合并 · 行增删", fill=WHITE, edge=NAVY, size=9)
    box(ax, 36.5, 44, 27, 13, "Python AST 扫描器\n文件角色 · 函数表\n圈复杂度", fill=WHITE, edge=TEAL, size=9)
    box(ax, 68, 44, 27, 13, "覆盖率读取器\ncoverage.py JSON\n路径归一化", fill=WHITE, edge=AMBER, size=9)

    box(ax, 16, 23, 68, 12, "指标计算与关联\n提交分类 · 作者集中度 · 文件热点 · 覆盖率相关 · 置换检验", fill=LIGHT, edge=CORAL, size=10, weight="bold")
    box(ax, 8, 5, 84, 10, "输出层  CSV/JSON 指标表 · Markdown 分析报告 · PNG 图表 · summary.json", fill=TEAL, edge=TEAL, size=10, weight="bold")
    ax.texts[-1].set_color("white")

    arrow(ax, (50, 86), (50, 78))
    for x in (18.5, 50, 81.5):
        arrow(ax, (50, 68), (x, 57))
    for x in (18.5, 50, 81.5):
        arrow(ax, (x, 44), (50, 35))
    arrow(ax, (50, 23), (50, 15))

    ax.text(2, 95, "输入", fontsize=9, color="#4A5A68")
    ax.text(2, 36, "派生数据", fontsize=9, color="#4A5A68")
    ax.set_title("RepoSift 系统架构", fontsize=15, fontweight="bold", pad=12)
    fig.tight_layout()
    fig.savefig(out, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def workflow(out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    steps = [
        (5, 68, "① 数据准备\n固定仓库快照与测试环境", NAVY, WHITE),
        (38, 68, "② Git 历史挖掘\n提交、作者、路径、增删行", TEAL, WHITE),
        (71, 68, "③ 提交分类\nConventional 前缀 + 词汇规则", AMBER, "#24323D"),
        (71, 34, "④ 静态与动态分析\nAST 复杂度；coverage.py 行覆盖", CORAL, WHITE),
        (38, 34, "⑤ 关联与建模\n重命名归并、分位数热点、统计检验", SLATE, WHITE),
        (5, 34, "⑥ 报告生成\nCSV、JSON、Markdown、图表", NAVY, WHITE),
    ]
    for x, y, text, fill, color in steps:
        box(ax, x, y, 24, 16, text, fill=fill, edge=fill, size=9)
        ax.texts[-1].set_color(color)

    arrow(ax, (29, 76), (38, 76))
    arrow(ax, (62, 76), (71, 76))
    arrow(ax, (83, 68), (83, 50))
    arrow(ax, (71, 42), (62, 42))
    arrow(ax, (38, 42), (29, 42))
    arrow(ax, (17, 34), (17, 24))
    box(ax, 17, 8, 65, 10, "结论：活动阶段、贡献集中度、缺陷热点与覆盖率的关系", fill=LIGHT, edge=NAVY, size=9.5, weight="bold")
    arrow(ax, (49.5, 18), (49.5, 8))
    ax.set_title("RepoSift 分析流程", fontsize=15, fontweight="bold", pad=10)
    fig.tight_layout()
    fig.savefig(out, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def main() -> None:
    out_dir = Path(__file__).resolve().parents[1] / "docs" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    print(architecture(out_dir / "architecture.png"))
    print(workflow(out_dir / "workflow.png"))


if __name__ == "__main__":
    main()
