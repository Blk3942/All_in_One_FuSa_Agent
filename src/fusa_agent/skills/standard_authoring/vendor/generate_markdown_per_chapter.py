"""Export each ML-safety chapter as a separate Markdown file into
C:\\Users\\ASUS\\Desktop\\ML_Safety_Standard\\.

Each file mirrors the single-doc layout for one chapter: objectives,
reference, and associated requirement clauses grouped by source standard,
with Chinese requirement + English source text.
"""
import json
import os
import re
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))
OUTDIR = r"C:\Users\ASUS\Desktop\ML_Safety_Standard"
os.makedirs(OUTDIR, exist_ok=True)

fw = json.load(open(os.path.join(DATA, "ml_safety_standard_framework.json"), encoding="utf-8"))


def esc(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def safe_name(s):
    s = re.sub(r"[^\w\s-]", "", s).strip().replace(" ", "_")
    return s[:60]


def chapter_md(ch):
    L = []
    asp = ", ".join(ch.get("aspice_processes", []))
    head = f"# {ch['chapter_number']}. {ch['chapter_title']}"
    if asp:
        head += f"  (ASPICE: {asp})"
    L.append(head)
    L.append("")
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
    reqs = ch["requirements"]["clauses"]
    L.append(f"## 关联需求条款（共 {len(reqs)} 条）")
    L.append("")
    groups = OrderedDict()
    for r in reqs:
        groups.setdefault(r["source_standard"], []).append(r)
    for std, items in groups.items():
        L.append(f"### 来源：{std}（{len(items)} 条）")
        L.append("")
        for i, r in enumerate(items, 1):
            others = [c for c in r["mapped_chapters"] if c != ch["chapter_number"]]
            xref = f"（亦关联第 {', '.join(others)} 章）" if others else ""
            L.append(f"{i}. **{r['source']}**{xref}")
            L.append(f"   - {r['text_cn']}")
            L.append(f"   - *EN: {esc(r['source_text_en'])}*")
        L.append("")
    return "\n".join(L)


def main():
    written = []
    for ch in fw["chapters"]:
        n = ch["chapter_number"]
        fname = f"Ch{int(n):02d}_{safe_name(ch['chapter_title'])}.md"
        path = os.path.join(OUTDIR, fname)
        open(path, "w", encoding="utf-8").write(chapter_md(ch))
        written.append((fname, ch["requirements"]["count"]))

    # index file
    idx = ["# ML 安全标准 — 分章节需求文档索引", "",
           "本目录下每个章节单独成文，含目标、关联需求条款（中文+英文原文）。", "",
           "| 章节 | 文件 | 关联需求数 |", "|------|------|-----------|"]
    for ch in fw["chapters"]:
        n = ch["chapter_number"]
        fname = f"Ch{int(n):02d}_{safe_name(ch['chapter_title'])}.md"
        idx.append(f"| {n}. {ch['chapter_title']} | [{fname}]({fname}) | {ch['requirements']['count']} |")
    open(os.path.join(OUTDIR, "00_INDEX.md"), "w", encoding="utf-8").write("\n".join(idx))

    print(f"output dir: {OUTDIR}")
    for fname, cnt in written:
        print(f"  {fname}  ({cnt} reqs)")
    print("  00_INDEX.md")


if __name__ == "__main__":
    main()
