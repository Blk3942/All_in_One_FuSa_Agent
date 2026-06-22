"""Map extracted clauses (data/_clause_pool.json) onto the 9 ML-safety chapters.

Mapping is many-to-many and uses two complementary strategies (per user req):
  A) Structural anchors  -> by development-phase / clause-position similarity.
     Backed by the framework's own iso_pas_8800_reference and aspice_processes.
  B) Keyword cross-mapping -> by content relevance to a chapter's title/objectives.
     Lets a clause additionally attach to chapters its text clearly concerns.

Output:
  data/_mapping.json      -> {chapter_number: [clause_id, ...]}
  data/_unreferenced.json -> [clause_id, ...] not mapped anywhere
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))

pool = json.load(open(os.path.join(DATA, "_clause_pool.json"), encoding="utf-8"))

# ---- A) Structural anchors -------------------------------------------------
# (standard, leading clause number) -> set of chapter numbers
# Leading number parsed from clause_path[0] (e.g. "7 AI safety management" -> 7)
STRUCT = {
    # ISO/PAS 8800 — framework backbone (Clauses 7-15)
    ("ISO/PAS 8800", "5"): {"1"},
    ("ISO/PAS 8800", "7"): {"1"},
    ("ISO/PAS 8800", "8"): {"2"},
    ("ISO/PAS 8800", "9"): {"3"},
    ("ISO/PAS 8800", "10"): {"4", "5"},
    ("ISO/PAS 8800", "11"): {"8", "5"},
    ("ISO/PAS 8800", "12"): {"6"},
    ("ISO/PAS 8800", "13"): {"4", "5"},
    ("ISO/PAS 8800", "14"): {"7"},
    ("ISO/PAS 8800", "15"): {"9"},
    # ISO 26262-2 — functional safety management
    ("ISO 26262-2", "4"): {"1"},
    ("ISO 26262-2", "5"): {"1"},
    ("ISO 26262-2", "6"): {"1"},
    ("ISO 26262-2", "7"): {"1", "7"},
    # ISO 26262-3 — concept phase
    ("ISO 26262-3", "4"): {"1"},
    ("ISO 26262-3", "5"): {"3"},
    ("ISO 26262-3", "6"): {"1", "3"},
    ("ISO 26262-3", "7"): {"3", "4"},
    # ISO 26262-4 — system level
    ("ISO 26262-4", "4"): {"1"},
    ("ISO 26262-4", "6"): {"4"},
    ("ISO 26262-4", "7"): {"6"},
    ("ISO 26262-4", "8"): {"6"},
    # ISO 26262-6 — software level
    ("ISO 26262-6", "5"): {"1", "4"},
    ("ISO 26262-6", "6"): {"3"},
    ("ISO 26262-6", "7"): {"4"},
    ("ISO 26262-6", "8"): {"5"},
    ("ISO 26262-6", "9"): {"6"},
    ("ISO 26262-6", "10"): {"6"},
    ("ISO 26262-6", "11"): {"6"},
    # ISO/IEC 22989 — AI concepts & lifecycle
    ("ISO/IEC 22989", "5"): {"1"},
    ("ISO/IEC 22989", "6"): {"1", "3", "7"},
    # ISO/IEC 5259 series — data quality (Chapter 8); governance also Ch1
    ("ISO/IEC 5259-2", "5"): {"8"},
    ("ISO/IEC 5259-2", "6"): {"8"},
    ("ISO/IEC 5259-2", "8"): {"8"},
    ("ISO/IEC 5259-3", "5"): {"8"},
    ("ISO/IEC 5259-3", "6"): {"8"},
    ("ISO/IEC 5259-3", "7"): {"8"},
    ("ISO/IEC 5259-3", "8"): {"8"},
    ("ISO/IEC 5259-3", "9"): {"8"},
    ("ISO/IEC 5259-3", "10"): {"8", "9"},
    ("ISO/IEC 5259-3", "11"): {"8"},
    ("ISO/IEC 5259-3", "12"): {"8"},
    ("ISO/IEC 5259-4", "5"): {"8"},
    ("ISO/IEC 5259-4", "6"): {"8"},
    ("ISO/IEC 5259-4", "7"): {"8"},
    ("ISO/IEC 5259-4", "8"): {"8"},
    ("ISO/IEC 5259-5", "6"): {"8", "1"},
    ("ISO/IEC 5259-5", "7"): {"1", "8"},
    ("ISO/IEC 5259-5", "8"): {"1", "8"},
    # ISO/IEC TS 22440-1 — AI functional safety
    ("ISO/IEC TS 22440-1", "5"): {"1"},
    ("ISO/IEC TS 22440-1", "6"): {"4", "9"},
    ("ISO/IEC TS 22440-1", "7"): {"1", "7"},
    ("ISO/IEC TS 22440-1", "8"): {"4", "5"},
    ("ISO/IEC TS 22440-1", "9"): {"4", "5"},
    ("ISO/IEC TS 22440-1", "10"): {"6", "7"},
}

# ASPICE base-practice process -> chapters (declared aspice_processes + phase sims)
ASPICE = {
    "SWE.1": {"3"},
    "SWE.2": {"4"},
    "SWE.5": {"6"},
    "SWE.6": {"6"},
    "MLE.1": {"3", "5"},
    "MLE.2": {"4", "5"},
    "MLE.3": {"5"},
    "MLE.4": {"6"},
    "SUP.11": {"8"},
    "SUP.8": {"1", "9"},
    # phase-similarity mapping for supporting / system / management processes
    "SYS.1": {"3"},          # requirements elicitation
    "SYS.2": {"3"},          # system requirements analysis
    "SYS.3": {"4"},          # system architectural design
    "SYS.4": {"6"},          # system integration & integration verification
    "SYS.5": {"6"},          # system verification
    "SWE.3": {"5"},          # detailed design & unit construction
    "SWE.4": {"6"},          # software unit verification
    "VAL.1": {"6"},          # validation
    "MAN.3": {"1"},          # project management
    "MAN.5": {"1"},          # risk management
    "MAN.6": {"1"},          # measurement
    "PIM.3": {"1"},          # process improvement
    "ACQ.4": {"1"},          # supplier monitoring (supply chain governance)
    "SPL.2": {"7"},          # product release
    "REU.2": {"1"},          # management of products for reuse
    "SUP.1": {"1", "8"},     # quality assurance
    "SUP.9": {"7"},          # problem resolution management
    "SUP.10": {"1", "7"},    # change request management
    # HWE.* (hardware engineering) intentionally omitted -> genuinely
    # out of scope for an ML software-safety standard; tracked as unreferenced.
}

# ---- B) Keyword cross-mapping ---------------------------------------------
# substring (lowercase) -> chapters. Distinctive terms only, to add genuine
# cross-references without flooding. Requires >=KW_THRESHOLD distinct hits.
KW = {
    "1": ["safety management", "safety plan", "safety lifecycle", "overall safety",
           "project-dependent", "competence management", "governance", "oversight",
           "safety culture", "confirmation measure", "tailoring", "quality management"],
    "2": ["assurance argument", "safety case", "assurance claim", "structured argument",
           "residual risk", "demonstrate that the safety", "body of evidence"],
    "3": ["safety requirement", "requirements specification", "operational design domain",
           "odd", "input space", "specify the", "requirements analysis", "consistency of"],
    "4": ["architectur", "architectural design", "decompos", "single point of failure",
           "error propagation", "fallback", "redundancy", "supervisory", "fmea",
           "fault tree", "safe state", "architectural measure"],
    "5": ["training", "trained model", "hyperparameter", "overfitt", "underfitt",
           "adversarial", "gradient", "reproducib", "model selection", "robustness",
           "spurious correlation", "uncertainty calibration", "ensemble"],
    "6": ["verification", "validation", "test case", "test dataset", "test coverage",
           "integration test", "pass/fail", "boundary value", "equivalence class"],
    "7": ["during operation", "monitoring", "data drift", "concept drift",
           "out-of-distribution", "field data", "post-deployment", "retrain",
           "continuous learning", "decommission", "in the field"],
    "8": ["dataset", "data quality", "data collection", "labelling", "labeling",
           "annotation", "provenance", "lineage", "preprocessing", "augmentation",
           "representativ", "completeness", "data lifecycle", "data governance"],
    "9": ["software tool", "tool qualification", "tool confidence", "toolchain",
           "ai-based tool", "development framework", "tool impact"],
}
KW_THRESHOLD = 2  # need >=2 distinct keyword hits to add a chapter via keywords


def leading_num(clause_path):
    if not clause_path:
        return ""
    m = re.match(r"\s*(\d+)", str(clause_path[0]))
    return m.group(1) if m else ""


def map_clause(c):
    chapters = set()
    std = c["std"]
    # A) structural anchors
    if c["kind"] == "base_practice":
        pid = c.get("process_id", "")
        chapters |= ASPICE.get(pid, set())
    else:
        num = leading_num(c["clause_path"])
        chapters |= STRUCT.get((std, num), set())
    # B) keyword cross-mapping
    text = c["text"].lower()
    for ch, kws in KW.items():
        hits = sum(1 for k in kws if k in text)
        if hits >= KW_THRESHOLD:
            chapters.add(ch)
    return chapters


def main():
    mapping = {str(i): [] for i in range(1, 10)}
    unref = []
    stats = {}
    for c in pool:
        chs = map_clause(c)
        if not chs:
            unref.append(c["id"])
            continue
        for ch in chs:
            mapping[ch].append(c["id"])
        stats[c["id"]] = sorted(chs, key=lambda x: int(x))

    json.dump(mapping, open(os.path.join(DATA, "_mapping.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(unref, open(os.path.join(DATA, "_unreferenced.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=2)

    print("=== mapped clauses per chapter ===")
    for ch in sorted(mapping, key=lambda x: int(x)):
        print(f"  Ch{ch}: {len(mapping[ch])}")
    mapped_unique = len(stats)
    print(f"unique mapped clauses: {mapped_unique}")
    print(f"unreferenced clauses : {len(unref)}")
    print(f"total                : {len(pool)}")
    # multi-chapter count
    multi = sum(1 for v in stats.values() if len(v) > 1)
    print(f"clauses in >1 chapter: {multi}")


if __name__ == "__main__":
    main()
