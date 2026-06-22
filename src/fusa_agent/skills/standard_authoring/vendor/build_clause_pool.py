"""Build a normalized master pool of all extracted clauses.

Sources:
- Formal `requirements` lists in each standard JSON (ISO 26262, ISO/PAS 8800,
  ISO/IEC TS 22440-1, ISO/IEC 5259 series, ISO/IEC 22989).
- ASPICE 4.0 `base_practices` (treated as process requirement clauses).

Output: data/_clause_pool.json  ->  list of {id, std, edition, clause_id,
clause_path, text, statement_type, modal_verb}
"""
import json
import glob
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))
STD = os.path.join(DATA, "standards")


def short_std(name: str) -> str:
    return name.strip()


def build():
    pool = []
    for f in sorted(glob.glob(os.path.join(STD, "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        std = d.get("standard", os.path.basename(f))
        edition = str(d.get("edition", ""))

        # 1) formal requirements
        for r in d.get("requirements", []) or []:
            if not isinstance(r, dict):
                continue
            src = r.get("source", {})
            pool.append({
                "id": r.get("id"),
                "std": short_std(std),
                "edition": edition,
                "clause_id": src.get("clause_id", ""),
                "clause_path": src.get("clause_path", []),
                "text": (r.get("text") or "").strip(),
                "statement_type": r.get("statement_type", "requirement"),
                "modal_verb": r.get("modal_verb", ""),
                "kind": "requirement",
            })

        # 2) ASPICE base practices
        for bp in d.get("base_practices", []) or []:
            if not isinstance(bp, dict):
                continue
            pid = bp.get("process_id", "")
            pool.append({
                "id": f"{std} {edition}#{bp.get('id')}",
                "std": short_std(std),
                "edition": edition,
                "clause_id": bp.get("id", ""),
                "clause_path": [pid, bp.get("title", "")],
                "text": (bp.get("text") or "").strip(),
                "statement_type": "base_practice",
                "modal_verb": "shall",
                "kind": "base_practice",
                "process_id": pid,
            })

    # de-dup by id
    seen = {}
    for c in pool:
        if c["id"] and c["text"]:
            seen[c["id"]] = c
    out = list(seen.values())
    return out


if __name__ == "__main__":
    pool = build()
    outpath = os.path.join(DATA, "_clause_pool.json")
    json.dump(pool, open(outpath, "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"clauses: {len(pool)}")
    print(f"written: {outpath}")
    # quick breakdown
    from collections import Counter
    c = Counter(x["std"] for x in pool)
    for k, v in sorted(c.items()):
        print(f"  {k:24s} {v}")
