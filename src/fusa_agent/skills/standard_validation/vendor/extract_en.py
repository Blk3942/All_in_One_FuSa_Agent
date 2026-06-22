# -*- coding: utf-8 -*-
"""Phase 0a — 提取 ISO/PAS 8800:2024 英文权威版为段级结构化 JSON。

输出 data/8800_alignment/iso_8800_en_segments.json：
  - clause_tree: 章节树（编号 + 标题 + 页码）
  - segments: 段级条目，每条 {seg_id, clause_id, clause_path, seg_type, text, page}

seg_type: heading / paragraph / list_item / note / example / term_head / term_def / table_ref
"""
from __future__ import annotations
import json, re, sys, io
import fitz

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import EN_PDF, OUT, has_cjk  # noqa: E402

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BODY_START_PAGE = 11  # 1-indexed；前 10 页为封面/目录/前言
HEAD_NUM_RE = re.compile(r"^(\d{1,2}(?:\.\d{1,2}){0,3}|[A-H](?:\.\d{1,2}){0,3})[\t ]")
NOTE_RE = re.compile(r"^NOTE\b|^Note \d+ to entry", re.I)
EXAMPLE_RE = re.compile(r"^EXAMPLE\b", re.I)
TERM_HEAD_RE = re.compile(r"^(\d\.\d{1,2}\.\d{1,3})\t")
# 附录标题：'Annex A'（16pt 粗体，含不间断空格 \xa0）
ANNEX_HEAD_RE = re.compile(r"^Annex[\s\xa0]+([A-H])\b")
# 附录内子条款标题：A.1 / D.2.1 等
ANNEX_SUB_RE = re.compile(r"^([A-H](?:\.\d{1,2}){1,3})[\t ]")


def line_text(line) -> str:
    return "".join(s["text"] for s in line["spans"]).strip()


def is_bold(line) -> bool:
    return bool(line["spans"]) and "Bold" in line["spans"][0]["font"]


def line_size(line) -> float:
    return round(line["spans"][0]["size"], 1) if line["spans"] else 0.0


def extract():
    doc = fitz.open(EN_PDF)
    clause_tree = []
    segments = []
    cur_path = []          # [(num,title), ...]
    cur_clause_id = "front"
    seg_counter = 0
    buf = []               # 累积当前段的行
    buf_type = "paragraph"
    pending_annex = None   # 刚遇到 'Annex X'，等待下一行作为附录标题

    def flush():
        nonlocal seg_counter, buf, buf_type
        if not buf:
            return
        text = " ".join(buf).strip()
        text = re.sub(r"\s+", " ", text)
        if text:
            seg_counter += 1
            segments.append({
                "seg_id": f"EN#{seg_counter:04d}",
                "clause_id": cur_clause_id,
                "clause_path": [f"{n} {t}".strip() for n, t in cur_path],
                "seg_type": buf_type,
                "text": text,
                "page": cur_page,
            })
        buf = []
        buf_type = "paragraph"

    for pno in range(BODY_START_PAGE - 1, doc.page_count):
        cur_page = pno + 1
        d = doc[pno].get_text("dict")
        lines = []
        for b in d["blocks"]:
            if "lines" not in b:
                continue
            for l in b["lines"]:
                lines.append(l)
        # 按阅读顺序
        lines.sort(key=lambda l: (round(l["bbox"][1] / 3), l["bbox"][0]))
        for l in lines:
            txt = line_text(l)
            if not txt:
                continue
            # 跳过页眉页脚
            y = l["bbox"][1]
            if y < 60 or y > 780:
                continue
            if txt.startswith("ISO/PAS 8800:2024"):
                continue
            sz = line_size(l)
            bold = is_bold(l)

            # 附录标题：'Annex X'（16pt 粗体）。其后第一条 16pt 粗体行为附录名。
            am = ANNEX_HEAD_RE.match(txt)
            if bold and sz >= 14 and am:
                flush()
                pending_annex = am.group(1)
                continue
            if pending_annex and sz >= 14:
                # 跳过 '(informative)' / '(normative)' 副标题行
                if re.match(r"^\(?(informative|normative)\)?$", txt.strip(), re.I):
                    continue
                # 这是附录标题行
                letter = pending_annex
                pending_annex = None
                cur_path[:] = [(letter, txt.strip())]
                cur_clause_id = letter
                clause_tree.append({"clause_id": letter, "title": txt.strip(), "page": cur_page})
                segments.append({
                    "seg_id": f"EN#{len(segments)+1:04d}H",
                    "clause_id": letter,
                    "clause_path": [f"{letter} {txt.strip()}"],
                    "seg_type": "heading",
                    "text": txt.strip(),
                    "page": cur_page,
                })
                continue
            pending_annex = None

            # 附录内子条款标题（A.1 / D.2.1 等，粗体）
            asm = ANNEX_SUB_RE.match(txt + " ")
            if bold and sz >= 11 and asm:
                flush()
                num = asm.group(1)
                title = txt[asm.end():].strip()
                depth = num.count(".")
                cur_path[:] = cur_path[:depth]
                cur_path.append((num, title))
                cur_clause_id = num
                clause_tree.append({"clause_id": num, "title": title, "page": cur_page})
                segments.append({
                    "seg_id": f"EN#{len(segments)+1:04d}H",
                    "clause_id": num,
                    "clause_path": [f"{n} {t}".strip() for n, t in cur_path],
                    "seg_type": "heading",
                    "text": title,
                    "page": cur_page,
                })
                continue

            # 章节标题（粗体 + 编号 + 字号>=12）
            m = HEAD_NUM_RE.match(txt + " ")
            if bold and sz >= 12 and m:
                flush()
                num = m.group(1)
                title = txt[m.end():].strip() if m.end() <= len(txt) else txt.split("\t", 1)[-1].strip()
                # 维护章节树深度
                depth = num.count(".")
                cur_path[:] = cur_path[:depth]
                cur_path.append((num, title))
                cur_clause_id = num
                clause_tree.append({"clause_id": num, "title": title, "page": cur_page})
                segments.append({
                    "seg_id": f"EN#{len(segments)+1:04d}H",
                    "clause_id": num,
                    "clause_path": [f"{n} {t}".strip() for n, t in cur_path],
                    "seg_type": "heading",
                    "text": title,
                    "page": cur_page,
                })
                continue

            # 术语条目头（3.1.9 等，且不是 bold heading）
            tm = TERM_HEAD_RE.match(txt + "\t")
            # 段类型切换信号
            if NOTE_RE.match(txt):
                flush(); buf_type = "note"
            elif EXAMPLE_RE.match(txt):
                flush(); buf_type = "example"
            elif re.match(r"^(Table|Figure)\s", txt):
                flush(); buf_type = "table_ref"

            buf.append(txt)

    flush()
    doc.close()

    OUT.mkdir(parents=True, exist_ok=True)
    out = {
        "standard": "ISO/PAS 8800",
        "edition": "2024",
        "lang": "en",
        "source_pdf": EN_PDF.name,
        "clause_tree": clause_tree,
        "segment_count": len(segments),
        "segments": segments,
    }
    path = OUT / "iso_8800_en_segments.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[EN] clauses={len(clause_tree)} segments={len(segments)} -> {path}")
    # 抽样
    for s in segments[:3] + segments[200:203]:
        print(f"  {s['seg_id']} [{s['seg_type']}] {s['clause_id']}: {s['text'][:70]}")


if __name__ == "__main__":
    extract()
