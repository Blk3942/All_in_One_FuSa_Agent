"""Merge mapping + Chinese translations into ml_safety_standard_framework.json,
and emit the unreferenced-clauses JSON.

For each chapter, adds a `requirements` sub-section: a list of clause objects
  {requirement_id, source, source_clause, source_text_en, text_cn,
   statement_type, modal_verb, mapped_chapters}
Ordered by source standard then clause id for readability.

Also writes data/ml_safety_unreferenced_requirements.json containing every
extracted clause not referenced by any chapter, annotated with its source
standard + clause (and, for ASPICE, its process).
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))

pool = {c["id"]: c for c in json.load(open(os.path.join(DATA, "_clause_pool.json"), encoding="utf-8"))}
mapping = json.load(open(os.path.join(DATA, "_mapping.json"), encoding="utf-8"))
unref_ids = json.load(open(os.path.join(DATA, "_unreferenced.json"), encoding="utf-8"))

# load translations
import glob
zh = {}
for f in sorted(glob.glob(os.path.join(DATA, "_translate_batches", "zh_*.json"))):
    for it in json.load(open(f, encoding="utf-8")):
        zh[it["id"]] = it.get("zh", "").strip()

# reverse map: clause id -> sorted chapter list (for mapped_chapters field)
clause_chapters = {}
for ch, ids in mapping.items():
    for cid in ids:
        clause_chapters.setdefault(cid, set()).add(ch)


def source_label(c):
    """Human-readable source citation, e.g. 'ISO/PAS 8800:2024 第9.3.1条' or
    'Automotive SPICE 4.0 MLE.1.BP1'."""
    std = c["std"]
    ed = c["edition"]
    cid = c["clause_id"]
    if c["kind"] == "base_practice":
        return f"{std} {ed} {cid}"
    return f"{std}:{ed} 第{cid}条"


def clause_obj(cid):
    c = pool[cid]
    return {
        "requirement_id": cid,
        "source": source_label(c),
        "source_standard": f"{c['std']}:{c['edition']}" if c["kind"] != "base_practice" else f"{c['std']} {c['edition']}",
        "source_clause": c["clause_id"],
        "source_clause_path": c["clause_path"],
        "statement_type": c["statement_type"],
        "modal_verb": c["modal_verb"],
        "text_cn": zh.get(cid, ""),
        "source_text_en": c["text"],
        "mapped_chapters": sorted(clause_chapters.get(cid, []), key=lambda x: int(x)),
    }


def std_sort_key(cid):
    c = pool[cid]
    # group by standard name, then natural clause order
    nat = [int(t) if t.isdigit() else t for t in re.split(r"[.\#]", c["clause_id"])]
    return (c["std"], c["edition"], nat)


def main():
    fwpath = os.path.join(DATA, "ml_safety_standard_framework.json")
    fw = json.load(open(fwpath, encoding="utf-8"))

    for chap in fw["chapters"]:
        n = chap["chapter_number"]
        ids = sorted(set(mapping.get(n, [])), key=std_sort_key)
        reqs = [clause_obj(cid) for cid in ids]
        chap["requirements"] = {
            "description": f"本章节关联的需求条款（来自现有提取标准，共{len(reqs)}条；同一条款可被多个章节关联）。"
                           "每条给出来源标注、中文需求表述及英文原文。",
            "count": len(reqs),
            "clauses": reqs,
        }

    # metadata note about the requirements population
    fw.setdefault("metadata", {})
    fw["metadata"]["requirements_population"] = {
        "date": "2026-06-07",
        "method": "结构锚点(开发阶段/条款位置相似性) + 关键词内容相关性的多对多关联",
        "source_pool_size": len(pool),
        "mapped_unique_clauses": len(clause_chapters),
        "unreferenced_clauses": len(unref_ids),
        "multi_chapter_clauses": sum(1 for v in clause_chapters.values() if len(v) > 1),
        "translation_style_ref": "data/chinese_standard_translation_reference.json",
        "note": "中文条款基于英文原文按GB/T标准句式改写；权威措辞以官方标准为准，本文件仅用于内部参考与可追溯性索引。",
    }

    json.dump(fw, open(fwpath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"updated framework: {fwpath}")
    for chap in fw["chapters"]:
        print(f"  Ch{chap['chapter_number']} {chap['chapter_title'][:40]:40s} -> {chap['requirements']['count']} reqs")

    # ----- unreferenced JSON -----
    unref = []
    for cid in unref_ids:
        c = pool[cid]
        entry = {
            "requirement_id": cid,
            "source": source_label(c),
            "source_standard": f"{c['std']} {c['edition']}",
            "source_clause": c["clause_id"],
            "source_clause_path": c["clause_path"],
            "statement_type": c["statement_type"],
            "source_text_en": c["text"],
            "reason_not_referenced": "硬件工程(HWE)过程，超出ML软件安全标准范围" if c.get("process_id", "").startswith("HWE")
                                     else "未匹配到任何ML安全标准章节",
        }
        if c["kind"] == "base_practice":
            entry["aspice_process"] = c.get("process_id", "")
        unref.append(entry)

    unref_out = {
        "title": "ML安全标准未关联需求条款清单",
        "description": "以下为项目中已提取、但未被ML安全标准任何章节关联/引用的需求条款，"
                       "已标注其来源标准与章节。",
        "date": "2026-06-07",
        "count": len(unref),
        "note": "这些条款主要为硬件工程(HWE)过程，属于ML软件安全标准范围之外的内容。",
        "unreferenced_clauses": unref,
    }
    upath = os.path.join(DATA, "ml_safety_unreferenced_requirements.json")
    json.dump(unref_out, open(upath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"unreferenced JSON: {upath} ({len(unref)} clauses)")


if __name__ == "__main__":
    main()
