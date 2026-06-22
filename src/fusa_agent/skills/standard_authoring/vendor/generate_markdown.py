"""Generate a Markdown document from the updated framework JSON and save it to
the user's Desktop.

Layout per chapter:
  ## {n}. {title}  (ASPICE: ...)
  **目标 / Objectives** (bullet list)
  **关联需求条款 (N条)** -> grouped by source standard, each item shows the
  Chinese requirement, source citation, and mapped chapters.
"""
import json
import os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")

fw = json.load(open(os.path.join(DATA, "ml_safety_standard_framework.json"), encoding="utf-8"))


def esc(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def main():
    L = []
    L.append(f"# {fw.get('title','ML Safety Standard')}（含正文需求）")
    L.append("")
    L.append(f"> {fw.get('note','')}")
    L.append("")
    meta = fw.get("metadata", {}).get("requirements_population", {})
    L.append("## 需求填充说明")
    L.append("")
    L.append(f"- 关联方法：{meta.get('method','')}")
    L.append(f"- 提取条款总数（需求池）：{meta.get('source_pool_size','')}")
    L.append(f"- 已关联唯一条款数：{meta.get('mapped_unique_clauses','')}")
    L.append(f"- 被多个章节关联的条款数：{meta.get('multi_chapter_clauses','')}")
    L.append(f"- 未关联条款数：{meta.get('unreferenced_clauses','')}（见 `ml_safety_unreferenced_requirements.json`）")
    L.append(f"- 中文表述参考：{meta.get('translation_style_ref','')}")
    L.append(f"- 说明：{meta.get('note','')}")
    L.append("")
    # chapter summary table
    L.append("### 各章节关联需求数量")
    L.append("")
    L.append("| 章节 | 标题 | ASPICE | 关联需求数 |")
    L.append("|------|------|--------|-----------|")
    for ch in fw["chapters"]:
        asp = ", ".join(ch.get("aspice_processes", [])) or "-"
        L.append(f"| {ch['chapter_number']} | {esc(ch['chapter_title'])} | {asp} | {ch['requirements']['count']} |")
    L.append("")
    L.append("---")
    L.append("")

    for ch in fw["chapters"]:
        asp = ", ".join(ch.get("aspice_processes", []))
        head = f"## {ch['chapter_number']}. {ch['chapter_title']}"
        if asp:
            head += f"  (ASPICE: {asp})"
        L.append(head)
        L.append("")
        # objectives
        L.append("**目标 / Objectives**")
        L.append("")
        for o in ch.get("objectives", []):
            stripped = o.strip()
            if o.startswith("  -") or o.startswith("  "):
                L.append(f"    - {stripped.lstrip('- ').strip()}")
            else:
                L.append(f"- {stripped}")
        L.append("")
        ref = ch.get("iso_pas_8800_reference")
        if ref:
            L.append(f"*参考：ISO/PAS 8800 {ref}*")
            L.append("")
        # requirements grouped by source standard
        reqs = ch["requirements"]["clauses"]
        L.append(f"### 关联需求条款（共 {len(reqs)} 条）")
        L.append("")
        groups = OrderedDict()
        for r in reqs:
            groups.setdefault(r["source_standard"], []).append(r)
        for std, items in groups.items():
            L.append(f"#### 来源：{std}（{len(items)} 条）")
            L.append("")
            for i, r in enumerate(items, 1):
                others = [c for c in r["mapped_chapters"] if c != ch["chapter_number"]]
                xref = f"（亦关联第 {', '.join(others)} 章）" if others else ""
                L.append(f"{i}. **{r['source']}**{xref}")
                L.append(f"   - {r['text_cn']}")
                L.append(f"   - *EN: {esc(r['source_text_en'])}*")
            L.append("")
        L.append("---")
        L.append("")

    out = os.path.join(DESKTOP, "ML_Safety_Standard_With_Requirements_CN.md")
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print(f"written: {out}")
    print(f"size: {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
