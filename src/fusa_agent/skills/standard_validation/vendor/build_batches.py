# -*- coding: utf-8 -*-
"""Phase 0c — 章节完整性粗筛 + 生成分析输入。

对比 EN 章节树 vs CN 章节列表，找出：
  1. EN 有、CN 无的章节（候选漏译/漏纳入）
  2. CN 有、EN 无的章节（候选新增）
  3. EN-only 段落（已在 0b 识别，这里汇总到每个 clause）

同时构建"分析批次"：按章节把 EN 段 + CN 对照对打包，
供 Phase 1+2+3 的 LLM 分析使用。
输出：
  - data/8800_alignment/clause_diff.json   章节级差异粗筛
  - data/8800_alignment/analysis_batches/  每章节一个 JSON 批次文件
"""
from __future__ import annotations
import json, re, sys, io
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import OUT, clause_sort_key  # noqa: E402
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def load():
    en = json.loads((OUT / "iso_8800_en_segments.json").read_text(encoding="utf-8"))
    cn = json.loads((OUT / "cn_8800_bilingual_segments.json").read_text(encoding="utf-8"))
    return en, cn


def normalise(cid: str) -> str:
    """去掉尾部 .0，统一大写附录号。"""
    return re.sub(r"\.0$", "", cid.strip().upper())


def build_clause_diff(en, cn):
    en_clauses = {c["clause_id"]: c for c in en["clause_tree"]}
    cn_clauses_raw = {p["clause_id"] for p in cn["pairs"] if p["seg_type"] == "heading" and p["clause_id"] != "front"}
    # 规范化
    en_norm = {normalise(k): v for k, v in en_clauses.items()}
    cn_norm = {normalise(k) for k in cn_clauses_raw}

    en_ids = set(en_norm.keys())
    cn_ids = cn_norm

    only_en = sorted(en_ids - cn_ids, key=clause_sort_key)
    only_cn = sorted(cn_ids - en_ids, key=clause_sort_key)

    return {
        "en_clause_count": len(en_ids),
        "cn_clause_count": len(cn_ids),
        "only_in_en": [{"clause_id": c, "title": en_norm.get(c, {}).get("title", ""), "page_en": en_norm.get(c, {}).get("page")} for c in only_en],
        "only_in_cn": [{"clause_id": c} for c in only_cn],
    }


def build_batches(en, cn):
    """按 top-level clause (e.g. '7', 'A') 打包分析批次。"""
    # EN segments indexed by clause_id
    en_by_clause = defaultdict(list)
    for seg in en["segments"]:
        top = seg["clause_id"].split(".")[0]
        en_by_clause[top].append(seg)

    # CN pairs indexed by top clause
    cn_by_clause = defaultdict(list)
    for pair in cn["pairs"]:
        top = pair["clause_id"].split(".")[0]
        cn_by_clause[top].append(pair)

    all_tops = sorted(set(list(en_by_clause.keys()) + list(cn_by_clause.keys())), key=clause_sort_key)

    batch_dir = OUT / "analysis_batches"
    batch_dir.mkdir(parents=True, exist_ok=True)

    index = []
    for top in all_tops:
        en_segs = en_by_clause[top]
        cn_pairs = cn_by_clause[top]
        en_only_pairs = [p for p in cn_pairs if p["en_cn"] and not p["cn"] and len(p["en_cn"]) >= 60
                         and not re.match(r"^(\d{1,2}(\.\d+)*|[A-H](\.\d+)*)\s+[A-Z]", p["en_cn"])]
        fname = f"batch_{top.zfill(2)}.json"
        batch = {
            "chapter": top,
            "en_segment_count": len(en_segs),
            "cn_pair_count": len(cn_pairs),
            "en_only_candidate_count": len(en_only_pairs),
            "en_segments": en_segs,
            "cn_pairs": cn_pairs,
            "en_only_candidates": en_only_pairs,
        }
        (batch_dir / fname).write_text(json.dumps(batch, ensure_ascii=False, indent=2), encoding="utf-8")
        index.append({"chapter": top, "file": fname, "en_segs": len(en_segs), "cn_pairs": len(cn_pairs), "en_only_candidates": len(en_only_pairs)})

    (batch_dir / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    return index


def main():
    en, cn = load()
    diff = build_clause_diff(en, cn)
    (OUT / "clause_diff.json").write_text(json.dumps(diff, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"EN clauses={diff['en_clause_count']}  CN clauses={diff['cn_clause_count']}")
    print(f"Only in EN (候选漏纳入): {len(diff['only_in_en'])}")
    for x in diff["only_in_en"][:20]:
        print(f"  {x['clause_id']:12s} p{x['page_en']:>3}  {x['title'][:55]}")
    print(f"\nOnly in CN (候选新增): {len(diff['only_in_cn'])}")
    for x in diff["only_in_cn"][:20]:
        print(f"  {x['clause_id']}")

    index = build_batches(en, cn)
    print(f"\n分析批次: {len(index)} 章")
    for b in index:
        marker = " ⚠" if b["en_only_candidates"] > 0 else ""
        print(f"  ch{b['chapter']:>3}  en={b['en_segs']:>3}  cn={b['cn_pairs']:>3}  en-only={b['en_only_candidates']}{marker}")


if __name__ == "__main__":
    main()
