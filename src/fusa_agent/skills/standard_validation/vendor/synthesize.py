# -*- coding: utf-8 -*-
"""Phase 4 — 汇总：清洗 LLM 输出 + 套用对抗复核 verdict → 最终报告。

输入 data/8800_alignment/raw_llm_outputs.json (analyze + review)
输出：
  - data/8800_alignment/final_report.json
  - 桌面 ISO_8800_对照分析_完整性差异.md
  - 桌面 ISO_8800_对照分析_翻译优化.md
  - 桌面 ISO_8800_对照分析.xlsx
"""
from __future__ import annotations
import json, sys, io
from pathlib import Path
from collections import Counter, defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT, clause_sort_key  # noqa: E402
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DESKTOP = Path(r"C:\Users\ASUS\Desktop")
SEV_ORDER = {"critical": 0, "major": 1, "minor": 2}


def clean_issues(lst):
    """只保留 dict 且有必要字段的项。"""
    out = []
    for x in lst:
        if isinstance(x, dict) and x.get("issue_id"):
            out.append(x)
    return out


def dedup(lst, keyfn):
    seen, out = set(), []
    for x in lst:
        k = keyfn(x)
        if k in seen:
            continue
        seen.add(k)
        out.append(x)
    return out


def build():
    raw = json.loads((OUT / "raw_llm_outputs.json").read_text(encoding="utf-8"))
    analyze = {a["chapter"]: a for a in raw["analyze"]}
    review = {r["chapter"]: r for r in raw["review"]}

    # 合并附录 A/D/F/H 补跑结果（覆盖同名章节）
    annex_path = OUT / "raw_llm_annex.json"
    if annex_path.exists():
        annex = json.loads(annex_path.read_text(encoding="utf-8"))
        for a in annex["analyze"]:
            analyze[a["chapter"]] = a
        for r in annex["review"]:
            review[r["chapter"]] = r

    # ch7 翻译补充（之前退化输出，单独补跑）
    ch7t_path = OUT / "ch7_trans.json"
    if ch7t_path.exists() and "7" in analyze:
        ch7t = json.loads(ch7t_path.read_text(encoding="utf-8"))
        existing = analyze["7"].get("translation_issues", [])
        existing = [x for x in existing if isinstance(x, dict)]
        if len(existing) < 5:  # 退化情况，用补跑结果替换
            analyze["7"]["translation_issues"] = ch7t

    # 复核 verdict 索引
    comp_verdict = {}   # issue_id -> review entry
    trans_verdict = {}
    for ch, r in review.items():
        for v in r.get("reviewed_completeness", []):
            if isinstance(v, dict) and v.get("issue_id"):
                comp_verdict[v["issue_id"]] = v
        for v in r.get("reviewed_translation", []):
            if isinstance(v, dict) and v.get("issue_id"):
                trans_verdict[v["issue_id"]] = v

    final_comp, final_trans = [], []

    for ch, a in analyze.items():
        # ---- 完整性 ----
        for it in clean_issues(a.get("completeness_issues", [])):
            v = comp_verdict.get(it["issue_id"])
            if v:
                verdict = v.get("verdict")
                if verdict == "reject":
                    continue
                if verdict == "downgrade" and v.get("corrected_severity"):
                    it["severity"] = v["corrected_severity"]
                it["review"] = {"verdict": verdict, "reason": v.get("reason", "")}
            else:
                it["review"] = {"verdict": "unreviewed", "reason": ""}
            final_comp.append(it)

        # ---- 翻译质量 ----
        for it in clean_issues(a.get("translation_issues", [])):
            v = trans_verdict.get(it["issue_id"])
            if v:
                verdict = v.get("verdict")
                if verdict == "reject":
                    continue
                if verdict == "improve" and v.get("better_improved_cn"):
                    it["improved_cn"] = v["better_improved_cn"]
                it["review"] = {"verdict": verdict, "reason": v.get("reason", "")}
            else:
                it["review"] = {"verdict": "unreviewed", "reason": ""}
            final_trans.append(it)

    # 去重
    final_comp = dedup(final_comp, lambda x: (x.get("clause_id"), x.get("type"), str(x.get("en_text", ""))[:60]))
    final_trans = dedup(final_trans, lambda x: (x.get("clause_id"), x.get("dimension"), str(x.get("original_cn", ""))[:60]))

    # 排序：severity → clause
    final_comp.sort(key=lambda x: (SEV_ORDER.get(x.get("severity"), 9), clause_sort_key(str(x.get("clause_id", "0")))))
    final_trans.sort(key=lambda x: (SEV_ORDER.get(x.get("severity"), 9), clause_sort_key(str(x.get("clause_id", "0")))))

    summary = {
        "completeness_total": len(final_comp),
        "comp_by_type": dict(Counter(x.get("type") for x in final_comp)),
        "comp_by_severity": dict(Counter(x.get("severity") for x in final_comp)),
        "translation_total": len(final_trans),
        "trans_by_dimension": dict(Counter(x.get("dimension") for x in final_trans)),
        "trans_by_severity": dict(Counter(x.get("severity") for x in final_trans)),
    }

    report = {
        "title": "ISO/PAS 8800:2024 中英对照分析报告",
        "scope": "正文 1–15 章 + 附录 B/C/E/G",
        "method": "段级三路对齐 + 按章节并行 LLM 分析 + 对抗式复核",
        "summary": summary,
        "completeness_issues": final_comp,
        "translation_issues": final_trans,
    }
    (OUT / "final_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("=== SUMMARY ===")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return report


if __name__ == "__main__":
    build()
