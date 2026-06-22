"""Export unique mapped clauses into N batch files for parallel translation."""
import json
import os
import math

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))
BATCHDIR = os.path.join(DATA, "_translate_batches")
os.makedirs(BATCHDIR, exist_ok=True)

pool = {c["id"]: c for c in json.load(open(os.path.join(DATA, "_clause_pool.json"), encoding="utf-8"))}
mapping = json.load(open(os.path.join(DATA, "_mapping.json"), encoding="utf-8"))

mapped_ids = []
seen = set()
for ch in sorted(mapping, key=lambda x: int(x)):
    for cid in mapping[ch]:
        if cid not in seen:
            seen.add(cid)
            mapped_ids.append(cid)

# build translation input: id + english text only (keep small)
items = [{"id": cid, "en": pool[cid]["text"]} for cid in mapped_ids]

N = 16  # number of batches
size = math.ceil(len(items) / N)
for b in range(N):
    chunk = items[b * size:(b + 1) * size]
    if not chunk:
        continue
    json.dump(chunk, open(os.path.join(BATCHDIR, f"batch_{b:02d}.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=2)

print(f"unique mapped clauses to translate: {len(items)}")
print(f"batches written: {min(N, math.ceil(len(items)/size))} (~{size} each) -> {BATCHDIR}")
