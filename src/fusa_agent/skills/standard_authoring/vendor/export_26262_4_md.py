"""Export ISO 26262-4:2018 as a standalone Markdown file to the Desktop,
including the Chinese translation of every requirement clause.

Chinese translations are reused from ml_safety_standard_framework.json
(where these clauses were already translated). Any clause without an existing
translation is flagged so it is never silently dropped.

Layout: grouped by top-level clause (clause_path[0]), each requirement shows
its clause id, ASIL applicability, Chinese requirement, and English source.
"""
import json
import os
import re
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")

src = json.load(open(os.path.join(DATA, "standards", "iso_26262-4_2018.json"), encoding="utf-8"))
fw = json.load(open(os.path.join(DATA, "ml_safety_standard_framework.json"), encoding="utf-8"))

# reuse existing Chinese translations keyed by requirement id
cn = {}
for ch in fw["chapters"]:
    for r in ch.get("requirements", {}).get("clauses", []):
        rid = r.get("requirement_id")
        if rid and r.get("text_cn"):
            cn[rid] = r["text_cn"]


def esc(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def main():
    L = []
    L.append(f"# {src['standard']}:{src['edition']}")
    L.append("")
    L.append(f"**{src.get('title','')}**")
    L.append("")
    L.append(f"> {src.get('note','')}")
    L.append("")
    L.append(f"本文档列出 {src['standard']} 的全部需求条款，每条给出条款编号、ASIL 适用性、"
             "中文翻译及英文原文。中文翻译复用项目已有成果，按 GB/T 标准句式表述；"
             "权威措辞以官方标准为准。")
    L.append("")

    reqs = src["requirements"]
    L.append(f"**需求条款总数：{len(reqs)}**")
    L.append("")
    L.append("---")
    L.append("")

    # group by top-level clause
    groups = OrderedDict()
    for r in reqs:
        top = r["source"]["clause_path"][0] if r["source"]["clause_path"] else "其他"
        groups.setdefault(top, []).append(r)

    missing = []
    for top, items in groups.items():
        L.append(f"## {top}")
        L.append("")
        for r in items:
            cid = r["source"]["clause_id"]
            asil = r.get("applicability", {}).get("asil", [])
            asil_s = "/".join(asil) if asil else "-"
            zh = cn.get(r["id"])
            if not zh:
                missing.append(r["id"])
                zh = "（缺中文翻译）"
            L.append(f"### {cid}")
            L.append(f"*ASIL: {asil_s}*")
            L.append("")
            L.append(f"- {zh}")
            L.append(f"- *EN: {esc(r['text'])}*")
            refs = r.get("references", [])
            if refs:
                L.append(f"- 引用：{', '.join(refs)}")
            L.append("")
        L.append("---")
        L.append("")

    out = os.path.join(DESKTOP, "ISO_26262-4_2018_CN.md")
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print(f"written: {out}")
    print(f"size: {os.path.getsize(out)} bytes")
    print(f"requirements: {len(reqs)}, missing translations: {len(missing)}")
    for m in missing:
        print("  MISSING:", m)


if __name__ == "__main__":
    main()
