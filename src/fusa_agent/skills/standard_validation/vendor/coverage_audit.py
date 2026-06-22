# -*- coding: utf-8 -*-
"""覆盖率核查 — 回答"是否所有 8800 原文内容和对应翻译都被提取与对比"。

对每个 EN 段（paragraph/note/example，排除纯 heading/table_ref），
检查同 clause_id 下是否存在 CN 对照对（en_cn 或 cn 非空），
量化覆盖率，并列出未覆盖的 EN 段。
"""
from __future__ import annotations
import json, sys, io
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT  # noqa: E402
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def main():
    en = json.loads((OUT / "iso_8800_en_segments.json").read_text(encoding="utf-8"))
    cn = json.loads((OUT / "cn_8800_bilingual_segments.json").read_text(encoding="utf-8"))

    # CN 对照对按 clause_id 聚合（有内容的）
    cn_by_clause = defaultdict(list)
    for p in cn["pairs"]:
        cn_by_clause[p["clause_id"]].append(p)

    # 对每个实质性 EN 段，看其 clause_id（或父 clause）下有无 CN 内容
    content_types = {"paragraph", "note", "example"}
    covered, uncovered = [], []
    for s in en["segments"]:
        if s["seg_type"] not in content_types:
            continue
        cid = s["clause_id"]
        # 直接匹配 or 父级匹配（CN 段落常挂在父 clause 下）
        keys = [cid]
        parts = cid.split(".")
        for i in range(len(parts) - 1, 0, -1):
            keys.append(".".join(parts[:i]))
        keys.append(cid.split(".")[0])  # top
        has_cn = any(cn_by_clause.get(k) for k in keys)
        if has_cn:
            covered.append(s)
        else:
            uncovered.append(s)

    total = len(covered) + len(uncovered)
    print(f"=== EN 实质性段（paragraph/note/example）: {total} ===")
    print(f"有对应 CN 内容: {len(covered)} ({100*len(covered)/total:.1f}%)")
    print(f"无对应 CN 内容: {len(uncovered)} ({100*len(uncovered)/total:.1f}%)")

    # 按章节统计未覆盖
    by_ch = defaultdict(int)
    for s in uncovered:
        by_ch[s["clause_id"].split(".")[0]] += 1
    if uncovered:
        print("\n未覆盖 EN 段按章节分布:")
        for ch, n in sorted(by_ch.items()):
            print(f"  ch{ch}: {n}")
        print("\n未覆盖 EN 段样例:")
        for s in uncovered[:15]:
            print(f"  {s['seg_id']} {s['clause_id']} p{s['page']}: {s['text'][:70]}")

    # 统计 table_ref（表格）覆盖情况单列
    en_tables = [s for s in en["segments"] if s["seg_type"] == "table_ref"]
    print(f"\n=== EN 表格引用段: {len(en_tables)} （单元格内容未逐格提取，需单独处理）===")

    rep = {
        "en_content_segments": total,
        "covered": len(covered),
        "uncovered": len(uncovered),
        "coverage_pct": round(100 * len(covered) / total, 1),
        "uncovered_by_chapter": dict(by_ch),
        "uncovered_segments": [{"seg_id": s["seg_id"], "clause_id": s["clause_id"], "page": s["page"], "type": s["seg_type"], "text": s["text"][:200]} for s in uncovered],
        "en_table_refs": len(en_tables),
    }
    (OUT / "coverage_audit.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n-> {OUT / 'coverage_audit.json'}")


if __name__ == "__main__":
    main()
