# 提交说明（给于继昊）

## 1. 当前交付物

| 文件 | 用途 |
|---|---|
| `docs/开源软件基础大作业_于继昊_20242081231.docx` | 论文电子版，34 页（含封面），目录和页码已按删页后的正文更新 |
| `docs/开源软件基础大作业_于继昊_20242081231.pdf` | 论文 PDF（34 页），便于检查和直接打印 |
| `data/requests/report.md` | RepoSift 自动生成的分析报告 |
| `data/requests/*.csv`、`summary.json` | 可复核的导出数据 |
| `src/reposift/`、`tests/`、`scripts/` | 源程序和 52 个测试 |
| `data/requests/coverage.json` | 目标项目的 coverage.py JSON |
| `data/requests/pytest_output.txt` | 目标项目测试原始输出 |

论文中使用的学号为 **20242081231**，项目组为 **于继昊（单人，组长）**。当前定稿已按你删页后的内容更新：封面不编页码，正文页脚显示“第 X 页 / 共 33 页”，PDF 总页数为 34 页（含封面）。如只需改页脚或目录，请在 Word 中更新域/目录，不要重跑 `scripts/build_thesis.py`，否则会重新生成完整版并覆盖删页结果。

## 2. 把源程序提交到 GitHub

课程要求由组长创建 GitHub 仓库并提交源程序。当前工程已经包含按功能拆分的本地 Git 提交历史，但还没有绑定远程仓库。请按下面步骤操作（把 `<你的GitHub用户名>` 替换为实际用户名）：

```powershell
cd RepoSift
git status

# 在 GitHub 网页端新建一个名为 RepoSift 的空仓库（不要勾选 README、.gitignore、License）
git remote add origin https://github.com/<你的GitHub用户名>/RepoSift.git
git branch -M main
git push -u origin main
```

如果本地还没有 `git` 提交历史，可先检查：

```powershell
git log --oneline -10
```

当前预期应能看到从“脚手架”“Git 历史”“AST/覆盖率”“指标/图表”“测试”“数据”“论文”等分步提交。提交作者应为 **于继昊**。如果使用小组账号，请把组员加入仓库并让他们补充各自的提交；本项目当前按单人完成。

> 不要提交 `_corpus/`、`.venv/`、`docs/preview*` 等中间目录；`.gitignore` 已排除大部分环境文件。

## 3. 提交前检查清单

- [ ] GitHub 仓库已创建，`origin` 指向正确仓库，`main` 分支已 push。
- [ ] `reposift version` 可以运行，`pytest` 52 项全部通过。
- [ ] `docs/` 下的 DOCX 和 PDF 都能打开；目录页码与 Word 中一致。
- [ ] 论文封面学号、姓名、学院、专业、指导教师、完成日期正确。
- [ ] `data/requests/summary.json`、`report.md` 和图表齐全。
- [ ] 论文中提到的 52 个测试、632 项目标测试、88.8% 覆盖率与导出的数据一致。
- [ ] 目标项目的测试输出和 coverage.json 已随仓库提交。
- [ ] 纸质版已按学院要求打印；电子版按课程通知发至助教邮箱。
- [ ] 如果课程要求提交压缩包，建议压缩 `RepoSift/` 整个目录，保留 `.git` 以便检查提交历史。

## 4. 课程要求对照

| 课程要求 | 本项目的对应内容 |
|---|---|
| 使用课程讲授的开源软件工具/类库 | Git 命令行、Python `ast`、coverage.py、pytest、matplotlib |
| 推荐分析开源软件仓库规律/演化现象 | requests 提交历史、作者、类型、修复分布、热点 |
| 鼓励实现静态/动态分析工具 | 静态 AST 圈复杂度 + 动态覆盖率关联 + 统计分析 |
| 文档结构接近毕业设计 | 摘要、绪论、相关技术、需求、设计、实现、实验、测试、总结、参考文献、附录 |
| 组员信息 | 当前为单人项目，封面和论文中已写明 |
| 源程序提交 GitHub | 本地 Git 仓库已按功能拆分提交，按本文第 2 节 push |
| 截止时间 | 2026 年 12 月 30 日完成，元旦前提交 |

## 5. 如果还需要改

- 当前定稿是手工删页后的 34 页版本；直接在 Word 中修改封面/组员/学号并更新目录即可。若确实要按原始完整版重新生成，可编辑 `scripts/build_thesis.py` 后运行：

```powershell
& "C:\Users\Y\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe" scripts\build_thesis.py
```

- 重新跑分析：

```powershell
$env:PYTHONPATH = "src"
reposift analyze --repo ..\_corpus\requests_gitee --out data/requests --coverage data/requests/coverage.json --top 20
```

- 重新跑测试：

```powershell
$env:PYTHONPATH = "src"
pytest
```
