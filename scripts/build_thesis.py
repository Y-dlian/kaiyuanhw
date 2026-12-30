from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "requests"
S = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
C = S["coverage"]
FIG = DATA / "figures"
DOC_FIG = ROOT / "docs" / "figures"
OUT = ROOT / "docs" / "开源软件基础大作业_于继昊_20242081231.docx"

BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(0x59, 0x59, 0x59)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)


def pct(value: float, digits: int = 1) -> str:
    return f"{value * 100:.{digits}f}%"


def pval(value: float) -> str:
    return "<0.001" if value < 0.001 else f"{value:.3f}"


def set_style_font(style, east: str, latin: str, size: float, bold: bool = False) -> None:
    style.font.name = latin
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = BLACK
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), east)


def set_run_font(run, east: str = "宋体", latin: str = "Times New Roman", size: float = 12,
                 bold: bool = False, color: RGBColor | None = None, italic: bool = False) -> None:
    run.font.name = latin
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), east)


def no_indent(paragraph) -> None:
    paragraph.paragraph_format.first_line_indent = Pt(0)


def para(text: str = "", *, indent: bool = True, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         size: float = 12, east: str = "宋体", latin: str = "Times New Roman",
         bold: bool = False, space_before: float = 0, space_after: float = 0,
         line_spacing: float = 1.5, italic: bool = False, color: RGBColor | None = None,
         style: str | None = None):
    paragraph = doc.add_paragraph(style=style)
    if not indent:
        no_indent(paragraph)
    paragraph.alignment = align
    paragraph.paragraph_format.space_before = Pt(space_before)
    paragraph.paragraph_format.space_after = Pt(space_after)
    paragraph.paragraph_format.line_spacing = line_spacing
    if text:
        run = paragraph.add_run(text)
        set_run_font(run, east, latin, size, bold, color, italic)
    return paragraph


def h1(text: str, *, center: bool = False, page_break: bool = True) -> None:
    paragraph = doc.add_heading(text, level=1)
    if page_break:
        paragraph.paragraph_format.page_break_before = True
    if center:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_with_next = True


def h2(text: str) -> None:
    paragraph = doc.add_heading(text, level=2)
    paragraph.paragraph_format.keep_with_next = True


def h3(text: str) -> None:
    paragraph = doc.add_heading(text, level=3)
    paragraph.paragraph_format.keep_with_next = True


def bullet(text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(0.74)
    paragraph.paragraph_format.first_line_indent = Cm(-0.37)
    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = paragraph.add_run("• " + text)
    set_run_font(run, "宋体", "Times New Roman", 12)


def formula(text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    no_indent(paragraph)
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(3)
    run = paragraph.add_run(text)
    set_run_font(run, "宋体", "Cambria Math", 11.5)


def caption(text: str, *, keep_with_next: bool = False) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    no_indent(paragraph)
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.keep_with_next = keep_with_next
    run = paragraph.add_run(text)
    set_run_font(run, "宋体", "Times New Roman", 10.5, bold=True)


def figure(filename: Path, label: str, width_cm: float = 14.8) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    no_indent(paragraph)
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run()
    run.add_picture(str(filename), width=Cm(width_cm))
    caption(label)


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text: str, *, bold: bool = False, size: float = 10.5,
                  align=WD_ALIGN_PARAGRAPH.LEFT) -> None:
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    paragraph = cell.paragraphs[0]
    paragraph.alignment = align
    no_indent(paragraph)
    paragraph.paragraph_format.space_before = Pt(1)
    paragraph.paragraph_format.space_after = Pt(1)
    paragraph.paragraph_format.line_spacing = 1.0
    run = paragraph.add_run(str(text))
    set_run_font(run, "宋体", "Times New Roman", size, bold)


def table(headers: list[str], rows: list[list[str]], label: str, widths: list[float],
          *, font_size: float = 10.5, first_col_center: bool = False) -> None:
    caption(label, keep_with_next=True)
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for index, header in enumerate(headers):
        cell = tbl.rows[0].cells[index]
        cell.width = Cm(widths[index])
        shade(cell, "DCE6F1")
        set_cell_text(cell, header, bold=True, size=font_size, align=WD_ALIGN_PARAGRAPH.CENTER)
    tr_pr = tbl.rows[0]._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))
    tr_pr.append(OxmlElement("w:cantSplit"))
    for row in rows:
        cells = tbl.add_row().cells
        for index, value in enumerate(row):
            cells[index].width = Cm(widths[index])
            align = WD_ALIGN_PARAGRAPH.CENTER if first_col_center and index == 0 else WD_ALIGN_PARAGRAPH.LEFT
            set_cell_text(cells[index], value, size=font_size, align=align)
        tbl.rows[-1]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    spacer = doc.add_paragraph()
    no_indent(spacer)
    spacer.paragraph_format.space_after = Pt(2)


def code(text: str, label: str | None = None) -> None:
    if label:
        caption(label, keep_with_next=True)
    paragraph = doc.add_paragraph()
    no_indent(paragraph)
    paragraph.paragraph_format.left_indent = Cm(0.4)
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.paragraph_format.line_spacing = 1.0
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F2F4F6")
    p_pr.append(shd)
    lines = text.strip("\n").splitlines()
    for index, line in enumerate(lines):
        if index:
            paragraph.add_run().add_break()
        run = paragraph.add_run(line)
        set_run_font(run, "宋体", "Consolas", 9.0)
    spacer = doc.add_paragraph()
    no_indent(spacer)
    spacer.paragraph_format.space_after = Pt(2)


def add_field(paragraph, instruction: str, placeholder: str = "1") -> None:
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run._r.append(fld_begin)
    run = paragraph.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    run._r.append(instr)
    run = paragraph.add_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run._r.append(fld_sep)
    run = paragraph.add_run(placeholder)
    set_run_font(run, "宋体", "Times New Roman", 9)
    run = paragraph.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_end)


def border_bottom(paragraph, color: str = "1F3A5F", size: str = "8") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


doc = Document()
doc.core_properties.title = "开源软件仓库演化与测试覆盖分析工具 RepoSift 的设计与实现"
doc.core_properties.author = "于继昊"
doc.core_properties.subject = "2026 年开源软件基础课程大作业"
doc.core_properties.keywords = "开源软件；软件仓库挖掘；提交历史；静态分析；测试覆盖率；缺陷修复"

normal = doc.styles["Normal"]
set_style_font(normal, "宋体", "Times New Roman", 12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)
normal.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
normal.paragraph_format.first_line_indent = Pt(24)

for level, size in ((1, 16), (2, 14), (3, 12)):
    style = doc.styles[f"Heading {level}"]
    set_style_font(style, "黑体", "Times New Roman", size, bold=True)
    style.paragraph_format.space_before = Pt(18 if level == 1 else 12 if level == 2 else 9)
    style.paragraph_format.space_after = Pt(10 if level == 1 else 6 if level == 2 else 4)
    style.paragraph_format.line_spacing = 1.25

doc.settings.element.append(OxmlElement("w:updateFields"))

section1 = doc.sections[0]
section1.page_width = Cm(21)
section1.page_height = Cm(29.7)
section1.top_margin = Cm(2.5)
section1.bottom_margin = Cm(2.5)
section1.left_margin = Cm(2.8)
section1.right_margin = Cm(2.6)
section1.header_distance = Cm(1.4)
section1.footer_distance = Cm(1.5)
v_align = OxmlElement("w:vAlign")
v_align.set(qn("w:val"), "center")
section1._sectPr.append(v_align)

# ----------------------------- 封面 -----------------------------
cover = doc.add_paragraph()
cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
no_indent(cover)
cover.paragraph_format.space_before = Pt(28)
run = cover.add_run("大连理工大学")
set_run_font(run, "黑体", "Times New Roman", 28, bold=True, color=NAVY)

para("2026 年开源软件基础课程大作业", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER,
     size=16, east="黑体", bold=True, space_before=10, space_after=22)
line = para("", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=28)
border_bottom(line)
para("开源软件仓库演化与测试覆盖分析工具", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER,
     size=24, east="黑体", bold=True, space_after=4, line_spacing=1.35)
para("RepoSift 的设计与实现", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER,
     size=24, east="黑体", bold=True, space_after=6, line_spacing=1.35)
para("——以 Python 库 requests 为例", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER,
     size=15, east="楷体", space_after=36)
for text in [
    "学生姓名：于继昊",
    "学　　号：20242081231",
    "学　　院：软件学院",
    "专　　业：水下智能机器人",
    "课程名称：开源软件基础",
    "指导教师：任志磊",
    "项目组：于继昊（单人，组长）",
    "完成日期：2026 年 12 月 30 日",
]:
    para(text, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=14,
         east="宋体", space_after=5, line_spacing=1.45)

section2 = doc.add_section(WD_SECTION.NEW_PAGE)
section2.page_width = Cm(21)
section2.page_height = Cm(29.7)
section2.top_margin = Cm(2.5)
section2.bottom_margin = Cm(2.5)
section2.left_margin = Cm(2.8)
section2.right_margin = Cm(2.6)
section2.header_distance = Cm(1.4)
section2.footer_distance = Cm(1.5)
section2.header.is_linked_to_previous = False
section2.footer.is_linked_to_previous = False

header = section2.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
no_indent(header)
run = header.add_run("2026 年开源软件基础课程大作业")
set_run_font(run, "宋体", "Times New Roman", 9, color=GRAY)

footer = section2.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
no_indent(footer)
run = footer.add_run("第 ")
set_run_font(run, "宋体", "Times New Roman", 9)
add_field(footer, "PAGE")
run = footer.add_run(" 页 / 共 ")
set_run_font(run, "宋体", "Times New Roman", 9)
add_field(footer, "SECTIONPAGES")
run = footer.add_run(" 页")
set_run_font(run, "宋体", "Times New Roman", 9)

pg_num = OxmlElement("w:pgNumType")
pg_num.set(qn("w:start"), "1")
section2._sectPr.append(pg_num)

# ----------------------------- 摘要 -----------------------------
h1("摘  要", center=True, page_break=False)
para(
    "开源软件已成为现代软件基础设施的重要组成部分。版本控制系统的提交历史、源代码的静态结构以及测试覆盖率"
    "分别记录了项目演化、代码复杂度和测试充分性，但这些数据通常分散在 Git、AST 工具和 coverage.py 等不同工具中，"
    "缺少一条面向课程实践、可复现的关联分析流水线。针对这一问题，本文设计并实现了面向 Python 仓库的分析工具 RepoSift。"
    "工具以 Git 命令行、Python 标准库 ast 和 coverage.py 生成的 JSON 报告为数据源，支持合并提交过滤、机器人账号识别、"
    "提交类型规则分类、重命名路径归并、文件级覆盖率关联、热点排序与结果可视化。",
    line_spacing=1.38,
)
para(
    f"在方法上，本文首先采用 Git 的对象与日志命令抽取提交、作者、时间和文件变更，使用 --name-status -M 识别重命名并"
    f"把历史路径归并到最新路径；其次以 Conventional Commit 前缀和一组按优先级执行的词汇规则划分提交类型；"
    f"再次用 ast 计算函数与文件级圈复杂度，并将 coverage.py 的 JSON 数据映射到仓库路径；最后以缺陷修复频度、"
    f"圈复杂度、提交频度和覆盖缺口构造加权热点得分，使用 Gini 系数、Shannon 熵、Spearman 相关、置换检验和偏相关"
    f"分析演化规律。",
    line_spacing=1.38,
)
para(
    f"以开源库 requests 截至 2026 年 12 月 26 日的快照为案例，本文分析了 {S['commit_count']} 条非合并提交，"
    f"其中 {S['human_commit_count']} 条来自非机器人账号，覆盖 {S['author_count']} 位作者、{S['active_months']} 个活跃月份；"
    f"共识别出 {S['fix_commit_count']} 条缺陷修复类提交，运行目标项目测试得到 88.8% 的行覆盖率。实验发现：缺陷修复提交"
    f"在少数核心文件上高度集中，修复触及次数排名前 10 的文件占全部修复触及的 {pct(S['fix_concentration']['top10_share'])}；"
    f"修复次数与提交频度（ρ={C['spearman_fix_changes']:.3f}）、圈复杂度（ρ={C['spearman_fix_complexity']:.3f}）显著正相关，"
    f"与覆盖率的负相关不显著（ρ={C['spearman_fix_coverage']:.3f}，p={pval(C['p_fix_coverage'])}）；控制提交频度后，"
    f"复杂度与修复次数的偏相关仍在 0.55 左右，而覆盖率与修复次数的偏相关减弱至 {C['partial_fix_coverage_given_changes']:.3f}。"
    f"这表明在该成熟项目中，覆盖率本身不足以替代对高频修改和复杂代码的关注。",
    line_spacing=1.38,
)
para(
    "本文的贡献在于：将 Git 历史、AST 复杂度与测试覆盖率组织成一条可复现的分析链路；实现了重命名归并、"
    "异常日期容错和覆盖率路径匹配等工程细节；给出了可解释的文件热点模型和一组面向 requests 的实证结果；"
    "并通过 52 个单元与集成测试验证了实现。本文也讨论了提交分类规则、单项目样本和横截面覆盖率等方面的局限，"
    "为后续引入缺陷诱导提交定位、分支覆盖、变异测试和契约检查提供了基础。",
    line_spacing=1.38,
)
kw = doc.add_paragraph()
no_indent(kw)
kw.paragraph_format.space_before = Pt(14)
run = kw.add_run("关键词：")
set_run_font(run, "宋体", "Times New Roman", 12, bold=True)
run = kw.add_run("开源软件；软件仓库挖掘；提交历史；静态分析；测试覆盖率；缺陷修复")
set_run_font(run, "宋体", "Times New Roman", 12)

# ----------------------------- Abstract -----------------------------
h1("Abstract", center=True, page_break=True)
abstract_paragraphs = [
    "Open-source software has become critical infrastructure for modern software systems. Commit histories, static source "
    "structure, and test coverage record complementary aspects of software evolution, complexity, and testing adequacy, "
    "yet they are usually produced and inspected by separate tools. This paper presents RepoSift, a reproducible analysis "
    "tool for Python repositories that links Git history, Python AST metrics, and coverage.py JSON reports.",
    "The tool mines commit metadata, author identities, changed paths, and line-level churn through Git command-line "
    "interfaces, detects renames with --name-status -M, and merges historical paths into their latest names. Commit messages "
    "are classified with Conventional Commit prefixes and prioritized lexical rules. The analyzer computes McCabe-style "
    "cyclomatic complexity with the standard ast module, joins line coverage to repository-relative paths, and ranks source "
    "files with a weighted percentile hotspot model. Gini coefficients, Shannon entropy, Spearman rank correlation, "
    "permutation tests, and partial correlations are used to summarize evolution and association.",
    f"The case study analyzes {S['commit_count']} non-merge commits of requests from 2011 to 2026, including "
    f"{S['human_commit_count']} non-bot commits from {S['author_count']} authors. The project tests reach 88.8% line coverage. "
    f"Defect-fixing commits are concentrated in a small set of files: the top ten files account for "
    f"{pct(S['fix_concentration']['top10_share'])} of fix touches. Fix frequency correlates positively with commit frequency "
    f"(ρ={C['spearman_fix_changes']:.3f}) and cyclomatic complexity (ρ={C['spearman_fix_complexity']:.3f}), while its "
    f"negative association with coverage is not statistically significant (ρ={C['spearman_fix_coverage']:.3f}, "
    f"p={pval(C['p_fix_coverage'])}). After controlling for commit frequency, complexity remains associated with fix "
    f"(partial ρ≈0.55) whereas the coverage association weakens to {C['partial_fix_coverage_given_changes']:.3f}.",
    "The results suggest that coverage, although necessary, is not a sufficient risk indicator in a mature project. The "
    "paper also discusses the limitations of message-based classification, single-project evidence, snapshot coverage, and "
    "correlational analysis, and outlines future work on defect-inducing commit identification, branch and mutation coverage, "
    "and contract-based checking.",
]
for text in abstract_paragraphs:
    para(text)
kw = doc.add_paragraph()
no_indent(kw)
kw.paragraph_format.space_before = Pt(14)
run = kw.add_run("Keywords: ")
set_run_font(run, "宋体", "Times New Roman", 12, bold=True)
run = kw.add_run("open-source software; repository mining; commit history; static analysis; test coverage; defect fixing")
set_run_font(run, "宋体", "Times New Roman", 12)

# ----------------------------- 目录 -----------------------------
toc_title = doc.add_paragraph()
toc_title.paragraph_format.page_break_before = True
toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
no_indent(toc_title)
toc_title.paragraph_format.space_after = Pt(18)
run = toc_title.add_run("目  录")
set_run_font(run, "黑体", "Times New Roman", 16, bold=True)
toc = doc.add_paragraph()
no_indent(toc)
run = toc.add_run()
fld_begin = OxmlElement("w:fldChar")
fld_begin.set(qn("w:fldCharType"), "begin")
run._r.append(fld_begin)
run = toc.add_run()
instr = OxmlElement("w:instrText")
instr.set(qn("xml:space"), "preserve")
instr.text = ' TOC \\o "1-3" \\h \\z \\u '
run._r.append(instr)
run = toc.add_run()
fld_sep = OxmlElement("w:fldChar")
fld_sep.set(qn("w:fldCharType"), "separate")
run._r.append(fld_sep)
run = toc.add_run("目录将在打开 Word 后自动更新。")
set_run_font(run, "宋体", "Times New Roman", 11, color=GRAY)
run = toc.add_run()
fld_end = OxmlElement("w:fldChar")
fld_end.set(qn("w:fldCharType"), "end")
run._r.append(fld_end)

# ----------------------------- 第1章 -----------------------------
h1("1  绪论", page_break=True)
h2("1.1  研究背景与意义")
para(
    "开源软件已经渗透到服务器、浏览器、移动终端和嵌入式系统的各个层面。与闭源软件不同，开源项目的源代码、问题讨论和"
    "版本历史通常公开可见，这为软件工程研究提供了把开发过程本身当作研究对象的条件[1]。Git 仓库中的每一次提交都记录了"
    "作者、时间、提交消息和变更路径；通过 analyze 这些信息，可以观察项目在数年尺度上的演化节奏、人员结构和质量风险[2][9]。"
)
para(
    "从工程实践看，维护者经常需要回答一些具体问题：哪些模块承担了最多的缺陷修复？这些模块是否同时具有较高的复杂度？"
    "测试覆盖率高的文件是否就不再需要重点关注？如果覆盖率与缺陷修复之间没有强关联，其原因是什么？回答这些问题，需要把"
    "版本历史、静态结构和动态测试结果放在同一张表中，而不是在三个工具之间手工拼接。"
)
para(
    "课程中讲授的 Git 命令、Python 标准库、coverage.py 与 pytest 恰好覆盖了这条链路的基础环节。Git 的 log、show、"
    "cat-file 等命令可以读取提交对象和树对象；Python 的 ast 模块可以在不执行代码的情况下分析语法结构；coverage.py 可以"
    "记录测试执行到的代码行；pytest 则负责组织和运行测试。本文希望把这些工具组合成一个小而完整的系统，以 requests 为"
    "案例说明“数据抽取—指标计算—统计解释”的可行路径。"
)
h2("1.2  研究问题")
para("本文围绕以下四个研究问题展开：")
bullet("RQ1：如何从 Git 仓库中稳定地抽取提交、作者、时间、文件路径和行级变更，并处理重命名、机器人账号和异常日期？")
bullet("RQ2：如何将提交消息划分为可解释的类型，并在此基础上度量缺陷修复活动在时间、作者和文件层面的分布？")
bullet("RQ3：如何把 AST 复杂度、coverage.py 覆盖率和 Git 历史关联到文件级数据，并判断哪些文件更值得优先关注？")
bullet("RQ4：在 requests 这样的成熟项目中，文件级缺陷修复次数与覆盖率、复杂度、提交频度之间存在怎样的关系？")
h2("1.3  主要工作")
para("本文的主要工作可以概括为以下四个方面：")
bullet("设计并实现 RepoSift。系统使用 Git 命令行、ast、coverage.py JSON、matplotlib 和 pytest，形成从历史挖掘到"
       "报告生成的完整流水线；代码按依赖关系拆分为 13 个模块，并提供命令行入口。")
bullet("实现面向演化分析的工程细节。系统用 --name-status -M 识别重命名，把 requests 从 requests/ 迁移到 src/requests/"
       "前后的历史合并；对异常时区（如 +518:00）、覆盖率绝对路径、缺失覆盖率和机器人账号做了显式处理。")
bullet("提出一个可解释的文件热点模型。模型对缺陷修复次数、圈复杂度、提交频度和覆盖缺口分别计算百分位，再按 "
       "40%、25%、20%、15% 的权重加权，输出 0—100 的热点得分，并保留各分量的贡献。")
bullet("完成 requests 的实证分析与工具验证。分析 2011—2026 年的 4889 条非合并提交，报告活动、人员、类型、"
       "缺陷修复、复杂度与覆盖率的关系；用 52 个单元与集成测试验证工具，并运行目标项目测试获得覆盖率数据。")
h2("1.4  论文结构")
para(
    "全文共八章。第 1 章介绍背景、研究问题和主要工作；第 2 章介绍 Git、提交分类、AST、覆盖率和统计方法，并梳理相关研究；"
    "第 3 章给出需求分析；第 4 章说明系统架构、数据模型和关键算法；第 5 章介绍实现细节；第 6 章报告 requests 上的实验"
    "结果并讨论威胁；第 7 章给出测试方案和结果；第 8 章总结全文并展望后续工作。"
)

# ----------------------------- 第2章 -----------------------------
h1("2  相关技术与研究现状")
h2("2.1  Git 对象模型与历史挖掘")
para(
    "Git 把一次提交表示为 commit 对象，其中保存 tree 对象的哈希、父提交、作者、提交者和提交消息。tree 对象再指向"
    "若干 blob 和子树；文件内容的变化体现为 tree 与 blob 的变化。这样的对象模型使得“查看某次提交改了什么”和"
    "“查看某行代码何时被修改”都可以从对象数据库中重建[12]。课程中练习的 git log、git cat-file 和 git show，"
    "正是读取这些对象的不同入口。"
)
para(
    "对于仓库级分析，git log 的两个选项尤其重要：--name-status 给出每次提交的文件状态（A、M、D、R 等），-M 启用"
    "重命名检测；--numstat 给出每个文件增加和删除的行数。本文同时使用这两类输出：路径用于文件级归并，行增删用于"
    "描述“变更规模”。需要注意，Git 的重命名检测基于内容相似度，不是严格的历史跟踪；当文件被大规模修改或目录整体"
    "移动时，需要额外处理路径别名。"
)
h2("2.2  提交消息与变更类型")
para(
    "提交消息是开发者留下的半结构化说明。Conventional Commits 约定使用"
    "“type(scope): description”的形式，其中 type 可以是 feat、fix、docs、test、refactor 等[15]。这种格式便于自动分类，"
    "但在历史悠久的项目中，许多提交并不遵循约定，或者只使用“Fix typo”这样的短句。Mockus 和 Votta 的研究表明，"
    "即使是非结构化的提交记录，也可以用来识别修正性、适应性、完善性等变更意图[2]。"
)
para(
    "经验研究表明，简单规则在缺少标注数据时具有可解释、低成本的优势，但会受措辞和语言习惯影响。本文因此不追求"
    "“完美分类”，而是明确规则优先级、把分类结果作为可审计的操作性定义，并在结论中讨论其对统计结果的影响。"
)
h2("2.3  基于 AST 的静态分析")
para(
    "Python 标准库 ast 可以把源代码解析为抽象语法树，节点类型包括 FunctionDef、If、For、While、Try、BoolOp 等[13]。"
    "与正则表达式相比，AST 能识别真正的控制结构，避免把字符串或注释中的关键字当成代码。圈复杂度是衡量分支复杂度的"
    "经典指标：函数的基础复杂度为 1，每遇到一个判定点加 1；判定点通常包括 if、for、while、except、布尔运算、"
    "条件表达式和推导式中的条件[4]。"
)
para(
    "本文采用 McCabe 风格的圈复杂度，把决定分支的属性记为 D，则函数复杂度为 M = 1 + D。实现时需要处理嵌套函数："
    "外层函数的复杂度不应把内层函数的判定点重复计算，内层函数应作为独立条目列出。对于文件级指标，本文先计算模块级"
    "判定点，再累加各函数的判定点，得到文件总复杂度，并同时记录函数数量、嵌套函数数量和最大函数复杂度。"
)
h2("2.4  动态覆盖与覆盖率工具")
para(
    "coverage.py 是 Python 生态中常用的覆盖率工具，它通过解释器的跟踪钩子记录执行到的行、分支和函数，并支持 JSON、"
    "XML、HTML 等报告格式[14]。行覆盖率回答的是“测试执行了哪些语句”，并不直接回答“测试是否发现了缺陷”。"
    "Inozemtseva 和 Holmes 对多个 Java 项目的实验表明，覆盖率与测试套件有效性之间只有中等偏弱的相关性，"
    "覆盖率高并不必然意味着测试质量高[8]。"
)
para(
    "本文使用 coverage.py 的 JSON 报告作为动态数据源。JSON 中每个文件包含 summary、executed_lines、missing_lines "
    "等字段；summary.percent_covered 是行覆盖百分比，num_statements 和 covered_lines 可用于汇总。由于覆盖率数据是"
    "在某个固定快照上采集的，它只能说明该快照的测试充分性，不能代表整个历史。"
)
h2("2.5  统计指标与关联分析")
para(
    "为了描述作者集中度，本文使用 Gini 系数。把 n 位作者的提交数按升序记为 x_1, ..., x_n，则 Gini 系数可以写为："
)
formula("G = (2·Σ i·x_i − (n+1)·Σx_i) / (n·Σx_i)，其中 i = 1, …, n。")
para(
    "Gini 系数越接近 1，表示提交越集中在少数作者手中。为兼顾“参与人数”和“实际贡献分布”，本文还使用提交分布的"
    "Shannon 熵 H = −Σ p_i log₂ p_i 以及有效贡献者数 exp(H)。这两个指标比单纯的作者人数更能反映实际参与度。"
)
para(
    "对于文件级关联，本文使用 Spearman 秩相关，因为它对单调非线性关系和异常值更稳健。若两变量的秩分别为 R_i 和 S_i，"
    "则 Spearman 系数为两组秩的 Pearson 相关；当没有并列秩时也可写成："
)
formula("ρ = 1 − 6Σd_i² / (n(n²−1))。")
para(
    "由于文件级样本量只有 19，本文使用置换检验计算 p 值：固定一个变量的秩，反复打乱另一个变量的秩，统计绝对值不小于"
    "观测值的置换比例。为了区分“复杂度本身”与“文件被修改得多”这两种解释，本文还计算控制提交频度后的偏秩相关："
)
formula("ρ_XY·Z = (ρ_XY − ρ_XZ·ρ_YZ) / √((1−ρ_XZ²)(1−ρ_YZ²))。")
para(
    "偏相关不是因果推断，但它可以提示：当控制活动量后，复杂度与修复次数的关联是否仍然存在。本文同时报告原始相关和"
    "偏相关，避免仅凭单一系数过度解释。"
)
h2("2.6  相关研究")
para(
    "软件仓库挖掘（MSR）关注如何从版本历史、问题跟踪和邮件列表中提取可解释的证据。Mockus 等对 Apache 和 Mozilla 的"
    "长期研究展示了提交历史在开发者协作和过程改进方面的价值[1]；Mockus 和 Votta 则把提交消息用于变更意图分类[2]。"
    "这些工作说明，提交历史不仅可以回答问题“改了哪里”，也可以回答“为什么改”。"
)
para(
    "缺陷预测研究长期关注变更规模、代码复杂度与缺陷之间的关系。Nagappan 和 Ball 发现相对代码 churn 与缺陷密度相关[3]；"
    "Hassan 提出用变更复杂度预测缺陷，强调“变化的复杂性”比静态代码属性更能解释故障[4]；Giger 等比较了细粒度源码变化和"
    "代码 churn 对缺陷预测的影响[7]。Kamei 等的工作进一步把缺陷预测推进到提交粒度，形成了 just-in-time 缺陷预测的"
    "研究路线[6]。这些研究为本文使用提交频度、文件修复次数和复杂度提供了依据。"
)
para(
    "在可视化与工具方面，Commit Guru 把提交级别的风险预测做成了可交互系统[9]；GHTorrent 和“GitHub 数据挖掘的承诺与"
    "陷阱”则讨论了大规模 GitHub 数据采集的机遇与偏差[10][11]。这些工作提醒我们：只用公开的提交元数据会遗漏问题报告、"
    "评审意见和开发者意图，数据覆盖范围本身就是外部效度的一部分。"
)
para(
    "与上述工作相比，本文并不提出新的预测模型，而是把课程中可获得的工具组合成一个轻量、可审计、可复现的分析流程，"
    "重点解决数据对齐和解释问题。本文的实证结果与“覆盖率不是缺陷的充分预测因子”的既有认识一致[8]，并补充了"
    "在成熟项目上控制提交频度后的偏相关观察。"
)
# ----------------------------- 第3章 -----------------------------
h1("3  需求分析")
h2("3.1  目标用户与使用场景")
para(
    "RepoSift 的目标用户包括三类：一是开源项目的维护者，他们希望快速找到需要优先补充测试或进行代码评审的文件；"
    "二是软件工程研究者，他们需要对某个项目做可复现的纵向观察；三是课程学习者，他们希望把 Git、AST 和覆盖率工具"
    "串成可操作的实验。典型场景是：给定一个本地 Git 仓库和一个 coverage.py JSON 报告，选择时间范围，运行一条命令，"
    "得到可读的 Markdown 报告、机器可读的 CSV/JSON 以及若干图表。"
)
h2("3.2  功能需求")
para("根据上述场景，系统需要满足以下功能需求：")
table(
    ["编号", "功能", "说明"],
    [
        ["FR-1", "仓库输入", "接收任意 Git 工作树路径，解析仓库根目录、HEAD 和远程信息。"],
        ["FR-2", "历史抽取", "读取提交元数据、作者、时间、提交消息、变更路径和可选的行增删。"],
        ["FR-3", "历史过滤", "支持按起止日期过滤，支持排除合并提交和机器人账号。"],
        ["FR-4", "提交分类", "按约定式前缀和词汇规则把提交划为新功能、缺陷修复、文档、测试、重构等类型。"],
        ["FR-5", "静态分析", "扫描 Python 文件，计算文件/函数级圈复杂度、函数数、类数和代码行。"],
        ["FR-6", "覆盖率关联", "读取 coverage.py JSON，按仓库相对路径关联源码文件。"],
        ["FR-7", "指标与热点", "计算时间、作者、文件、修复集中度、Gini、熵、相关性和热点得分。"],
        ["FR-8", "报告输出", "输出 CSV、JSON、Markdown 和 PNG 图表，支持命令行调用。"],
    ],
    "表 3-1  功能需求",
    [1.3, 3.0, 11.0],
)
h2("3.3  非功能需求")
table(
    ["类别", "要求"],
    [
        ["可复现", "固定数据快照、依赖版本和命令；分析结果应能由脚本重新生成。"],
        ["可解释", "分类规则、权重、百分位和统计检验过程应公开，避免黑箱。"],
        ["稳健性", "遇到无仓库、解析失败、缺失覆盖率、异常日期时给出明确错误或降级结果。"],
        ["性能", "在普通笔记本上分析五千条左右提交应在一分钟内完成（本实验约 2 秒）。"],
        ["可移植", "不依赖特定操作系统；Git、Python 标准库和纯 Python 依赖即可运行。"],
        ["可测试", "核心模块应有单元测试；命令行应有集成测试。"],
        ["安全性", "不执行目标仓库代码；Git 调用使用参数列表而非 shell 拼接。"],
    ],
    "表 3-2  非功能需求",
    [2.6, 12.7],
)
h2("3.4  数据需求")
para(
    "系统读取三类输入：Git 仓库本身、覆盖数据库（可选）和命令行参数。内部需要保存四类数据：提交（Commit）、"
    "文件变更（FileChange）、Python 文件与函数（FileInfo、FunctionInfo）以及覆盖率记录（CoverageInfo）。"
    "输出数据包括 commits.csv、files.csv、functions.csv、monthly.csv、yearly.csv、authors.csv、hotspots.csv 和 summary.json。"
)
para(
    "提交数据的时间使用 ISO 8601 格式；文件路径统一为仓库相对路径并使用正斜杠；作者按显示名聚合，同时保留邮箱；"
    "修复次数按“不同提交”去重；文件级修复次数表示“触达该文件的修复类提交数”，不表示缺陷一定位于该文件。"
)
h2("3.5  约束与假设")
para(
    "本文的分析受以下约束：第一，只使用本地仓库和显示在提交消息中的信息，不调用 GitHub Issues API，也不读取评审记录；"
    "第二，缺陷修复类是提交消息驱动的操作性标签，不是人工确认的缺陷；第三，覆盖率是快照覆盖率，不是历史每个版本的覆盖率；"
    "第四，合并提交默认被排除；第五，机器人账号通过启发式识别，可能遗漏或误判。"
)
para(
    "这些约束决定了本文的结论边界：它适合描述“提交历史中的修复活动”，不适合直接等同于“真实缺陷数量”；它可以支持"
    "探索性关联，但不能单独证明因果关系。"
)
h2("3.6  可行性分析")
para(
    "技术可行性方面，Git、ast、coverage.py、pytest 和 matplotlib 都是成熟的开源工具，不需要自研解析器或图形界面。"
    "数据可行性方面，requests 是公开的 Python 项目，历史完整、测试充分，适合作为课程案例。时间可行性方面，"
    "本文在单人、有限课时的条件下实现了可运行的命令行工具和测试。伦理与合规方面，只使用公开数据，不修改目标仓库，"
    "也不把分析结果用于对开发者的负面评价。"
)
# ----------------------------- 第4章 -----------------------------
h1("4  系统设计")
h2("4.1  设计目标")
para(
    "RepoSift 的设计遵循四条原则：一是“一条命令复现”，输入仓库和输出目录即可得到完整结果；二是“证据可追溯”，"
    "每个指标都能追溯到提交、文件或函数；三是“模块边界清晰”，Git、AST、覆盖率和统计各自独立，便于替换；"
    "四是“对真实仓库稳健”，显式处理重命名、异常日期、路径不一致和缺失数据。"
)
h2("4.2  总体架构")
para(
    "系统分为入口层、流水线层、采集层、计算层和输出层，如图 4-1 所示。入口层负责解析命令行参数；流水线层负责"
    "日期过滤、任务编排和错误处理；采集层并行地读取 Git、AST 和覆盖率三类数据；计算层完成提交分类、路径归并、"
    "指标统计、热点排序和相关性检验；输出层写出 CSV、JSON、Markdown 和图表。"
)
figure(DOC_FIG / "architecture.png", "图 4-1  RepoSift 系统架构", 15.6)
para(
    "这样的分层使每类数据源只负责自己的解析工作，计算层只依赖数据模型而不依赖具体工具。例如，若后续要把 ast 替换为"
    "libcst，或在覆盖率之外增加分支覆盖，只需新增或替换采集模块，热点模型和报告层可以保持不变。"
)
h2("4.3  模块划分")
table(
    ["模块", "主要职责", "关键输出"],
    [
        ["models.py", "定义提交、文件、函数、覆盖率等数据结构", "数据对象"],
        ["gitlog.py", "调用 Git，解析元数据、路径、行增删和重命名", "Commit 列表"],
        ["classify.py", "约定式前缀与词汇规则分类、issue 引用、机器人识别", "kind、is_fix"],
        ["astscan.py", "遍历 Python 文件，计算复杂度、函数表和文件角色", "FileInfo/FunctionInfo"],
        ["coverage_io.py", "读取 coverage.py JSON，归一化路径", "CoverageInfo"],
        ["stats.py", "Gini、熵、秩相关、置换检验和偏相关", "统计量"],
        ["metrics.py", "时间、作者、文件、热点、覆盖率关联", "summary 字典"],
        ["report.py", "导出 CSV/JSON，生成 Markdown 报告", "文件与报告"],
        ["charts.py", "生成 7 幅统计图和热点图", "PNG 图表"],
        ["pipeline.py / cli.py", "编排流程、参数解析、退出码和错误提示", "命令行输出"],
    ],
    "表 4-1  主要模块及职责",
    [3.0, 8.6, 4.0],
    font_size=9.8,
)
h2("4.4  数据流与数据模型")
para(
    "系统的数据流如图 4-2 所示：先固定仓库快照，再读取 Git 历史；同时扫描源码和覆盖率；随后按路径把三类数据连接"
    "起来；最后计算指标并写出报告。Git 历史、AST 和覆盖率之间唯一稳定的连接键是“仓库相对路径”，因此路径归一化"
    "是整个流程的关键。"
)
figure(DOC_FIG / "workflow.png", "图 4-2  RepoSift 分析流程", 15.6)
table(
    ["对象", "核心字段", "用途"],
    [
        ["Commit", "sha、author、date、subject、body、changes、kind、is_fix", "提交级统计与分类"],
        ["FileChange", "path、status、old_path、insertions、deletions", "文件级归并与行增删"],
        ["FileInfo", "path、role、loc、classes、functions、cyclomatic", "静态结构"],
        ["FunctionInfo", "path、qualname、lineno、complexity、nested", "函数级复杂度"],
        ["CoverageInfo", "path、percent、executed、missing", "覆盖率关联"],
    ],
    "表 4-2  核心数据对象",
    [2.4, 9.5, 3.7],
    font_size=9.8,
)
h2("4.5  关键算法")
h3("4.5.1  Git 历史抽取与重命名归并")
para(
    "Git 历史分两遍读取：第一遍使用 %x1e 作为提交记录分隔符、%x1f 作为字段分隔符，读取 sha、作者、邮箱、时间和"
    "提交消息；第二遍使用 --name-status -M 读取每次提交修改的路径。两遍结果按 sha 连接。使用 ASCII 控制字符而不是"
    "逗号或换行作为分隔符，可以避免提交消息中的换行破坏解析。"
)
para(
    "重命名处理分两步。第一步，在所有 Rename 记录中建立“旧路径 → 新路径”的别名表；第二步，在处理每个文件变更时沿"
    "别名表反复查找，直到得到最新路径。例如，requests 在 2023 年把 requests/ 整体迁移到 src/requests/，如果不做归并，"
    "同一个 models.py 会被拆成两段历史，热点排名会被明显稀释。"
)
h3("4.5.2  提交分类")
para(
    "分类器先匹配 Conventional Commit 的 type(scope): description 形式；若不存在前缀，则按优先级依次检查 revert、"
    "发布标记、测试、文档、CI、修复、构建、性能、重构、风格、修复、新功能、维护等规则。测试、文档和风格规则放在"
    "“修复”之前，是为了避免“Fix test”“Fix typo”“Update README”被误归为产品缺陷修复。"
)
para(
    "规则分类的优先级本身就是一种设计选择：它把“修复测试”“修复拼写”这类提交视为测试或风格，而不是产品缺陷修复。"
    "这一定义适合本文的研究问题，但不应被理解为唯一正确的分类。所有规则、优先级和页面上的示例都保存在 classify.py 中，"
    "便于复核。"
)
h3("4.5.3  圈复杂度")
para(
    "实现中用一个 NodeVisitor 统计判定点，同时跳过嵌套函数和 lambda，从而让每个函数独立计算复杂度。判定点包括 if、"
    "for、async for、while、except、assert、布尔运算中的额外操作数、推导式中的 for/if、match 的 case 以及条件表达式。"
    "文件级复杂度由模块级判定点和各函数复杂度求和得到。"
)
h3("4.5.4  覆盖率路径归一化")
para(
    "coverage.py 可能在仓库根目录、源码目录或其他工作目录下被调用，JSON 中的路径可能是绝对路径、相对路径或带"
    "盘符的 Windows 路径。系统先尝试把绝对路径相对于仓库根目录求相对路径；若失败，再在已知的 Python 文件集合中做"
    "最长后缀匹配。匹配结果统一为正斜杠形式的仓库相对路径。"
)
h3("4.5.5  文件热点模型")
para(
    "热点得分不使用绝对量纲，而是使用百分位：对缺陷修复次数、圈复杂度、提交频度和覆盖缺口分别计算 0—100 的百分位，"
    "再按表 4-3 的权重加权。这样可以让量纲不同的指标放在一起比较，并让得分对极端值不敏感。"
)
table(
    ["分量", "权重", "解释"],
    [
        ["缺陷修复次数", "40%", "历史上被修复类提交触及的频度，是最直接的风险信号。"],
        ["圈复杂度", "25%", "静态分支复杂度，反映理解与修改的潜在成本。"],
        ["提交频度", "20%", "文件被修改的频繁程度，活跃文件更容易引入回归。"],
        ["覆盖缺口", "15%", "1 减去行覆盖率，反映该快照上测试未覆盖的比例。"],
    ],
    "表 4-3  热点模型权重",
    [3.0, 1.7, 10.6],
)
para(
    "缺少覆盖率的文件在“覆盖缺口”分量上取 0，而不是取最大值。这是一个保守假设：未知不等于高风险。权重保存在"
    "summary.json 中，使用者可以替换为自己的策略。"
)
h3("4.5.6  相关性与偏相关")
para(
    "系统对源码文件计算四组 Spearman 相关：修复次数—覆盖率、复杂度—覆盖率、修复次数—复杂度、修复次数—提交频度。"
    "每组都用 5000 次置换计算双侧 p 值。为了控制提交频度，系统进一步计算修复次数与复杂度、修复次数与覆盖率的两组"
    "偏相关，并用同样的置换方式得到 p 值。"
)
h2("4.6  错误处理与安全性")
para(
    "系统把 Git 失败、解析失败和目标文件缺失视为可诊断的错误，而不是静默忽略。Git 调用使用参数列表，不经过 shell，"
    "避免提交消息或路径中的特殊字符被解释为命令；子进程设置 GIT_TERMINAL_PROMPT=0，避免在无交互环境中阻塞。"
    "AST 解析失败会记录 parse_error，而不是中止整个仓库的分析；覆盖率缺失时报告会跳过相关分析；malformed 时区"
    "（历史提交中偶尔出现）会退化为无时区时间戳，并在统一为 UTC 后参与排序。"
)
para(
    "工具只读取目标仓库，不修改源码、不执行目标项目代码（覆盖率由外部测试命令产生）。这一约束降低了分析过程本身"
    "引入风险的可能，也使结果更容易复核。"
)
h2("4.7  可扩展性")
para(
    "模块边界允许三种扩展：一是增加语言支持，只需新增类似 astscan 的扫描器；二是增加指标，只需在 metrics 中增加"
    "特征并在热点模型中加入分量；三是增加输出，只需实现新的报告器。分类器也预留了规则表，可替换为基于标注数据的"
    "机器学习模型。"
)
h2("4.8  本章小结")
para("本章给出了系统的分层架构、模块划分、数据模型和关键算法。下一章将说明这些设计如何落地为代码。")

# ----------------------------- 第5章 -----------------------------
h1("5  系统实现")
h2("5.1  开发与运行环境")
table(
    ["项目", "版本 / 配置"],
    [
        ["操作系统", "Windows 11（64 位）"],
        ["Python", "3.12"],
        ["Git", "2.53.0"],
        ["coverage.py", "7.18.1"],
        ["pytest", "7.4.4"],
        ["matplotlib / numpy", "3.11.2 / 2.5.4（图表环境）"],
        ["目标项目", "requests 2.34.2，HEAD c184a0aa"],
        ["数据快照", "2026-12-26（GitHub 提交历史）"],
    ],
    "表 5-1  实验与开发环境",
    [4.4, 9.8],
)
h2("5.2  代码组织")
para(
    "项目采用 src 布局，核心代码位于 src/reposift/，共有 13 个 Python 模块、约 2644 行（含注释和空行）。"
    "tests/ 下有 7 个测试文件、约 658 行，共 52 个测试；scripts/ 存放数据获取、图表生成、架构图和论文构建脚本；"
    "data/requests/ 保存案例数据与自动报告；docs/ 保存论文和图表。"
)
table(
    ["文件", "内容"],
    [
        ["commits.csv", "每条提交的时间、作者、类型、修复标记、issue 引用和变更规模。"],
        ["files.csv", "每个路径的提交数、修复次数、AST 指标、覆盖率和热点分量。"],
        ["functions.csv", "每个函数的路径、限定名、起止行和圈复杂度。"],
        ["summary.json", "完整分析载荷，包含时间序列、作者表、文件表、相关性和权重。"],
        ["report.md", "可读的 Markdown 分析报告。"],
        ["figures/*.png", "年度、月度、作者、洛伦兹曲线、类型、热点和覆盖率散点图。"],
    ],
    "表 5-2  主要输出文件",
    [3.2, 11.1],
    font_size=9.8,
)
h2("5.3  关键模块实现")
h3("5.3.1  Git 历史读取")
para(
    "gitlog.py 用两个 git log 调用分别读取元数据和路径。元数据调用的格式串为："
)
code(
    """git log --format=%x1e%H%x1f%an%x1f%ae%x1f%aI%x1f%s%x1f%b
git log --name-status -M --format=%x1e%H
git log --numstat -M --format=%x1e%H""",
    "代码 5-1  Git 历史抽取的核心命令",
)
para(
    "解析时先按 %x1e 切分提交记录，再按 %x1f 切分字段。提交消息中的换行被保留在 body 中；name-status 输出中的"
    "R 记录同时保存 old_path 和 path。日期使用 %aI，遇到非法偏移时退化为去掉时区的墙钟时间，再统一为 UTC，"
    "以保证排序稳定。"
)
h3("5.3.2  提交分类")
para(
    "classify.py 把规则组织为有序列表，避免大量嵌套 if。核心逻辑如下："
)
code(
    """subject = commit.subject.strip()
kind, _ = parse_conventional(subject)
if kind is None:
    for kind, pattern in RULES:
        if pattern.search(subject):
            break
    else:
        kind = "other"
commit.kind = kind
commit.is_fix = (kind == "fix")""",
    "代码 5-2  提交分类的优先级结构",
)
para(
    "RULES 中测试、文档、风格、CI、发布等规则位于修复规则之前；修复规则既匹配固定词，也匹配“fix”“crash”“regression”"
    "等词。issue/PR 引用从主题和正文中用正则表达式提取并去重；机器人账号通过名字或邮箱中的 [bot]、dependabot、"
    "pre-commit-ci 等特征识别。"
)
h3("5.3.3  AST 复杂度")
para(
    "astscan.py 的 NodeVisitor 对判定点计数，并在遇到嵌套函数时停止，从而避免重复统计。核心实现可以简化为："
)
code(
    """class Complexity(ast.NodeVisitor):
    def __init__(self):
        self.score = 1

    def visit_If(self, node):
        self.score += 1
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        return  # 嵌套函数单独分析

    def visit_AsyncFunctionDef(self, node):
        return""",
    "代码 5-3  圈复杂度访问器节选",
)
para(
    "实际实现还为 For、While、ExceptHandler、BoolOp、comprehension、Match 和 Assert 增加了计数规则；"
    "文件级指标由 FileInfo 保存，函数级指标由 FunctionInfo 列表保存，并按复杂度降序输出。"
)
h3("5.3.4  覆盖率读取")
para(
    "coverage_io.py 读取 coverage.py 的 JSON。路径处理是可靠性的关键：先尝试直接相对化，再进行最长后缀匹配。"
    "核心片段如下："
)
code(
    """relative = Path(raw_path).resolve().relative_to(repo_root).as_posix()
if known_paths and relative not in known_paths:
    relative = suffix_match(raw_path, known_paths)
""",
    "代码 5-4  覆盖率路径归一化",
)
para(
    "覆盖率记录以 percent、executed、missing 三个字段写入内部模型；若覆盖率报告没有某个源码文件，则该文件的"
    "coverage_pct 为 None，热点模型将其覆盖缺口按 0 处理。"
)
h3("5.3.5  文件热点与统计")
para(
    "metrics.py 先按文件路径聚合提交、作者和行增删，再把 AST 和覆盖率 join 进来。热点得分的核心可以写成："
)
code(
    """score = (0.40 * pct_rank(fix_count)
         + 0.25 * pct_rank(cyclomatic)
         + 0.20 * pct_rank(commit_count)
         + 0.15 * pct_rank(coverage_gap)) / 1.0""",
    "代码 5-5  文件热点得分",
)
para(
    "统计模块完全使用标准库实现，不依赖 scipy：Gini、熵、秩、Pearson、Spearman、置换检验和偏相关都在 stats.py 中。"
    "这样既减少了依赖，也便于在课程环境中复现计算过程。"
)
h3("5.3.6  报告与可视化")
para(
    "report.py 用 Markdown 输出报告，同时写 CSV 与 JSON；charts.py 使用 matplotlib 绘制 7 幅图。图中使用中文字体"
    "Microsoft YaHei，并在没有中文字体的环境中回退到 SimHei 或 DejaVu Sans。报告中的每个数字都来自同一份 summary.json，"
    "避免手工复制带来的不一致。"
)
h2("5.4  命令行接口")
para(
    "命令行入口提供 analyze 和 version 两个子命令。典型用法如下："
)
code(
    """reposift analyze --repo <本地 requests 仓库> \\
  --out data/requests \\
  --coverage data/requests/coverage.json \\
  --top 20""",
    "代码 5-6  命令行调用示例",
)
para(
    "命令执行后会打印提交数、作者数和修复数，并在输出目录下生成表 5-2 所列文件。若仓库路径非法、Git 调用失败或"
    "覆盖率 JSON 无法解析，程序返回非零退出码并把原因写到标准错误。"
)
h2("5.5  实现难点与处理")
para(
    "实现过程中遇到的主要问题有四个。第一，目录整体迁移导致的重命名没有被默认的 name-status 捕获，需要显式加 -M，"
    "并在计算层维护别名表。第二，历史提交中存在 +518:00 这样的非法时区偏移，直接使用 fromisoformat 会失败，"
    "本文先用墙钟时间解析、再统一为 UTC。第三，覆盖率 JSON 中的路径可能来自另一台机器，必须做绝对路径相对化和"
    "后缀匹配。第四，图表中的中文、负号和字体在不同 matplotlib 版本上表现不同，本文显式设置字体和 axes.unicode_minus。"
)
h2("5.6  本章小结")
para("本章介绍了实现环境、代码组织、关键模块和命令行接口。下一章将报告在 requests 上的实验结果。")

# ----------------------------- 第6章 -----------------------------
h1("6  实验与结果分析")
h2("6.1  案例选择与数据采集")
para(
    "requests 是一个被广泛使用的 Python HTTP 库，历史长、测试完善、贡献者众多，适合作为演化分析的案例。本文固定"
    "官方仓库 psf/requests 在 2026-12-26 的提交 c184a0aa（版本 2.34.2）作为快照；实际拉取时通过 Gitee 镜像获取"
    "历史，再用 GitHub 远端补全到最后一次提交，因此分析对象与官方仓库一致。分析时排除合并提交和机器人账号，"
    "保留重命名关系，使用 coverage.py 在快照上采集测试覆盖率。"
)
para(
    "目标项目测试的原始输出为：632 项通过、1 项失败、3 项跳过、1 项 xpassed，失败项与本地证书路径配置有关，"
    "不影响覆盖率 JSON 的生成。覆盖率汇总为 2106/2372 条语句，行覆盖率为 88.8%。表 6-1 汇总了数据快照的基本信息。"
)
table(
    ["指标", "值"],
    [
        ["观察窗口", "2011-02-13 至 2026-12-26（5795 天）"],
        ["版本 / 快照", "requests 2.34.2 / c184a0aa"],
        ["非合并提交", str(S["commit_count"])],
        ["非机器人提交", str(S["human_commit_count"])],
        ["机器人提交", str(S["bot_commit_count"])],
        ["作者数", str(S["author_count"])],
        ["活跃月份", str(S["active_months"])],
        ["提交类型", f"新功能 {S['kind_counts']['feat']}；缺陷修复 {S['kind_counts']['fix']}；文档 {S['kind_counts']['docs']}；测试 {S['kind_counts']['test']}"],
        ["Python 文件 / 函数", "37 / 711"],
        ["行覆盖率", "88.8%（2106/2372 条语句）"],
        ["目标项目测试", "632 passed, 1 failed, 3 skipped, 1 xpassed"],
    ],
    "表 6-1  requests 数据快照概况",
    [4.0, 10.2],
    font_size=9.8,
)
h2("6.2  提交活动")
para(
    f"图 6-1 给出 2011—2026 年的年度提交量和缺陷修复占比。项目在 2011—2012 年处于快速扩张期，分别有 1106 和 915 条"
    f"提交；此后整体下降，2017 年出现一次回升（499 条），2020 年以后大多数年份的提交量低于 80 条，2026 年截至"
    f"12 月 26 日为 76 条。图 6-2 的最近 60 个月视图显示，2025 年活动较低，2026 年又有一轮上升；2026 年的数据并不完整，"
    f"不能直接与完整年份比较。"
)
figure(FIG / "yearly_activity.png", "图 6-1  年度提交量与缺陷修复占比", 15.2)
figure(FIG / "monthly_activity.png", "图 6-2  最近 60 个月的提交活动", 15.2)
table(
    ["年份", "提交数", "修复数", "修复占比", "作者数"],
    [
        [str(row["year"]), str(row["commits"]), str(row["fixes"]), pct(row["fix_ratio"]), str(row["authors"])]
        for row in S["by_year"][-8:]
    ],
    "表 6-2  近八年提交活动",
    [2.4, 2.6, 2.4, 3.0, 2.6],
    font_size=9.8,
    first_col_center=True,
)
para(
    "提交量的下降并不必然意味着项目衰退。对于成熟的基础库，接口稳定、发布节奏放慢、维护集中在少量修复和安全更新上，"
    "都可能导致提交数减少。图 6-1 中缺陷修复占比在不同年份波动较大，说明“提交量”和“修复活动”不是同一个维度；"
    "只看总提交数会掩盖质量活动的结构变化。"
)
h2("6.3  贡献者结构")
para(
    f"项目共有 {S['author_count']} 位作者，但贡献高度集中。图 6-3 和表 6-3 显示，Kenneth Reitz 一人贡献了 2209 条"
    f"提交，占非机器人提交的 {pct(S['top1_author_share'])}；前 5 位作者合计占 {pct(S['top5_author_share'])}。"
    f"作者提交分布的 Gini 系数为 {S['gini_author']:.3f}，有效贡献者数为 {S['effective_contributors']:.1f}，"
    f"远低于作者总数。图 6-4 的洛伦兹曲线也呈现出明显的弯曲。"
)
figure(FIG / "authors.png", "图 6-3  贡献者提交量 Top 10", 14.2)
figure(FIG / "lorenz.png", "图 6-4  贡献集中度的洛伦兹曲线", 11.4)
table(
    ["贡献者", "提交数", "占比", "修复数", "修复占比"],
    [
        [row["author"], str(row["commits"]), pct(row["share"]), str(row["fixes"]), pct(row["fix_ratio"])]
        for row in S["top_authors"][:8]
    ],
    "表 6-3  贡献者提交量前 8 名",
    [5.0, 2.2, 2.2, 2.2, 2.4],
    font_size=9.5,
)
para(
    "这种分布对项目治理有直接影响：少数核心作者掌握了大量上下文，新维护者需要较长的学习周期；如果核心作者在一段时间内"
    "缺席，评审和发布可能受到影响。另一方面，Gini 系数高并不等于项目不健康，早期创始人对代码库的影响往往在长期内难以"
    "完全消除。本文的指标只能描述“提交集中在少数人”，不能单独判断治理质量。"
)
h2("6.4  提交类型与缺陷修复")
para(
    f"按本文规则，非机器人提交中缺陷修复 {S['kind_counts']['fix']} 条（{pct(S['fix_ratio'])}），文档 {S['kind_counts']['docs']} 条，"
    f"测试 {S['kind_counts']['test']} 条，维护 {S['kind_counts']['chore']} 条，其他 {S['kind_counts']['other']} 条。"
    f"图 6-5 展示了完整分布。{S['issue_ref_commit_count']} 条提交引用了 issue/PR 编号，涉及 {S['unique_issue_refs']} 个"
    f"不同的编号，占非机器人提交的 {pct(S['issue_ref_ratio'])}。"
)
figure(FIG / "commit_kinds.png", "图 6-5  提交类型分布", 14.6)
para(
    "“其他”类别占比较高，主要来自早期不规范提交消息、发布版本号和简短的状态说明。这说明规则分类更适合做可比的"
    "纵向/横向统计，而不适合作为逐条人工标注的替代。测试、文档和风格类提交在本文规则中先于修复类被匹配，"
    "因此“修复测试”“修复拼写”不会被计为产品缺陷修复；这一选择会降低修复数量，但提高了修复类别的语义纯度。"
)
h2("6.5  文件级修复分布")
para(
    f"按修复类提交触及的文件统计，修复活动集中在核心模块和测试文件上。表 6-4 列出前 10 个文件：models.py 被 136 条"
    f"修复类提交触及，sessions.py 为 68 条，utils.py 为 57 条；tests/test_requests.py 也有 77 条，说明修复通常伴随"
    f"测试更新。前 10 个文件占全部修复触及的 {pct(S['fix_concentration']['top10_share'])}，有修复记录的文件共"
    f"{S['fix_concentration']['files_with_fixes']} 个，修复分布的 Gini 系数为 {S['fix_concentration']['gini_fix']:.3f}。"
)
table(
    ["文件", "修复触及", "提交数", "角色"],
    [
        [row["path"], str(row["fix_count"]), str(row["commit_count"]), row["role"]]
        for row in S["top_files"][:10]
    ],
    "表 6-4  修复触及次数前 10 的文件",
    [7.0, 2.2, 2.2, 2.0],
    font_size=9.5,
)
para(
    "需要强调，这里的“修复触及”是“某条修复类提交修改了该文件”，并不表示缺陷就在该文件中，也不表示该文件包含相同"
    "数量的缺陷。测试、文档和 AUTHORS 等文件也会被修复类提交触及，因此适合作为“维护活动”的线索，而不是缺陷定位的"
    "直接证据。"
)
h2("6.6  圈复杂度")
para(
    f"静态扫描共发现 37 个 Python 文件、711 个函数。源码文件 models.py 的总圈复杂度为 154，utils.py 为 162，"
    f"sessions.py 为 93，是复杂度最高的三个文件。表 6-5 列出复杂度最高的函数：RequestEncodingMixin._encode_files（21）、"
    f"HTTPAdapter.send（20）、HTTPDigestAuth.build_digest_header（19）等，均位于请求构造、发送和认证路径。"
)
table(
    ["文件", "函数", "圈复杂度"],
    [
        [row["path"], row["qualname"], str(row["complexity"])]
        for row in S["top_functions"][:8]
    ],
    "表 6-5  圈复杂度最高的函数",
    [6.4, 5.6, 2.2],
    font_size=9.5,
)
para(
    "复杂度与修复次数的关联在第 6.8 节中进一步量化。这里先给出一个直观解释：请求构造、重定向、认证和文件编码都包含"
    "大量边界条件；分支越多，测试需要覆盖的组合越多，修改时需要保持的既有行为也越多。"
)
h2("6.7  覆盖率与修复活动的关系")
para(
    f"覆盖率的有效样本是 19 个源码文件。图 6-6 以覆盖率为横轴、修复次数为纵轴，气泡大小表示圈复杂度；"
    f"表 6-6 列出相关与偏相关结果。修复次数与提交频度的 Spearman 系数为 {C['spearman_fix_changes']:.3f}，"
    f"与圈复杂度为 {C['spearman_fix_complexity']:.3f}，均在 0.001 水平上显著；与覆盖率为 {C['spearman_fix_coverage']:.3f}，"
    f"p={pval(C['p_fix_coverage'])}，方向为负但不显著。复杂度与覆盖率的相关系数为 {C['spearman_complexity_coverage']:.3f}，"
    f"p={pval(C['p_complexity_coverage'])}。"
)
figure(FIG / "coverage_vs_fix.png", "图 6-6  测试覆盖率与缺陷修复次数", 14.6)
table(
    ["变量对", "原始 ρ", "p 值", "控制提交频度后的偏相关", "偏相关 p 值"],
    [
        ["修复次数 — 覆盖率", f"{C['spearman_fix_coverage']:.3f}", pval(C['p_fix_coverage']), f"{C['partial_fix_coverage_given_changes']:.3f}", pval(C['partial_p_fix_coverage_given_changes'])],
        ["修复次数 — 复杂度", f"{C['spearman_fix_complexity']:.3f}", pval(C['p_fix_complexity']), f"{C['partial_fix_complexity_given_changes']:.3f}", pval(C['partial_p_fix_complexity_given_changes'])],
        ["修复次数 — 提交频度", f"{C['spearman_fix_changes']:.3f}", pval(C['p_fix_changes']), "—", "—"],
        ["复杂度 — 覆盖率", f"{C['spearman_complexity_coverage']:.3f}", pval(C['p_complexity_coverage']), "—", "—"],
    ],
    "表 6-6  文件级相关性与偏相关（n=19）",
    [4.7, 2.1, 1.8, 4.0, 2.2],
    font_size=9.3,
    first_col_center=True,
)
para(
    "这些结果有两种可能的解释。第一，覆盖率与修复次数的负相关主要受文件活跃程度影响：覆盖率低的文件往往也是访问路径"
    "较特殊的文件（例如 __init__.py、help.py、certs.py），其修复次数并不高；控制提交频度后，覆盖率的解释力进一步下降。"
    "第二，复杂度与修复次数的关联在控制提交频度后仍然存在，说明“代码分支多”本身可能与更高的修改/回归概率有关，"
    "但这仍可能受到文件规模、功能和评审强度等未观测因素的影响。"
)
para(
    "覆盖率最低的文件依次是 __init__.py（59.4%）、help.py（65.6%）、certs.py（66.7%）、cookies.py（79.3%）和 api.py"
    "（86.4%）。其中 __init__.py 的修复次数较高，提示“低覆盖率 + 高修复触及”值得进一步检查；但该文件多为导入和"
    "重新导出语句，行覆盖率的分母和测试执行路径有其特殊性，不能简单与业务逻辑文件比较。"
)
h2("6.8  文件热点排序")
para(
    f"综合四个分量后，图 6-7 和表 6-7 给出前 10 个源码文件。models.py、utils.py、sessions.py 稳居前三，得分分别为"
    f"{S['hotspots'][0]['hotspot_score']:.1f}、{S['hotspots'][1]['hotspot_score']:.1f}、{S['hotspots'][2]['hotspot_score']:.1f}；"
    f"__init__.py 因覆盖缺口较大排到第 {next(i+1 for i, row in enumerate(S['hotspots']) if row['path'].endswith('__init__.py'))} 位；"
    f"api.py 的复杂度极低，但修复次数较高，排名第 {next(i+1 for i, row in enumerate(S['hotspots']) if row['path'].endswith('api.py'))} 位。"
)
figure(FIG / "hotspots.png", "图 6-7  源码文件热点得分构成", 15.0)
table(
    ["文件", "热点得分", "修复触及", "圈复杂度", "覆盖率"],
    [
        [row["path"], f"{row['hotspot_score']:.1f}", str(row["fix_count"]), str(row["cyclomatic"]), pct(row["coverage_pct"] / 100)]
        for row in S["hotspots"][:10]
    ],
    "表 6-7  源码文件热点得分前 10 名",
    [6.8, 2.2, 2.2, 2.2, 2.2],
    font_size=9.5,
)
para(
    "热点模型的价值不在于给出“正确答案”，而在于把不同来源的证据放在同一量纲下，帮助维护者决定先看哪里。"
    "例如，api.py 的圈复杂度只有 2，但 13 次修复触及和 86.4% 的覆盖率说明其风险主要来自接口使用方式而不是分支复杂度；"
    "cookies.py 的复杂度较高且覆盖率只有 79.3%，则适合作为补充测试的候选。"
)
h2("6.9  讨论与效度威胁")
para(
    "内部效度方面，提交分类依赖规则，规则可能把功能、修复和重构混淆；“修复类提交”也只是消息层面的标签，"
    "不等于缺陷的真实数量。用 --name-status -M 做重命名检测会在文件内容变化较大时漏检；覆盖率是快照数据，"
    "不能代表历史版本的测试充分性；文件级修复次数统计的是“修复提交触达文件”，不是缺陷定位。上述因素都会引入"
    "测量误差。"
)
para(
    "外部效度方面，本文只分析了一个成熟项目。requests 的架构、维护模式和测试风格不具备普遍代表性；结论不应直接"
    "外推到其他语言、其他规模或早期项目。结论效度方面，相关分析不能建立因果，控制提交频度也只能排除一个混杂因素；"
    "文件规模、评审强度、开发者经验和问题报告质量等都可能同时影响覆盖率和修复频率。"
)
para(
    "尽管有这些限制，本文的结论与已有研究并不矛盾：覆盖率不是测试有效性的充分条件[8]，变更频度和复杂度是更"
    "直接的演化信号[3][4][7]。在工程上，更合理的做法是把覆盖率与变更历史、复杂度、评审记录和问题报告组合起来，"
    "而不是用单一指标做质量结论。"
)
h2("6.10  本章小结")
para(
    "本章报告了 requests 案例的活动、贡献者、提交类型、文件修复分布、复杂度、覆盖率和热点排序。结果表明，"
    "修复活动高度集中，复杂度与修复次数在控制提交频度后仍有关联，而覆盖率的解释力有限。下一章将说明工具测试。"
)

# ----------------------------- 第7章 -----------------------------
h1("7  系统测试")
h2("7.1  测试策略")
para(
    "测试分为四层：单元测试验证分类、统计、复杂度和路径处理等纯逻辑；集成测试在临时 Git 仓库上跑通历史读取、"
    "重命名归并和报告生成；命令行测试验证版本与 analyze 子命令的退出码和输出；数据验证则对照原始数据检查指标是否"
    "自洽。测试使用 pytest，运行在 Python 3.12 上。"
)
h2("7.2  单元与集成测试")
table(
    ["测试文件", "数量", "覆盖内容"],
    [
        ["test_classify.py", "24", "Conventional 前缀、词汇规则、issue 引用、机器人识别和类型计数。"],
        ["test_gitlog.py", "4", "提交元数据、路径、行增删、重命名、日期过滤和仓库元信息。"],
        ["test_astscan.py", "6", "圈复杂度、嵌套函数、类方法、解析错误和文件角色。"],
        ["test_coverage_io.py", "1", "绝对/相对/跨机器路径的覆盖率映射。"],
        ["test_metrics.py", "5", "时间聚合、机器人过滤、重命名合并、热点和覆盖率相关。"],
        ["test_stats.py", "9", "Gini、熵、秩、Spearman、置换和偏相关。"],
        ["test_pipeline.py", "3", "端到端流水线、输出文件和命令行入口。"],
        ["合计", "52", "—"],
    ],
    "表 7-1  RepoSift 测试组成",
    [4.2, 1.4, 8.7],
    font_size=9.5,
    first_col_center=True,
)
para(
    "测试中有几个针对真实问题的用例：Git 测试使用临时仓库构造 add、fix、rename 三个提交链，验证重命名后的历史"
    "被合并到新路径；统计测试用并列秩验证平均秩处理；覆盖率测试用三种路径形式验证最长后缀匹配；命令行测试验证"
    "错误返回码。"
)
h2("7.3  测试覆盖率")
table(
    ["模块", "语句数", "覆盖率"],
    [
        ["classify.py", "72", "97%"],
        ["metrics.py", "201", "97%"],
        ["report.py", "79", "97%"],
        ["models.py", "63", "92%"],
        ["gitlog.py", "136", "92%"],
        ["coverage_io.py", "42", "90%"],
        ["stats.py", "155", "88%"],
        ["astscan.py", "143", "87%"],
        ["pipeline.py", "31", "77%"],
        ["cli.py", "32", "100%"],
        ["核心逻辑合计", "957", "92.2%"],
    ],
    "表 7-2  RepoSift 核心模块覆盖率",
    [4.8, 2.4, 2.2],
    font_size=9.5,
    first_col_center=True,
)
para(
    "核心逻辑（不含 charts.py 和 __main__.py）的语句覆盖率为 92.2%，全部模块合计为 78%。图表模块没有纳入单元测试，"
    "但已在实验环境中实际生成 7 幅图并逐幅检查；星型入口 __main__.py 由命令行测试间接覆盖。测试数量为 52，全部通过。"
)
h2("7.4  目标项目测试")
para(
    "为了获得动态覆盖率，本文在 requests 快照上运行其测试套件：coverage run --source=src/requests -m pytest tests。"
    "结果为 632 passed、1 failed、3 skipped、1 xpassed，行覆盖率为 88.8%。失败项与本地证书文件路径有关，"
    "属于环境配置问题；该失败被如实记录在 data/requests/pytest_output.txt 中。"
)
para(
    "对工具本身而言，目标项目的测试还提供了一个端到端验证：coverage.py 生成的 JSON 能被正确读取并映射到 19 个"
    "源码文件，覆盖率、复杂度、提交频度和修复次数能够在同一张表中对齐。"
)
h2("7.5  测试结论")
para(
    "从测试覆盖和实际运行看，RepoSift 的核心模块具备较好的可验证性：分类、统计、复杂度和路径处理均有针对性测试，"
    "集成测试覆盖了从 Git 仓库到报告输出的完整路径，命令行接口能够正确处理正常与异常输入。目标项目的 632 项"
    "通过测试也证明该工具可以在真实仓库上运行。"
)
para(
    "需要指出的是，测试只能证明“实现符合预期”，不能证明“分析口径一定正确”。例如，分类规则的语义选择、热点权重"
    "的主观性、覆盖率快照的代表性，无法通过单元测试消除，只能在论文中明确说明并进行敏感性讨论。"
)
# ----------------------------- 第8章 -----------------------------
h1("8  总结与展望")
h2("8.1  结论")
para(
    "本文围绕“开源软件仓库演化与测试覆盖如何关联”这一问题，设计并实现了 RepoSift。系统把 Git 历史、Python AST、"
    "coverage.py 报告和统计检验组织成一条可复现的流水线，解决了重命名归并、异常日期、覆盖率路径匹配、机器人过滤"
    "和热点排序等工程问题。"
)
para(
    "在 requests 案例上，本文得到三个主要结论。第一，项目的提交活动具有明显的阶段性，贡献高度集中在少数作者和"
    "少数核心文件上；第二，缺陷修复触及次数与提交频度、圈复杂度的关联较强，与覆盖率的负相关不显著；第三，控制"
    "提交频度后，复杂度与修复次数的偏相关仍然存在，而覆盖率与修复次数的偏相关进一步减弱。这说明在成熟项目中，"
    "覆盖率更适合作为“测试执行范围”的度量，而不是单独的风险评分。"
)
h2("8.2  局限")
para(
    "本文的局限主要有五点：一是只分析了一个项目，外部效度有限；二是缺陷修复类别来自提交消息规则，未经过大规模"
    "人工标注，存在误分类；三是覆盖率是快照数据，未按版本回溯；四是文件级修复次数是共同变更计数，不是缺陷定位；"
    "五是未接入 issue、PR 评审和缺陷严重程度，也没有做因果识别。"
)
h2("8.3  未来工作")
para(
    "后续可以从四个方向扩展。第一，引入 SZZ 等缺陷诱导提交定位算法，把“修复提交”进一步归因到具体代码变更；"
    "第二，增加分支覆盖、变异测试和测试断言强度等指标，减少“行覆盖高但断言弱”的偏差；第三，接入 GitHub Issues、"
    "PR 评审和 CI 结果，形成更完整的质量画像；第四，把分类器从规则升级为规则与机器学习结合，并用人工标注集做"
    "校准。"
)
# ----------------------------- 致谢 -----------------------------
h1("致  谢")
para(
    "感谢任志磊老师在课程中对 Git、Python 分析工具、coverage.py、pytest 等内容的讲解。课程中的命令和案例为本文的"
    "选题与实现提供了直接启发。感谢课程助教在作业安排和提交要求上的说明。"
)
para(
    "感谢 requests 项目的维护者和贡献者，他们的公开提交历史与测试套件使本文的案例分析成为可能。也感谢所有在"
    "开源社区中分享工具、文档和问题记录的人。"
)
para("本文由作者独立完成；文中的分析、实现和文字责任由作者承担。")

# ----------------------------- 参考文献 -----------------------------
h1("参考文献")
references = [
    "Mockus A, Fielding R T, Herbsleb J D. Two case studies of open source software development: Apache and Mozilla[J]. ACM Transactions on Software Engineering and Methodology, 2002, 11(3): 309-346.",
    "Mockus A, Votta L G. Identifying reasons for software changes using historic databases[C]//Proceedings of the 2000 International Conference on Software Maintenance (ICSM). 2000: 120-130.",
    "Nagappan N, Ball T. Use of relative code churn measures to predict system defect density[C]//Proceedings of the 27th International Conference on Software Engineering (ICSE). 2005: 284-292.",
    "Hassan A E. Predicting faults using the complexity of code changes[C]//Proceedings of the 31st International Conference on Software Engineering (ICSE). 2009: 78-88.",
    "D'Ambros M, Lanza M, Robbes R. An extensive comparison of bug prediction approaches[C]//Proceedings of the 7th IEEE Working Conference on Mining Software Repositories (MSR). 2010: 31-41.",
    "Kamei Y, Shihab E, Adams B, et al. A large-scale empirical study of just-in-time defect prediction[C]//Proceedings of the 9th Joint Meeting on Foundations of Software Engineering (ESEC/FSE). 2013: 481-491.",
    "Giger E, Pinzger M, Gall H C. Comparing fine-grained source code changes and code churn for bug prediction[C]//Proceedings of the 8th Working Conference on Mining Software Repositories (MSR). 2011: 83-92.",
    "Inozemtseva L, Holmes R. Coverage is not strongly correlated with test suite effectiveness[C]//Proceedings of the 36th International Conference on Software Engineering (ICSE). 2014: 435-445.",
    "Rosen C, Grawi B, Shihab E. Commit Guru: analytics and risk prediction of software commits[C]//Proceedings of the 10th Joint Meeting on Foundations of Software Engineering (ESEC/FSE). 2015: 966-969.",
    "Kalliamvakou E, Gousios G, Blincoe K, et al. The promises and perils of mining GitHub[C]//Proceedings of the 11th Working Conference on Mining Software Repositories (MSR). 2014: 92-101.",
    "Gousios G, Pinzger M. GHTorrent: Github's data from a firehose[C]//Proceedings of the 9th IEEE Working Conference on Mining Software Repositories (MSR). 2012: 12-21.",
    "Git. git-log documentation[EB/OL]. https://git-scm.com/docs/git-log, 2026-12-30.",
    "Python Software Foundation. ast — Abstract Syntax Trees[EB/OL]. https://docs.python.org/3/library/ast.html, 2026-12-30.",
    "Batchelder N. Coverage.py documentation[EB/OL]. https://coverage.readthedocs.io/, 2026-12-30.",
    "Conventional Commits. Conventional Commits 1.0.0[EB/OL]. https://www.conventionalcommits.org/, 2026-12-30.",
    "Requests. Requests documentation[EB/OL]. https://requests.readthedocs.io/, 2026-12-30.",
    "Matplotlib Development Team. Matplotlib documentation[EB/OL]. https://matplotlib.org/, 2026-12-30.",
    "pytest. pytest documentation[EB/OL]. https://docs.pytest.org/, 2026-12-30.",
]
for index, reference in enumerate(references, 1):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(0.74)
    paragraph.paragraph_format.first_line_indent = Cm(-0.74)
    paragraph.paragraph_format.line_spacing = 1.2
    paragraph.paragraph_format.space_after = Pt(3)
    run = paragraph.add_run(f"[{index}]  {reference}")
    set_run_font(run, "宋体", "Times New Roman", 10.5)

# ----------------------------- 附录A -----------------------------
h1("附录 A  复现步骤")
para("A.1  安装与自检：")
code(
    """python -m venv .venv
.venv\\Scripts\\activate
pip install -e ".[test]"
pytest
reposift version""",
)
para("A.2  获取目标仓库并采集覆盖率（以 GitHub 为主，网络受限时可使用镜像）：")
code(
    """git clone https://github.com/psf/requests.git
cd requests
python -m venv .venv
.venv\\Scripts\\activate
pip install -e ".[socks]"
pip install pytest coverage pytest-httpbin httpbin trustme pytest-mock
coverage run --source=src/requests -m pytest tests -q
coverage json -o ../coverage.json""",
)
para("A.3  运行分析：")
code(
    """reposift analyze --repo <requests-path> \\
  --out data/requests \\
  --coverage data/requests/coverage.json \\
  --top 20""",
)
para(
    "本文数据对应 requests 提交 c184a0aa，版本 2.34.2。由于网络环境不同，拉取仓库和安装依赖可能需要使用国内镜像；"
    "分析阶段只读取本地仓库，不需要联网。"
)
# ----------------------------- 附录B -----------------------------
h1("附录 B  数据字段说明")
table(
    ["文件 / 字段", "含义"],
    [
        ["commits.sha", "提交的完整 SHA-1。"],
        ["commits.date", "提交时间，ISO 8601 格式，统一为 UTC。"],
        ["commits.kind", "提交类型，取值为 feat、fix、docs、test、refactor、perf、style、build、ci、chore、revert、other。"],
        ["commits.is_fix", "是否为修复类提交（kind = fix）。"],
        ["commits.issue_refs", "提交消息中引用的 issue/PR 编号，以分号分隔。"],
        ["files.fix_count", "修复类提交触及该文件的次数。"],
        ["files.cyclomatic", "文件级圈复杂度。"],
        ["files.coverage_pct", "该文件在快照上的行覆盖率。"],
        ["files.hotspot_score", "由四个百分位特征加权得到的 0—100 分。"],
        ["functions.complexity", "函数级圈复杂度。"],
        ["summary.json", "完整分析结果，包含所有表、权重和统计检验。"],
    ],
    "表 B-1  主要数据字段",
    [5.0, 9.4],
    font_size=9.5,
)

doc.save(OUT)
print(OUT)
