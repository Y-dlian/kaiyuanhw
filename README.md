# RepoSift

**面向开源 Python 仓库的提交历史、静态复杂度与测试覆盖分析工具**

[课程论文](docs/开源软件基础大作业_于继昊_20242081231.docx) · [论文 PDF](docs/开源软件基础大作业_于继昊_20242081231.pdf) · [自动分析报告](data/requests/report.md) · [复现步骤](docs/SUBMISSION_GUIDE.md) · [GitHub 仓库](https://github.com/Y-dlian/kaiyuanhw)

- 课程：2026 年开源软件基础
- 作者：于继昊（20242081231），大连理工大学软件学院，水下智能机器人专业
- 指导教师：任志磊
- 项目组：于继昊（单人，组长）
- 数据快照：`psf/requests` 提交 `c184a0aa`，版本 2.34.2，2026-12-26

---

## 1. 项目简介

RepoSift 把三类分散的数据放到同一张文件表中：

1. **Git 历史**：提交、作者、时间、变更路径、行增删、重命名和 issue 引用；
2. **Python AST**：文件角色、文件/函数级 McCabe 圈复杂度、函数表和代码行；
3. **coverage.py JSON**：每个源文件的执行行数、缺失行数和行覆盖率。

在此基础上，工具计算时间、作者、提交类型、文件级修复分布、Gini/Shannon 集中度、Spearman 相关、置换检验和偏相关，并用四个百分位特征构造可解释的文件热点得分。

本项目对应课程要求中的“分析开源软件仓库规律/特点/演化现象”和“使用 ast 等库实现程序静态/动态分析工具”，使用 Git 命令行、Python 标准库 `ast`、`coverage.py`、`pytest` 和 `matplotlib` 实现。

## 2. 主要结果

以 requests 为案例的分析结果（详见 [report.md](data/requests/report.md)）：

| 指标 | 结果 |
|---|---|
| 非合并提交 | 4,889 条 |
| 非机器人提交 | 4,820 条（69 条机器人提交） |
| 缺陷修复类提交 | 488 条（10.1%） |
| 作者数 | 781 位 |
| 时间跨度 | 2011-02-13 至 2026-12-26，177 个活跃月份 |
| 前 1 / 前 5 作者占比 | 45.8% / 62.7% |
| 作者分布 Gini | 0.793 |
| 修复触及前 10 文件占比 | 65.9% |
| Python 文件 / 函数 | 37 / 711（19 个源码文件有覆盖率） |
| 目标项目行覆盖率 | 88.8%（2106/2372 条语句） |
| 文件级修复—提交频度 | Spearman ρ = 0.860，p < 0.001 |
| 文件级修复—复杂度 | ρ = 0.761，p < 0.001 |
| 文件级修复—覆盖率 | ρ = -0.370，p = 0.127（不显著） |
| 控制提交频度后修复—复杂度 | 偏相关 0.550，p = 0.010 |
| 控制提交频度后修复—覆盖率 | 偏相关 -0.182，p = 0.516 |

主要结论：缺陷修复活动高度集中在少数核心文件和少数作者上；提交频度与复杂度是比“快照覆盖率”更直接的修复活动信号。在本案例中，高覆盖率并不能单独排除高频修改和复杂代码带来的风险。

## 3. 功能

- `reposift analyze`：一条命令完成历史挖掘、AST 扫描、覆盖率关联、统计、图表和报告；
- 支持 `--since` / `--until` 日期过滤；
- 支持排除合并提交、识别机器人账号；
- 使用 `git log --name-status -M` 和别名表合并重命名前后的历史；
- 使用 `coverage.py` JSON 做文件级覆盖率关联，支持绝对路径、相对路径和后缀匹配；
- 输出 `commits.csv`、`files.csv`、`functions.csv`、`monthly.csv`、`yearly.csv`、`authors.csv`、`hotspots.csv`、`summary.json`；
- 生成年度、月度、作者、洛伦兹、提交类型、热点和覆盖率散点共 7 幅图；
- 生成 Markdown 报告；
- 52 个 pytest 测试；核心逻辑行覆盖率 92.2%。

## 4. 目录结构

```text
RepoSift/
├─ README.md
├─ LICENSE
├─ pyproject.toml
├─ src/reposift/
│  ├─ models.py         # 数据结构
│  ├─ gitlog.py         # Git 历史挖掘
│  ├─ classify.py       # 提交分类与 issue/机器人识别
│  ├─ astscan.py        # AST 与圈复杂度
│  ├─ coverage_io.py    # coverage.py JSON 读取
│  ├─ stats.py          # Gini、熵、秩相关、置换、偏相关
│  ├─ metrics.py        # 时间/作者/文件/热点/覆盖率关联
│  ├─ charts.py         # 7 幅分析图
│  ├─ report.py         # CSV/JSON/Markdown 输出
│  ├─ pipeline.py       # 流水线编排
│  └─ cli.py / __main__.py
├─ tests/               # 52 个单元与集成测试
├─ scripts/
│  ├─ fetch_requests.py     # 固定快照的拉取脚本
│  ├─ run_requests_study.py # 一键运行案例
│  ├─ generate_charts.py    # 单独重绘图表
│  ├─ draw_diagrams.py      # 架构图/流程图
│  └─ build_thesis.py       # 生成论文 DOCX
├─ data/requests/
│  ├─ commits.csv / files.csv / functions.csv
│  ├─ monthly.csv / yearly.csv / authors.csv / hotspots.csv
│  ├─ summary.json
│  ├─ report.md
│  ├─ coverage.json
│  ├─ pytest_output.txt
│  └─ figures/*.png
└─ docs/
   ├─ 开源软件基础大作业_于继昊_20242081231.docx
   ├─ 开源软件基础大作业_于继昊_20242081231.pdf
   ├─ figures/architecture.png / workflow.png
   └─ SUBMISSION_GUIDE.md
```

## 5. 安装

要求 Python 3.10+、Git 2.x。建议在虚拟环境中运行：

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[test]"
```

如需复现目标项目的覆盖率，还需要 `coverage`、`pytest-httpbin`、`httpbin`、`trustme`、`pytest-mock` 和 `PySocks`。

## 6. 使用

### 6.1 查看版本

```powershell
reposift version
```

### 6.2 分析一个仓库

```powershell
reposift analyze --repo <本地仓库路径> --out data/requests `
  --coverage data/requests/coverage.json --top 20
```

不加 `--coverage` 时仍会分析 Git 历史和 AST，只是跳过覆盖率相关部分。加 `--no-charts` 可在没有 matplotlib 的环境中只生成表格和 Markdown。

### 6.3 复现 requests 案例

```powershell
# 1) 获取固定快照（脚本会补齐到 c184a0aa）
python scripts\fetch_requests.py --dest ..\_corpus\requests_gitee

# 2) 在目标仓库中运行测试并导出覆盖率
cd ..\_corpus\requests_gitee
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[socks]"
pip install pytest coverage pytest-httpbin==2.1.0 "httpbin~=0.10.0" trustme pytest-mock
coverage run --source=src/requests -m pytest tests -q
coverage json -o ..\..\RepoSift\data\requests\coverage.json

# 3) 运行分析
cd ..\..\RepoSift
reposift analyze --repo ..\_corpus\requests_gitee --out data/requests `
  --coverage data/requests/coverage.json --top 20
```

本次实验的运行环境为 Windows 11、Python 3.12、Git 2.53.0、coverage.py 7.18.1、pytest 7.4.4。requests 测试的原始输出为 632 passed、1 failed、3 skipped、1 xpassed；失败项与本机证书路径配置有关，覆盖率 JSON 已正常生成。

> 网络受限时，可先通过 Gitee 镜像拉取历史，再添加 GitHub 远端并 fetch 最新提交。论文的 6.1 节对此有说明；`scripts/fetch_requests.py` 会优先使用 Gitee 镜像并保留 canonical remote。

## 7. 测试

```powershell
$env:PYTHONPATH = "src"
pytest
coverage run --source=src/reposift -m pytest
coverage report -m
```

当前结果：52 个测试全部通过；核心逻辑（不含图表渲染模块和 `__main__.py`）覆盖率 92.2%，全部模块 78%。图表模块通过实际运行生成 7 幅图并逐幅检查。

## 8. 数据与论文

- 自动报告：[data/requests/report.md](data/requests/report.md)
- 课程论文：[docs/开源软件基础大作业_于继昊_20242081231.docx](docs/开源软件基础大作业_于继昊_20242081231.docx)
- 论文 PDF：[docs/开源软件基础大作业_于继昊_20242081231.pdf](docs/开源软件基础大作业_于继昊_20242081231.pdf)
- 提交说明：[docs/SUBMISSION_GUIDE.md](docs/SUBMISSION_GUIDE.md)

## 9. 已知限制

- 只分析 Python 源代码；不解析 JavaScript、C/C++ 等其他语言；
- 缺陷修复类别是提交消息规则驱动的操作性标签，不等于人工确认的缺陷；
- 文件级修复次数是“修复提交触及该文件”的共变更计数，不是缺陷定位；
- 覆盖率是快照覆盖率，未按版本回溯；
- 未接入 GitHub Issues/PR 评审、缺陷严重程度和 CI 结果；
- 相关分析不等于因果；单项目结论的外部效度有限。

## 10. 许可

代码以 MIT 许可证发布。论文、图表和数据表由作者为课程作业整理；requests 的提交历史和测试数据来自其公开仓库，遵循其原始许可证。
