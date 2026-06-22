# -*- coding: utf-8 -*-
"""Phase 0b — 解析中文报批稿（英中逐段对照、带行号）为对照三元组。

输出 data/8800_alignment/cn_8800_bilingual_segments.json
  pairs: [{pair_id, clause_id, clause_path, en_cn, cn, page, seg_type}]
  en_cn = 报批稿内嵌英文；cn = 中文译文。

状态机逻辑（核心）：
  - 逐行按 EN/CN 标记聚合；flush 时机 = EN 再次出现（上一对已有 CN 内容）
  - CN 章节大标题（短 + 无 shall/且不含完整句子）→ 更新 clause_id，flush 当前对
  - EN 编号行（如 "7.3.1  An AI safety..."）和 CN 编号行（"7.3.1 应定义..."）
    都直接进各自的 buf，不作边界——保留配对完整性
"""
from __future__ import annotations
import json, re, sys, io
import fitz

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import CN_PDF, OUT, has_cjk   # noqa: E402

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BODY_START_PAGE = 7    # 前6页封面/目录/前言


def page_lines(page):
    """返回 [(y, x, text)]，已剥离行号列/页眉/页脚，按阅读顺序。"""
    d = page.get_text("dict")
    raw = []
    for b in d["blocks"]:
        if "lines" not in b:
            continue
        for l in b["lines"]:
            txt = "".join(s["text"] for s in l["spans"]).strip()
            if not txt:
                continue
            x, y = l["bbox"][0], l["bbox"][1]
            if y < 88 and "GB/T" in txt:      # 页眉
                continue
            if y > 760:                        # 页脚/页码
                continue
            if x < 42 and re.fullmatch(r"[\d\s]+", txt):  # 行号列
                continue
            txt = re.sub(r"^\d{3,5}\s+", "", txt).strip()  # 行首残留行号
            if txt:
                raw.append((y, x, txt))
    raw.sort(key=lambda t: (round(t[0] / 3), t[1]))
    return raw


# 章节大标题识别：短行 + 编号开头 + 不是需求正文/定义体
# 形如 "7.3 总体要求" / "6.1 在AI 系统开发过程中应用ISO 26262 系列标准"
_SECT_HEAD_RE = re.compile(r"^(\d{1,2}(?:\.\d{1,2}){0,3}|[A-H](?:\.\d{1,2}){0,3})[\s\t]")
# 句末/句中标点 → 是正文而非标题
_SENT_PUNCT_RE = re.compile(r"[。；：，、（）()]")
# 规范性需求语法标志（情态动词作谓语，需后接动词；用词组而非单字避免"应用/示例"误伤）
_REQ_MARKER_RE = re.compile(r"(应(?!用)|宜|不应|不宜|应当)")
# 仍保留给附录子条款判定使用
_STRONG_CN_RE = re.compile(r"[。；：]|应(?!用)|宜|注\d|注：")

def is_section_heading_cn(txt: str) -> tuple[bool, str]:
    """判断是否是 CN 章节大标题（非需求正文），返回 (bool, clause_id)。"""
    if not has_cjk(txt):
        return False, ""
    m = _SECT_HEAD_RE.match(txt)
    if not m:
        return False, ""
    cid = m.group(1)
    rest = txt[m.end():].strip()
    if not rest or len(rest) > 40:
        return False, ""
    # 标题不含句子标点，且不含规范性需求语法
    if _SENT_PUNCT_RE.search(rest):
        return False, ""
    if _REQ_MARKER_RE.search(rest):
        return False, ""
    return True, cid


def classify_seg(en: str, cn: str) -> str:
    probe = en or cn
    if re.match(r"^(NOTE|Note \d)", probe) or re.match(r"^注\s*\d*[:：]?$", cn):
        return "note"
    if re.match(r"^(EXAMPLE\b|示例)", probe):
        return "example"
    if re.match(r"^(Table\s\d|Figure\s\d|表\s*\d|图\s*\d)", probe):
        return "table_ref"
    return "paragraph"


def _merge_vertical_annex(rows):
    """把竖排的附录标题行 '附'/'录'/'X' 合并为单行 '附录X'。

    CN 报批稿附录页标题为竖排单字：'附' '录' 'A'，需合并以便识别。
    """
    out = []
    i = 0
    n = len(rows)
    while i < n:
        page, x, tag, txt = rows[i]
        if txt in ("附", "附录", "附 录") and i + 1 < n:
            # 向后看 1-3 行，凑出 附/录/字母
            window = rows[i:i + 4]
            joined = "".join(w[3] for w in window)
            m = re.match(r"^附\s*录\s*([A-H])", joined)
            if m:
                out.append((page, x, "CN", f"附录{m.group(1)}"))
                # 跳过被合并的行（附、录、字母）
                consumed = 0
                acc = ""
                for w in window:
                    acc += w[3]
                    consumed += 1
                    if re.match(r"^附\s*录\s*[A-H]", acc):
                        break
                i += consumed
                continue
        out.append(rows[i])
        i += 1
    return out


# 附录标题：附录A / Annex A
_ANNEX_HEAD_RE = re.compile(r"^附\s*录\s*([A-H])\b")
# 附录子条款：A.1 / D.2.1 等
_ANNEX_SUB_RE = re.compile(r"^([A-H](?:\.\d{1,2}){1,3})[\s\t　]")


def detect_annex_heading(txt: str):
    """返回 (是否附录标题, clause_id)。仅匹配纯标题，排除以'附录X'开头的正文句子。"""
    m = _ANNEX_HEAD_RE.match(txt)
    if not m:
        return False, ""
    rest = txt[m.end():].strip()
    # 标题后要么为空（竖排合并后），要么是短英文/中文标题；排除正文句子
    if len(rest) > 50 or _STRONG_CN_RE.search(rest) or "。" in rest:
        return False, ""
    return True, m.group(1)


def detect_annex_sub(txt: str):
    """附录子条款标题（短行）。返回 (bool, clause_id)。"""
    m = _ANNEX_SUB_RE.match(txt)
    if not m:
        return False, ""
    rest = txt[m.end():].strip()
    if len(rest) > 40:
        return False, ""
    if _STRONG_CN_RE.search(rest):
        return False, ""
    return True, m.group(1)


def extract():
    doc = fitz.open(CN_PDF)
    rows = []
    for pno in range(BODY_START_PAGE - 1, doc.page_count):
        for y, x, txt in page_lines(doc[pno]):
            tag = "CN" if has_cjk(txt) else "EN"
            rows.append((pno + 1, x, tag, txt))

    # 预处理：合并竖排附录标题 "附"/"录"/"X" → "附录X"
    rows = _merge_vertical_annex(rows)

    pairs = []
    cur_clause_id = "front"
    en_buf: list[str] = []
    cn_buf: list[str] = []
    page_of = None

    def flush():
        nonlocal en_buf, cn_buf, page_of
        en_tokens = [t for t in en_buf if not re.fullmatch(r"\d{1,4}", t)]
        en = re.sub(r"\s+", " ", " ".join(en_tokens)).strip()
        cn = re.sub(r"\s+", " ", "".join(cn_buf)).strip()
        en_buf, cn_buf = [], []
        if not en and not cn:
            page_of = None
            return
        pairs.append({
            "pair_id": f"CN#{len(pairs)+1:04d}",
            "clause_id": cur_clause_id,
            "seg_type": classify_seg(en, cn),
            "en_cn": en,
            "cn": cn,
            "page": page_of,
        })
        page_of = None

    last_tag = None
    in_annex = False
    for page, x, tag, txt in rows:
        # 附录标题 "附录X" → 进入附录区，更新 clause_id
        is_annex, axid = detect_annex_heading(txt)
        if is_annex:
            flush()
            cur_clause_id = axid
            in_annex = True
            pairs.append({
                "pair_id": f"CN#{len(pairs)+1:04d}",
                "clause_id": axid,
                "seg_type": "heading",
                "en_cn": "",
                "cn": txt,
                "page": page,
            })
            last_tag = None
            continue

        # 附录内子条款标题（A.1 等）
        if in_annex:
            is_sub, subid = detect_annex_sub(txt)
            if is_sub:
                flush()
                cur_clause_id = subid
                pairs.append({
                    "pair_id": f"CN#{len(pairs)+1:04d}",
                    "clause_id": subid,
                    "seg_type": "heading",
                    "en_cn": "",
                    "cn": txt,
                    "page": page,
                })
                last_tag = None
                continue

        # CN 章节大标题 → flush 当前对，更新 clause_id，本行作无译文的标题对
        is_head, cid = is_section_heading_cn(txt)
        if is_head and not in_annex:
            flush()
            cur_clause_id = cid
            # 把 CN 标题单独记录（无对应 EN buf 此时）
            pairs.append({
                "pair_id": f"CN#{len(pairs)+1:04d}",
                "clause_id": cid,
                "seg_type": "heading",
                "en_cn": "",
                "cn": txt,
                "page": page,
            })
            last_tag = None
            continue

        # EN 再出现且 cn_buf 非空 → 说明上一对已完整，flush
        if tag == "EN" and last_tag == "CN" and cn_buf:
            flush()

        if page_of is None:
            page_of = page
        if tag == "EN":
            en_buf.append(txt)
        else:
            cn_buf.append(txt)
        last_tag = tag

    flush()
    doc.close()

    OUT.mkdir(parents=True, exist_ok=True)
    out = {
        "standard": "GB/T XXXXX (MOD ISO/PAS 8800:2024)",
        "lang": "zh+en",
        "source_pdf": CN_PDF.name,
        "note": "报批稿，英中逐段对照，带行号；MOD 修改采用",
        "pair_count": len(pairs),
        "pairs": pairs,
    }
    path = OUT / "cn_8800_bilingual_segments.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    en_only = sum(1 for p in pairs if p["en_cn"] and not p["cn"])
    cn_only = sum(1 for p in pairs if p["cn"] and not p["en_cn"])
    print(f"[CN] pairs={len(pairs)}  en-only={en_only}  cn-only(含标题)={cn_only}")

    # 抽样：7.3 区域
    sub = [p for p in pairs if p["clause_id"].startswith("7.3")]
    print(f"\n--- clause 7.3 sample ({len(sub)} pairs) ---")
    for p in sub[:8]:
        print(f"  {p['pair_id']} [{p['seg_type']}] {p['clause_id']}")
        print(f"     EN: {p['en_cn'][:80]}")
        print(f"     CN: {p['cn'][:65]}")


if __name__ == "__main__":
    extract()
