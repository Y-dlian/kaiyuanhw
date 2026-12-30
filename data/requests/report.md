# RepoSift 自动分析报告

本报告由 RepoSift 自动生成，分析对象为开源 Python 项目 `requests`。分析口径：排除合并提交和机器人账号，按文件路径归并提交；缺陷修复由提交消息规则识别，覆盖率来自 `coverage.py` 的 JSON 报告。

## 1 数据快照

- 仓库：`https://github.com/psf/requests.git`
- 分析快照：`c184a0aa7339f34552864ca8adcd1b9b5191e9ea`（`v2.34.2-35-gc184a0aa`）
- 分析时间：2026-12-30T08:16:19.189637+00:00
- 提交总数：4889 条（不含合并提交），其中 4820 条来自非机器人账号。
- 时间跨度：2011-02-13 至 2026-12-26，活跃月份 177 个。

## 2 提交活动

![年度提交量与缺陷修复占比](figures/yearly_activity.png)

| 年份 | 提交数 | 缺陷修复 | 修复占比 | 活跃作者 |
|---|---|---|---|---|
| 2017 | 499 | 51 | 10.2% | 77 |
| 2018 | 196 | 19 | 9.7% | 40 |
| 2019 | 249 | 11 | 4.4% | 41 |
| 2020 | 73 | 7 | 9.6% | 41 |
| 2021 | 58 | 10 | 17.2% | 34 |
| 2022 | 41 | 9 | 22.0% | 21 |
| 2023 | 73 | 10 | 13.7% | 34 |
| 2024 | 41 | 5 | 12.2% | 12 |
| 2025 | 26 | 0 | 0.0% | 16 |
| 2026 | 76 | 14 | 18.4% | 22 |

## 3 提交类型与缺陷修复

![提交类型分布](figures/commit_kinds.png)

| 类别 | 提交数 |
|---|---|
| 新功能 | 294 |
| 缺陷修复 | 488 |
| 文档 | 935 |
| 测试 | 404 |
| 重构 | 95 |
| 性能 | 2 |
| 构建/CI | 38 |
| 维护 | 706 |
| 其他 | 1702 |

在全部 4820 条非机器人提交中，规则识别出 488 条缺陷修复提交，修复占比为 10.1%；575 条提交引用了 520 个不同的 issue/PR 编号。

## 4 贡献者结构

![贡献者提交量 Top 10](figures/authors.png)

| 贡献者 | 提交数 | 占比 | 修复数 | 修复占比 |
|---|---|---|---|---|
| Kenneth Reitz | 2209 | 45.8% | 123 | 5.6% |
| Cory Benfield | 329 | 6.8% | 20 | 6.1% |
| Nate Prewitt | 236 | 4.9% | 20 | 8.5% |
| Ian Cordasco | 203 | 4.2% | 41 | 20.2% |
| Shivaram Lingamneni | 45 | 0.9% | 3 | 6.7% |
| Braulio Valdivielso Martínez | 42 | 0.9% | 7 | 16.7% |
| David Pursehouse | 31 | 0.6% | 2 | 6.5% |
| Kevin Burke | 28 | 0.6% | 0 | 0.0% |
| daftshady | 24 | 0.5% | 6 | 25.0% |
| Chase Sterling | 21 | 0.4% | 6 | 28.6% |

![贡献集中度洛伦兹曲线](figures/lorenz.png)

作者层级的 Gini 系数为 0.793，提交量排名前 1 的贡献者占 45.8%，前 5 名占 62.7%，有效贡献者数量（Shannon 熵的指数）为 34.3。

## 5 文件热点

![文件热点得分构成](figures/hotspots.png)

热点得分是四个百分位特征的加权和：缺陷修复 40%、圈复杂度 25%、提交频度 20%、测试覆盖缺口 15%。权重可由项目团队根据质量目标调整，并会在 `summary.json` 中记录。

| 文件 | 热点得分 | 修复数 | 圈复杂度 | 覆盖率（%） |
|---|---|---|---|---|
| src/requests/models.py | 91.1 | 136 | 154 | 92.4 |
| src/requests/utils.py | 86.7 | 57 | 162 | 89.6 |
| src/requests/sessions.py | 85.6 | 68 | 93 | 96.0 |
| src/requests/adapters.py | 77.5 | 28 | 61 | 88.3 |
| src/requests/__init__.py | 77.2 | 14 | 18 | 59.4 |
| src/requests/auth.py | 72.5 | 27 | 39 | 88.0 |
| src/requests/cookies.py | 70.0 | 11 | 72 | 79.3 |
| src/requests/api.py | 54.9 | 13 | 2 | 86.4 |
| src/requests/compat.py | 53.8 | 7 | 8 | 86.7 |
| src/requests/help.py | 47.2 | 3 | 15 | 65.6 |

有缺陷修复记录的文件共 90 个，修复次数排名前 10 的文件贡献了全部修复提交的 65.9%。

## 6 测试覆盖与缺陷修复

![测试覆盖率与缺陷修复次数](figures/coverage_vs_fix.png)

| 变量对 | Spearman ρ | 置换检验 p 值 |
|---|---|---|
| 修复次数 vs 覆盖率 | -0.370 | 0.127 |
| 复杂度 vs 覆盖率 | -0.306 | 0.206 |
| 修复次数 vs 复杂度 | 0.761 | 0.000 |
| 修复次数 vs 提交频度 | 0.860 | 0.000 |
| 修复次数 vs 复杂度（控制提交频度） | 0.550 | 0.010 |
| 修复次数 vs 覆盖率（控制提交频度） | -0.182 | 0.516 |

有效样本为 19 个源码文件。覆盖率最低的文件如下：

| 文件 | 覆盖率（%） | 修复数 | 圈复杂度 |
|---|---|---|---|
| src/requests/__init__.py | 59.4 | 14 | 18 |
| src/requests/help.py | 65.6 | 3 | 15 |
| src/requests/certs.py | 66.7 | 1 | 2 |
| src/requests/cookies.py | 79.3 | 11 | 72 |
| src/requests/api.py | 86.4 | 13 | 2 |
| src/requests/compat.py | 86.7 | 7 | 8 |
| src/requests/auth.py | 88.0 | 27 | 39 |
| src/requests/adapters.py | 88.3 | 28 | 61 |

## 7 复杂度

| 位置 | 函数 | 圈复杂度 |
|---|---|---|
| src/requests/models.py:183 | RequestEncodingMixin._encode_files | 21 |
| src/requests/adapters.py:634 | HTTPAdapter.send | 20 |
| src/requests/auth.py:157 | HTTPDigestAuth.build_digest_header | 19 |
| src/requests/models.py:577 | PreparedRequest.prepare_body | 19 |
| src/requests/utils.py:819 | should_bypass_proxies | 19 |
| src/requests/models.py:484 | PreparedRequest.prepare_url | 18 |
| src/requests/utils.py:160 | super_len | 16 |
| src/requests/utils.py:231 | get_netrc_auth | 16 |
| src/requests/sessions.py:186 | SessionRedirectMixin.resolve_redirects | 15 |
| src/requests/adapters.py:307 | HTTPAdapter.cert_verify | 14 |

## 8 结论

- 项目的历史活动呈现出明显的阶段性；缺陷修复是长期存在的主要工作类型之一。
- 少量核心文件承担了较高比例的缺陷修复，适合作为回归测试和评审的优先对象。
- 文件级覆盖率与缺陷修复次数的关系需要结合样本量解读；较低的覆盖率与较高的修复频度可能共同指向高风险模块，但并不构成因果结论。
- 后续可以在文件级数据中加入缺陷严重程度、issue 标签和版本发布边界，以改进热点模型的解释力。

## 复现

```bash
reposift analyze --repo <requests-path> --out <output-dir> --coverage <coverage.json>
```
