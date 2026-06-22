# -*- coding: utf-8 -*-
"""表格逐格提取（最终版）— 人工核定页码映射。

CN 报批稿的表格 caption 不可靠（表号常出现在正文引用中，且有 "表NN 表X-Y" 顺序号前缀），
自动锚定脆弱。改用人工核定的"表号 → CN 页范围"映射，配合 EN 自动 caption 锚定，
两侧均提取为单元格网格 + 原始文本块（供 LLM 逐格语义对比，容忍行列切分差异）。

输出 data/8800_alignment/tables_extracted.json
"""
from __future__ import annotations
import json, re, sys, io
import fitz

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import EN_PDF, CN_PDF, OUT  # noqa: E402
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

EN_BODY = 10
EN_CAP_RE = re.compile(r"^Table\s+([A-H0-9]+[–\-]\d+)\s*[—\-]?\s*(.*)")
CONT_RE = re.compile(r"continued", re.I)

# 人工核定 CN 表格页范围（1-indexed），来自逐表 PDF 核查。
# None 表示中文报批稿中该表未翻译/缺失。
CN_TABLE_PAGES = {
    "6-1": [36],
    "6-2": [37, 38],
    "6-3": [45],
    "7-1": [60, 61],
    "9-1": [91],
    "9-2": [92],
    "9-3": [101],
    "9-4": [103],
    "10-1": [113],
    "10-2": [113],
    "10-3": [113, 114],
    "10-4": [114],
    "10-5": [115],
    "10-6": [116],
    "10-7": [117],
    "10-8": [117],
    "10-9": [117, 118],
    "11-1": [127, 128],
    "11-2": [130, 131, 132, 133, 134, 135, 136],
    "11-3": [139, 140],
    "11-4": [148],
    "13-1": [184, 185],
    "15-1": [206],
    "A-1": None,          # Annex A 表 A.1 未翻译
    "D-1": [252, 255],
}


def norm(num: str) -> str:
    return num.replace("–", "-").strip()


def clean_cell(c):
    if not c:
        return ""
    c = c.replace("\xad", "").replace("\n", " ")
    return re.sub(r"\s+", " ", c).strip()


def page_table_grids(page):
    """该页所有真实 table block 的网格，按 y 排序。"""
    out = []
    try:
        tabs = page.find_tables()
    except Exception:
        return out
    for tb in tabs.tables:
        data = tb.extract()
        if len(data) < 2 or len(data[0]) < 2:
            continue
        grid = [[clean_cell(c) for c in row] for row in data]
        grid = [r for r in grid if any(r)]
        if len(grid) >= 1:
            out.append((tb.bbox[1], len(data[0]), grid))
    out.sort(key=lambda x: x[0])
    return out


def page_region_text(page):
    """该页阅读顺序的行列表（剥行号/页眉/页脚），用于表格内容的稳健兜底提取。"""
    d = page.get_text("dict")
    items = []
    for b in d.get("blocks", []):
        if "lines" not in b:
            continue
        for l in b["lines"]:
            tx = "".join(s["text"] for s in l["spans"]).strip()
            if not tx:
                continue
            x, y = l["bbox"][0], l["bbox"][1]
            if y < 88 and "GB/T" in tx:
                continue
            if y > 760:
                continue
            if x < 42 and re.fullmatch(r"[\d\s]+", tx):
                continue
            items.append((y, x, re.sub(r"^\d{3,4}\s+", "", tx).strip()))
    items.sort(key=lambda z: (round(z[0] / 3), z[1]))
    return [t[2] for t in items if t[2]]


def grids_to_rows(grids):
    """把多个 block 的网格拼成统一行列表，去掉重复表头。"""
    rows = []
    header = None
    for _, ncols, grid in grids:
        for r in grid:
            if header is not None and r == header:
                continue   # 跳过续表重复表头
            rows.append(r)
        if header is None and grid:
            header = grid[0]
    return rows


# ---------- EN 侧：自动 caption 锚定 ----------
def extract_en(doc):
    # caption 行 + 其下方 80pt 内的 table block
    caps = []
    blocks = {}
    for pno in range(EN_BODY, doc.page_count):
        g = page_table_grids(doc[pno])
        if g:
            blocks[pno] = g
        d = doc[pno].get_text("dict")
        for b in d.get("blocks", []):
            if "lines" not in b:
                continue
            for l in b["lines"]:
                txt = "".join(s["text"] for s in l["spans"]).strip()
                m = EN_CAP_RE.match(txt)
                if m and ("-" in m.group(1) or "–" in m.group(1)):
                    caps.append((pno, l["bbox"][1], norm(m.group(1)), m.group(2).strip(), bool(CONT_RE.search(txt))))
    caps.sort(key=lambda x: (x[0], x[1]))

    used = set()
    result = {}
    for pno, y, tno, ctext, cont in caps:
        if cont or tno in result:
            continue
        g = blocks.get(pno, [])
        below = [b for b in g if 0 <= b[0] - y <= 80 and (pno, b[0]) not in used]
        pno_t = pno
        if not below and y > 550:
            nb = blocks.get(pno + 1, [])
            below = [b for b in nb if b[0] < 200 and (pno + 1, b[0]) not in used]
            pno_t = pno + 1
        if not below:
            continue
        below.sort(key=lambda b: b[0])
        used.add((pno_t, below[0][0]))
        grids = [below[0]]
        pages = [pno_t + 1]
        # 续表合并：下一页 (continued) 同号
        cur = pno_t
        while True:
            nxt = [c for c in caps if c[0] == cur + 1 and c[2] == tno and c[4]]
            if not nxt:
                break
            nb = blocks.get(cur + 1, [])
            cont_b = [b for b in nb if b[1] == below[0][1] and b[0] < 250 and (cur + 1, b[0]) not in used]
            if not cont_b:
                break
            used.add((cur + 1, cont_b[0][0]))
            grids.append(cont_b[0])
            pages.append(cur + 2)
            cur += 1
        result[tno] = {"caption": ctext, "pages": pages,
                       "ncols": below[0][1], "rows": grids_to_rows(grids)}
    return result


# ---------- CN 侧：按人工核定页范围提取 ----------
def extract_cn(doc):
    result = {}
    for tno, pages in CN_TABLE_PAGES.items():
        if pages is None:
            result[tno] = None
            continue
        grids = []
        raw_lines = []
        for p in pages:
            grids.extend(page_table_grids(doc[p - 1]))
            raw_lines.extend(page_region_text(doc[p - 1]))
        if grids:
            from collections import Counter
            nc = Counter(g[1] for g in grids).most_common(1)[0][0]
            main = [g for g in grids if g[1] == nc]
            rows = grids_to_rows(main)
        else:
            nc, rows = 0, []
        result[tno] = {"caption": "", "pages": pages, "ncols": nc,
                       "rows": rows, "raw_text": raw_lines}
    return result


def main():
    endoc, cndoc = fitz.open(EN_PDF), fitz.open(CN_PDF)
    en = extract_en(endoc)
    cn = extract_cn(cndoc)

    results = []
    for tno in sorted(en, key=lambda x: (re.match(r"[A-H]", x) is not None, x)):
        cn_entry = cn.get(tno)
        results.append({
            "table_no": tno,
            "en": en[tno],
            "cn": cn_entry,
            "cn_missing": cn_entry is None,
        })

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "tables_extracted.json").write_text(
        json.dumps({"table_count": len(results), "tables": results}, ensure_ascii=False, indent=2),
        encoding="utf-8")

    print(f"提取表格 {len(results)} 个：")
    for r in results:
        er = len(r["en"]["rows"])
        cr = len(r["cn"]["rows"]) if r["cn"] else 0
        flag = "  ⚠CN未译" if r["cn_missing"] else ("✓" if abs(er - cr) <= 1 else f"  Δ{er}vs{cr}")
        print(f"  Table {r['table_no']:<6} EN {er}行x{r['en']['ncols']}列 | CN {cr}行 {flag}")


if __name__ == "__main__":
    main()
