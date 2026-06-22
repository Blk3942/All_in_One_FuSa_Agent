"""Consolidate all EU AI Act extraction fragments into data/standards/eu_ai_act_2024.json
following the project's standard JSON schema.

- terminology  <- out_P1_defs.json (term/definition objects)
- requirements <- all other out_*.json (requirement/prohibition/work_product objects)
  separated into requirements + classification_rules (Annex III, Art.6/7) for clarity.
De-dupes by id (later files win), sorts by article/annex natural order.
"""
import json
import os
import re
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))
FRAG = os.path.join(DATA, "_euaiact_frag")
OUT = os.path.join(DATA, "standards", "eu_ai_act_2024.json")


def load(name):
    p = os.path.join(FRAG, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []


def natural_key(cid):
    """Sort key for clause ids like Art.10(2), Art.5(1)(a), AnnexIII.1."""
    # annex after articles
    m = re.match(r"Art\.(\d+)(.*)", cid)
    if m:
        art = int(m.group(1))
        rest = m.group(2)
        sub = [int(x) if x.isdigit() else x for x in re.findall(r"\d+|[a-z]+", rest)]
        return (0, art, sub)
    m = re.match(r"Annex([IVX]+)\.(\d+)", cid)
    if m:
        roman = {"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,"VII":7,"VIII":8,
                 "IX":9,"X":10,"XI":11,"XII":12,"XIII":13}.get(m.group(1), 99)
        return (1, roman, [int(m.group(2))])
    return (2, 0, [cid])


def clause_id_of(obj):
    return obj.get("source", {}).get("clause_id", obj.get("id", ""))


def main():
    # terminology
    terms = load("out_P1_defs.json")

    # all requirement-like fragments
    req_files = ["out_P0.json", "out_P1_oblig.json", "out_R_art16.json",
                 "out_R_art22_25.json", "out_P2.json", "out_P3.json",
                 "out_R_annexIV.json"]
    class_files = ["out_R_class.json", "out_R_annexIII.json"]

    reqs = {}
    for f in req_files:
        for o in load(f):
            reqs[o["id"]] = o
    classification = {}
    for f in class_files:
        for o in load(f):
            classification[o["id"]] = o

    reqs_list = sorted(reqs.values(), key=lambda o: natural_key(clause_id_of(o)))
    class_list = sorted(classification.values(), key=lambda o: natural_key(clause_id_of(o)))
    terms_list = sorted(terms, key=lambda o: natural_key(clause_id_of(o)))

    doc = {
        "standard": "EU AI Act",
        "edition": "Regulation (EU) 2024/1689",
        "title": "Regulation (EU) 2024/1689 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act)",
        "note": "欧盟人工智能法案，强制性法规（2024-06-13 通过，2024-07-12 公布）。"
                "提取范围 P0–P4：高风险AI系统技术要求(Art.8–15)、定义(Art.3)、禁止行为与分类(Art.5–7+Annex III)、"
                "提供者/部署者/进口商/分销商义务(Art.16–27)、通用目的AI模型(Art.51–55)、上市后监测(Art.72–73)、"
                "技术文档(Annex IV)。每条含英文原文与中文参考译文；权威文本以欧盟官方公报为准。",
        "source_pdf": "EU AI ACT_EN.pdf (Official Journal, pdftotext -layout)",
        "requirements": reqs_list,
        "classification_rules": class_list,
        "terminology": terms_list,
        "informative": [],
        "metadata": {
            "extraction_date": "2026-06-07",
            "schema_note": "复用项目标准schema；因法规特性，applicability 用 actor + ai_category 替代 asil，"
                           "并新增 classification_rules 顶层数组承载 Art.5–7 与 Annex III 的分级内容。",
            "counts": {
                "requirements": len(reqs_list),
                "classification_rules": len(class_list),
                "terminology": len(terms_list),
            },
            "actors": ["provider", "deployer", "importer", "distributor",
                       "authorised_representative", "operator"],
            "ai_categories": ["prohibited", "high-risk", "GPAI",
                              "GPAI-systemic-risk", "limited"],
        },
    }
    json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    total = len(reqs_list) + len(class_list) + len(terms_list)
    print(f"written: {OUT}")
    print(f"  requirements        : {len(reqs_list)}")
    print(f"  classification_rules: {len(class_list)}")
    print(f"  terminology         : {len(terms_list)}")
    print(f"  TOTAL structured items: {total}")
    # coverage report
    arts = sorted({re.match(r'Art\.(\d+)', clause_id_of(o)).group(1)
                   for o in reqs_list + class_list
                   if re.match(r'Art\.(\d+)', clause_id_of(o))}, key=int)
    print("  articles covered:", ", ".join(arts))


if __name__ == "__main__":
    main()
