# -*- coding: utf-8 -*-
"""导出表格逐格核查独立 Excel：data/8800_alignment/raw_table_cells.json → 桌面 xlsx。

两张表：
  Sheet1 表格总览：每个表的翻译状态 + 问题数
  Sheet2 单元格问题明细：逐条问题（定位/维度/严重度/英文/中文/优化）
"""
from __future__ import annotations
import json, sys, io
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT  # noqa: E402
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DESKTOP = Path(r"C:\Users\ASUS\Desktop")
OVERALL_CN = {
    "fully_translated": "✅ 完整翻译",
    "partially_translated": "⚠️ 部分翻译",
    "not_translated": "❌ 未翻译",
    "structure_mismatch": "⚠️ 结构不一致",
}
DIM_CN = {"omission": "漏译", "accuracy": "准确性", "terminology": "术语", "fluency": "通顺度", "addition": "新增"}
SEV_CN = {"critical": "🔴严重", "major": "🟠重要", "minor": "🟡一般"}
SEV_ORDER = {"critical": 0, "major": 1, "minor": 2}


def tno_key(t):
    import re
    s = str(t)
    m = re.match(r"([A-H])-(\d+)", s)
    if m:
        return (1, ord(m.group(1)), int(m.group(2)))
    m = re.match(r"(\d+)-(\d+)", s)
    if m:
        return (0, int(m.group(1)), int(m.group(2)))
    return (2, 0, 0)


def main():
    src = OUT / "raw_table_cells.json"
    if not src.exists():
        print("raw_table_cells.json 不存在，先跑表格对比 workflow")
        return
    data = json.loads(src.read_text(encoding="utf-8"))
    extracted = json.loads((OUT / "tables_extracted.json").read_text(encoding="utf-8"))
    cap = {r["table_no"]: r["en"]["caption"] for r in extracted["tables"]}
    data.sort(key=lambda r: tno_key(r.get("table_no")))

    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        print("openpyxl 不可用")
        return

    wb = Workbook()
    # Sheet1 总览
    ws = wb.active
    ws.title = "表格总览"
    ws.append(["表号", "英文标题", "翻译状态", "EN行数", "CN识别行数", "问题数", "严重", "重要", "一般"])
    n_issues = 0
    for r in data:
        issues = r.get("cell_issues", [])
        n_issues += len(issues)
        sev = {"critical": 0, "major": 0, "minor": 0}
        for it in issues:
            sev[it.get("severity", "minor")] = sev.get(it.get("severity", "minor"), 0) + 1
        ws.append([
            f"表{r['table_no']}", cap.get(r["table_no"], "")[:60],
            OVERALL_CN.get(r.get("overall"), r.get("overall")),
            r.get("en_rows", ""), r.get("cn_rows_found", ""),
            len(issues), sev["critical"], sev["major"], sev["minor"],
        ])

    # Sheet2 明细
    ws2 = wb.create_sheet("单元格问题明细")
    ws2.append(["表号", "定位", "维度", "严重度", "英文单元格", "中文报批稿", "问题", "优化译文"])
    rows = []
    for r in data:
        for it in r.get("cell_issues", []):
            rows.append((r["table_no"], it))
    rows.sort(key=lambda x: (SEV_ORDER.get(x[1].get("severity"), 3), tno_key(x[0])))
    for tno, it in rows:
        ws2.append([
            f"表{tno}", it.get("locator", ""), DIM_CN.get(it.get("dimension"), it.get("dimension")),
            SEV_CN.get(it.get("severity"), it.get("severity")),
            str(it.get("en_cell", ""))[:500], str(it.get("cn_cell", ""))[:500],
            str(it.get("issue", ""))[:600], str(it.get("suggestion", ""))[:600],
        ])

    # 样式
    fill = PatternFill("solid", fgColor="0921B7")
    widths1 = [10, 40, 14, 8, 10, 8, 8, 8, 8]
    widths2 = [8, 14, 10, 10, 38, 38, 45, 45]
    for ws_, widths in ((ws, widths1), (ws2, widths2)):
        for c in ws_[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = fill
        ws_.freeze_panes = "A2"
        for i, w in enumerate(widths, 1):
            ws_.column_dimensions[chr(64 + i)].width = w
        for row in ws_.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")

    path = DESKTOP / "ISO_8800_表格逐格核查.xlsx"
    wb.save(path)
    print(f"表格核查 Excel -> {path}")
    print(f"  共 {len(data)} 表，{n_issues} 条单元格问题")
    # 状态统计
    from collections import Counter
    st = Counter(r.get("overall") for r in data)
    for k, v in st.items():
        print(f"  {OVERALL_CN.get(k, k)}: {v}")


if __name__ == "__main__":
    main()
