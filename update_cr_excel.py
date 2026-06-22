# -*- coding: utf-8 -*-
"""根据 cr参考.pdf 格式，更新 Safety_Plan_Confirmation_Checklist.xlsx:
  + 新增封面 Sheet
  + 新增评审信息 Sheet (评审对象 / 评审人员 / 评审结论)
  + 新增评审问题清单 Sheet
  - 删除 使用说明 Guide Sheet
  * 另存为 Confirmation Revicew Report_Safety Plan_ISOPAS_8800.xlsx
"""
import sys, io, shutil
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from openpyxl import load_workbook
from openpyxl.styles import (Font, PatternFill, Alignment, Border, Side,
                              GradientFill)
from openpyxl.utils import get_column_letter

DESKTOP = Path(r"C:\Users\ASUS\Desktop")
SRC  = DESKTOP / "Safety_Plan_Confirmation_Checklist.xlsx"
DEST = DESKTOP / "Confirmation Revicew Report_Safety Plan_ISOPAS_8800.xlsx"

# ── 样式常量 ──────────────────────────────────────────────────────────────────
BLUE_DARK   = "0921B7"
BLUE_MID    = "1E3A8A"
BLUE_LIGHT  = "DBEAFE"
GREY_LIGHT  = "F3F4F6"
WHITE       = "FFFFFF"
THIN = Side(style="thin",   color="AAAAAA")
MED  = Side(style="medium", color=BLUE_DARK)
BORDER_ALL  = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BORDER_MED  = Border(left=MED,  right=MED,  top=MED,  bottom=MED)

def hdr_fill(hex_color):
    return PatternFill("solid", fgColor=hex_color)

def hdr_font(size=10, bold=True, color=WHITE):
    return Font(bold=bold, size=size, color=color, name="Calibri")

def cell_font(size=10, bold=False, color="111111"):
    return Font(bold=bold, size=size, color=color, name="Calibri")

def align(h="left", v="center", wrap=True):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)

def set_cell(ws, row, col, value, font=None, fill=None, alignment=None, border=None):
    c = ws.cell(row=row, column=col, value=value)
    if font:      c.font      = font
    if fill:      c.fill      = fill
    if alignment: c.alignment = alignment
    if border:    c.border    = border
    return c

def merge_and_set(ws, r1, c1, r2, c2, value, font=None, fill=None, alignment=None, border=None):
    ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    c = ws.cell(row=r1, column=c1, value=value)
    if font:      c.font      = font
    if fill:      c.fill      = fill
    if alignment: c.alignment = alignment
    if border:    c.border    = border
    return c

def apply_border_range(ws, r1, c1, r2, c2):
    for r in range(r1, r2+1):
        for c in range(c1, c2+1):
            ws.cell(r, c).border = BORDER_ALL

# ── Sheet 1: 封面 ─────────────────────────────────────────────────────────────
def build_cover(wb):
    ws = wb.create_sheet("封面 Cover", 0)
    ws.sheet_view.showGridLines = False

    # 列宽
    for col, w in enumerate([3,18,22,18,22,18,3], 1):
        ws.column_dimensions[get_column_letter(col)].width = w

    # 顶部色块
    for r in range(1, 5):
        for c in range(1, 8):
            ws.cell(r, c).fill = hdr_fill(BLUE_DARK)
    ws.row_dimensions[1].height = 8
    ws.row_dimensions[2].height = 45
    ws.row_dimensions[3].height = 22
    ws.row_dimensions[4].height = 8

    # 主标题 中文
    merge_and_set(ws, 2, 2, 2, 6,
        "认可评审报告",
        font=Font(bold=True, size=24, color=WHITE, name="Calibri"),
        fill=hdr_fill(BLUE_DARK),
        alignment=align("center","center"))
    # 主标题 英文
    merge_and_set(ws, 3, 2, 3, 6,
        "Confirmation Review Report",
        font=Font(bold=False, size=13, color="B0C4DE", name="Calibri"),
        fill=hdr_fill(BLUE_DARK),
        alignment=align("center","center"))

    # 副标题：文档类型
    ws.row_dimensions[5].height = 10
    ws.row_dimensions[6].height = 28
    merge_and_set(ws, 6, 2, 6, 6,
        "评审对象文档类型 / Review Document Type:",
        font=hdr_font(10, False, "555555"),
        alignment=align("left","center"))
    ws.row_dimensions[7].height = 32
    merge_and_set(ws, 7, 2, 7, 6,
        "Safety Plan",
        font=Font(bold=True, size=18, color=BLUE_DARK, name="Calibri"),
        alignment=align("left","center"))
    ws.row_dimensions[8].height = 14
    merge_and_set(ws, 8, 2, 8, 6,
        "ISO/PAS 8800:2024 AI Safety Management",
        font=Font(bold=False, size=10, color="777777", name="Calibri"),
        alignment=align("left","center"))

    # 分割线
    ws.row_dimensions[9].height = 6
    for c in range(2, 7):
        ws.cell(9, c).fill = hdr_fill(BLUE_DARK)

    # 信息表格
    rows_info = [
        (10, 12, "项目名称\nProject Name:", ""),
        (13, 15, "文档编号\nDocument ID:", ""),
        (16, 18, "被评审文档版本\nReviewed Doc Version:", ""),
        (19, 21, "评审日期\nReview Date:", ""),
        (22, 24, "评审编号\nReview ID:", ""),
        (25, 27, "评审轮次\nReview Round:", ""),
    ]
    for (r_start, r_end, label, _) in rows_info:
        for r in range(r_start, r_end+1):
            ws.row_dimensions[r].height = 10 if r != r_start else 14
        ws.row_dimensions[r_start].height = 18
        ws.row_dimensions[r_end].height = 18
        # 标签列
        merge_and_set(ws, r_start, 2, r_end, 3,
            label,
            font=hdr_font(9, True, WHITE),
            fill=hdr_fill(BLUE_MID),
            alignment=align("right","center"))
        # 值列
        merge_and_set(ws, r_start, 4, r_end, 6,
            "",
            font=cell_font(10),
            fill=hdr_fill(GREY_LIGHT),
            alignment=align("left","center"))

    apply_border_range(ws, 10, 2, 27, 6)

    # 底部
    ws.row_dimensions[28].height = 6
    for c in range(1, 8):
        ws.cell(28, c).fill = hdr_fill(BLUE_DARK)
    ws.row_dimensions[29].height = 14
    merge_and_set(ws, 29, 2, 29, 6,
        "依据标准: ISO/PAS 8800:2024 | ISO 26262-2:2018 | ASPICE 4.0",
        font=Font(size=8, color="888888", name="Calibri"),
        alignment=align("center","center"))

# ── Sheet 2: 评审信息 ──────────────────────────────────────────────────────────
def build_review_info(wb):
    ws = wb.create_sheet("评审信息 Review Info", 1)
    ws.sheet_view.showGridLines = False
    for col, w in enumerate([3,14,20,20,16,14,14,14,3], 1):
        ws.column_dimensions[get_column_letter(col)].width = w

    row = 1
    def next_rows(n=1):
        nonlocal row
        start = row; row += n; return start

    def section_title(title_cn, title_en, r):
        ws.row_dimensions[r].height = 26
        merge_and_set(ws, r, 2, r, 8,
            f"{title_cn}  /  {title_en}",
            font=hdr_font(11, True, WHITE),
            fill=hdr_fill(BLUE_DARK),
            alignment=align("left","center"))
        ws.cell(r, 2).border = BORDER_MED

    # 空白行
    next_rows(1)

    # ── 评审对象 ────────────────────────────────────────────────────────────────
    section_title("评审对象", "Review Object", next_rows(1))
    # 表头
    r = next_rows(1); ws.row_dimensions[r].height = 22
    for c1, c2, txt in [(2,4,"文档名称 / Doc Name"),(5,5,"文档版本 / Version"),
                        (6,6,"文档日期 / Date"),(7,8,"备注 / Remarks")]:
        ws.merge_cells(start_row=r,start_column=c1,end_row=r,end_column=c2)
        ws.cell(r,c1).value=txt; ws.cell(r,c1).font=hdr_font(9,True,WHITE)
        ws.cell(r,c1).fill=hdr_fill(BLUE_MID); ws.cell(r,c1).alignment=align("center")

    for _ in range(4):
        r = next_rows(1); ws.row_dimensions[r].height = 20
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=8)
        for c in range(2,9):
            ws.cell(r,c).fill = hdr_fill(GREY_LIGHT); ws.cell(r,c).border = BORDER_ALL
            ws.cell(r,c).alignment = align("left","center"); ws.cell(r,c).font = cell_font()
    apply_border_range(ws, row-5, 2, row-1, 8)
    next_rows(1)

    # ── 评审人员信息 ──────────────────────────────────────────────────────────
    section_title("评审人员信息", "Reviewer Information", next_rows(1))
    r = next_rows(1); ws.row_dimensions[r].height = 22
    hdrs = [("角色 / Role",2,3),("部门/姓名\nDept/Name",4,5),
            ("准备时长(h)\nPrep Hours",6,6),("参与会议时长(h)\nMeeting Hours",7,7),
            ("签字\nSignature",8,8)]
    for txt,c1,c2 in hdrs:
        ws.merge_cells(start_row=r,start_column=c1,end_row=r,end_column=c2)
        ws.cell(r,c1).value=txt; ws.cell(r,c1).font=hdr_font(9,True,WHITE)
        ws.cell(r,c1).fill=hdr_fill(BLUE_MID); ws.cell(r,c1).alignment=align("center")

    roles = [("主评估员 / Lead Reviewer","","","",""),
             ("副评估员 / Co-Reviewer","","","",""),
             ("作者 / Author","","","",""),
             ("参与者 1 / Participant 1","","","",""),
             ("参与者 2 / Participant 2","","","","")]
    for role,*vals in roles:
        r = next_rows(1); ws.row_dimensions[r].height = 22
        ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=3)
        ws.cell(r,2).value=role; ws.cell(r,2).font=cell_font(9,True,BLUE_DARK)
        ws.cell(r,2).fill=hdr_fill(BLUE_LIGHT); ws.cell(r,2).alignment=align("left")
        ws.merge_cells(start_row=r,start_column=4,end_row=r,end_column=5)
        for idx,(c1,c2) in enumerate([(4,5),(6,6),(7,7),(8,8)]):
            ws.merge_cells(start_row=r,start_column=c1,end_row=r,end_column=c2)
            ws.cell(r,c1).fill=hdr_fill(GREY_LIGHT); ws.cell(r,c1).border=BORDER_ALL
            ws.cell(r,c1).alignment=align("center")
        for c in range(2,9): ws.cell(r,c).border=BORDER_ALL
    next_rows(1)

    # ── 评审结论 ──────────────────────────────────────────────────────────────
    section_title("评审结论", "Conclusion of Review", next_rows(1))
    r = next_rows(1); ws.row_dimensions[r].height = 22
    for c,txt in [(2,"评审结论 / Review Conclusion"),(5,"结果 / Result"),(6,"签字确认 / Signature")]:
        ws.cell(r,c).value=txt; ws.cell(r,c).font=hdr_font(9,True,WHITE)
        ws.cell(r,c).fill=hdr_fill(BLUE_MID); ws.cell(r,c).alignment=align("center")
    ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=4)
    ws.merge_cells(start_row=r,start_column=6,end_row=r,end_column=8)
    ws.cell(r,6).value="签字确认 / Signature"; ws.cell(r,6).fill=hdr_fill(BLUE_MID)
    ws.cell(r,6).font=hdr_font(9,True,WHITE); ws.cell(r,6).alignment=align("center")

    conclusion_opts = [
        "通过 (Passed) — 所有关键检查项均符合，无重大问题",
        "有条件通过 (Conditionally Passed) — 存在待跟踪改善项，ASIL C/D 项目需在 SOP 前关闭",
        "重新评审 (Re-review Required) — 存在关键不符合项，整改后需重新评审",
    ]
    for opt in conclusion_opts:
        r = next_rows(1); ws.row_dimensions[r].height = 24
        ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=4)
        ws.cell(r,2).value=opt; ws.cell(r,2).font=cell_font(9)
        ws.cell(r,2).fill=hdr_fill(GREY_LIGHT); ws.cell(r,2).alignment=align("left")
        ws.cell(r,5).fill=hdr_fill(WHITE); ws.cell(r,5).alignment=align("center")
        ws.cell(r,5).value="☐"; ws.cell(r,5).font=cell_font(12,True)
        ws.merge_cells(start_row=r,start_column=6,end_row=r,end_column=8)
        ws.cell(r,6).fill=hdr_fill(GREY_LIGHT)
        for c in range(2,9): ws.cell(r,c).border=BORDER_ALL

    # 评审意见
    next_rows(1)
    r = next_rows(1); ws.row_dimensions[r].height = 18
    ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=8)
    ws.cell(r,2).value="综合评审意见 / Overall Review Comments:"; ws.cell(r,2).font=hdr_font(9,True,WHITE)
    ws.cell(r,2).fill=hdr_fill(BLUE_MID); ws.cell(r,2).alignment=align("left")
    for i in range(3):
        r = next_rows(1); ws.row_dimensions[r].height = 22
        ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=8)
        ws.cell(r,2).fill=hdr_fill(GREY_LIGHT); ws.cell(r,2).border=BORDER_ALL

# ── Sheet 5: 评审问题清单 ──────────────────────────────────────────────────────
def build_issue_list(wb):
    ws = wb.create_sheet("评审问题清单 Issue List")
    ws.sheet_view.showGridLines = False

    col_widths = [3, 8, 8, 28, 12, 12, 22, 12, 14, 14, 10, 16, 3]
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # 标题行
    ws.row_dimensions[1].height = 8
    ws.row_dimensions[2].height = 28
    ws.merge_cells(start_row=2, start_column=2, end_row=2, end_column=12)
    ws.cell(2, 2).value = "评审问题清单  /  Issue List"
    ws.cell(2, 2).font = hdr_font(14, True, WHITE)
    ws.cell(2, 2).fill = hdr_fill(BLUE_DARK)
    ws.cell(2, 2).alignment = align("center", "center")

    # 分组头：问题信息 / 解决信息
    ws.row_dimensions[3].height = 20
    ws.merge_cells(start_row=3, start_column=2, end_row=3, end_column=7)
    ws.cell(3, 2).value = "问题信息（记录者填入）  /  Issue Information (recorded by recorder)"
    ws.cell(3, 2).font = hdr_font(9, True, WHITE)
    ws.cell(3, 2).fill = hdr_fill(BLUE_MID); ws.cell(3, 2).alignment = align("center")

    ws.merge_cells(start_row=3, start_column=8, end_row=3, end_column=12)
    ws.cell(3, 8).value = "解决信息（工作产品作者填入）  /  Resolution Information (recorded by work product owner)"
    ws.cell(3, 8).font = hdr_font(9, True, WHITE)
    ws.cell(3, 8).fill = hdr_fill(BLUE_MID); ws.cell(3, 8).alignment = align("center")

    # 列头
    ws.row_dimensions[4].height = 32
    headers = [
        (2, "NO."),
        (3, "检查项编号\nCheck Item ID"),
        (4, "问题描述\nIssue Description"),
        (5, "严重度\nSeverity\n(Critical/Major/Minor)"),
        (6, "提出者\nIssue Founder"),
        (7, "相关条款\nRef Clause"),
        (8, "解决措施\nSolution"),
        (9, "责任人\nResponsible"),
        (10, "计划完成时间\nPlan Completion Date"),
        (11, "实际完成时间\nActual Completion Date"),
        (12, "状态\nStatus\n(Open/Closed/NA)"),
    ]
    for col, txt in headers:
        c = ws.cell(4, col, txt)
        c.font = hdr_font(9, True, WHITE)
        c.fill = hdr_fill(BLUE_DARK)
        c.alignment = align("center", "center", True)
        c.border = BORDER_ALL

    # 10 空白行
    for i in range(5, 15):
        ws.row_dimensions[i].height = 22
        for col in range(2, 13):
            c = ws.cell(i, col, "")
            c.fill = hdr_fill(GREY_LIGHT if i % 2 == 0 else WHITE)
            c.border = BORDER_ALL
            c.alignment = align("left", "top", True)
            c.font = cell_font(9)

    ws.freeze_panes = "B5"

# ── 主流程 ────────────────────────────────────────────────────────────────────
shutil.copy(SRC, DEST)
wb = load_workbook(DEST)

# 删除使用说明
for name in list(wb.sheetnames):
    if "使用说明" in name or "Guide" in name:
        del wb[name]

build_cover(wb)
build_review_info(wb)
build_issue_list(wb)

# 调整 sheet 顺序: 封面 > 评审信息 > 格式检查 > 技术检查 > 问题清单
order = ["封面 Cover", "评审信息 Review Info",
         "格式检查 Format Checks", "技术检查 Technical Checks",
         "评审问题清单 Issue List"]
for target_idx, name in enumerate(order):
    if name in wb.sheetnames:
        current_idx = wb.sheetnames.index(name)
        if current_idx != target_idx:
            wb.move_sheet(name, offset=target_idx - current_idx)

wb.save(DEST)
print(f"✅ 已保存 → {DEST}")
print(f"   Sheet 顺序: {wb.sheetnames}")
