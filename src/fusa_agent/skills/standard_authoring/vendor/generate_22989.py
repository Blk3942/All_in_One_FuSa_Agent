"""Generate iso_iec_22989_2022.json from extracted PDF knowledge.
ISO/IEC 22989:2022 — AI concepts and terminology.
All text is paraphrased — authoritative wording is the official ISO/IEC 22989:2022.
"""
import fitz, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

STANDARD = "ISO/IEC 22989"
EDITION  = "2022"
PDF_PATH = r"C:\Users\ASUS\Desktop\StandardRef\ISO_IEC_22989\ISO IEC 22989-2022.pdf"

def src(cid, *path_segs):
    return {"standard": STANDARD, "edition": EDITION,
            "clause_path": list(path_segs), "clause_id": cid}

APPL = {"object_type": "process"}

# ── parse all 113 terms from Clause 3 ─────────────────────────────────────
def build_terminology(doc):
    full3 = "".join(doc[i].get_text() for i in range(8, 23))
    full3 = re.sub(r"ISO/IEC 22989:2022\(E\)\s*", "", full3)
    full3 = re.sub(r"©\s*ISO/IEC 2022[^\n]*\n", "", full3)
    full3 = re.sub(r"﻿", "", full3)

    parts = re.split(r"(?m)^(3\.\d+\.\d+)\s*\n", full3)
    raw = [(parts[i].strip(), parts[i+1].strip()) for i in range(1, len(parts), 2) if i+1 < len(parts)]

    GROUP = {
        "3.1": "Terms related to AI",
        "3.2": "Terms related to data",
        "3.3": "Terms related to machine learning",
        "3.4": "Terms related to neural networks",
        "3.5": "Terms related to trustworthiness",
        "3.6": "Terms related to natural language processing",
        "3.7": "Terms related to computer vision",
    }

    terms = []
    for cid, body in raw:
        grp = GROUP.get(".".join(cid.split(".")[:2]), "Terms and definitions")

        # split into name lines vs definition
        lines = body.split("\n")
        names, abbr = [], None
        for ln in lines:
            ln = ln.strip()
            if not ln:
                break
            if re.match(r"^(Note|NOTE|\[SOURCE|EXAMPLE|[a-z])", ln) and names:
                break
            m = re.match(r"^([A-Z]{2,8}(?:-[A-Z]{1,4})?)$", ln)
            if m:
                abbr = m.group(1)
            else:
                names.append(ln)

        term = names[0] if names else ""
        synonyms = names[1:] if len(names) > 1 else []

        # definition: after names block, strip context tag, up to first Note
        nb_len = sum(len(n)+1 for n in (names + ([abbr] if abbr else [])))
        rem = body[nb_len:].strip()
        rem = re.sub(r"^<[^>]+>\s*", "", rem)
        defn = re.split(r"\n(?:Note|NOTE|\[SOURCE|EXAMPLE)", rem)[0]
        defn = " ".join(defn.split())

        terms.append({
            "id":           f"ISO/IEC 22989:2022#{cid}",
            "source":       src(cid, "3 Terms and definitions", grp),
            "term":         term,
            "definition":   defn,
            "abbreviation": abbr,
            "synonyms":     synonyms,
            "see_also":     [],
        })

    # Clause 4 abbreviated terms
    abbrev_text = doc[23].get_text()
    for abbrv, full_form in re.findall(r"^([A-Z][A-Z0-9\-]+)\n([a-z][^\n]+)", abbrev_text, re.MULTILINE):
        terms.append({
            "id":           f"ISO/IEC 22989:2022#4-{abbrv}",
            "source":       src("4", "4 Abbreviated terms"),
            "term":         full_form.strip(),
            "definition":   "",
            "abbreviation": abbrv,
            "synonyms":     [],
            "see_also":     [],
        })
    return terms


# ── requirements (should-based, Clause 5.17 and 6.2) ──────────────────────
def build_requirements():
    return [
        {"id": "ISO/IEC 22989:2022#5.17",
         "source": src("5.17", "5 AI concepts", "5.17 Jurisdictional issues"),
         "text": ("Developers and manufacturers of AI systems should be aware that applicable legal requirements can vary between jurisdictions, including requirements for the collection, use and disposal of data. They should note applicable requirements during the preparation phase and develop plans for compliance, monitoring of compliance, and responding to changes in legal requirements."),
         "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
         "applicability": APPL, "references": [], "terms_used": ["artificial intelligence system"]},
        {"id": "ISO/IEC 22989:2022#6.2.2",
         "source": src("6.2.2", "6 AI system life cycle", "6.2 AI system life cycle stages and processes", "6.2.2 Inception"),
         "text": ("During inception: stakeholders should determine why the AI system is needed and assemble requirements spanning the full life cycle, ensuring requirements fulfil objectives and account for AI unpredictability; organisations should assess risks across the full life cycle and produce a risk treatment plan; organisations should identify potential harms and benefits (conferring with representative users) and refine discovered values into system requirements; stakeholders should record data provenance, validity of sources, risk mitigation efforts, processes and decisions for accountability; stakeholders should forecast life cycle costs and determine required resources for each stage."),
         "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
         "applicability": {"object_type": "process", "lifecycle_phase": "inception"},
         "references": ["ISO/IEC 23894"], "terms_used": ["artificial intelligence system", "life cycle"]},
        {"id": "ISO/IEC 22989:2022#6.2.3",
         "source": src("6.2.3", "6 AI system life cycle", "6.2 AI system life cycle stages and processes", "6.2.3 Design and development"),
         "text": ("During design and development: stakeholders should ensure the AI system fulfils original objectives, requirements and targets identified in inception; stakeholders should determine and document the overall architecture; organisations should implement the processes and controls described in the risk treatment plan."),
         "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
         "applicability": {"object_type": "process", "lifecycle_phase": "design and development"},
         "references": ["ISO/IEC 23894"], "terms_used": ["artificial intelligence system", "training data"]},
        {"id": "ISO/IEC 22989:2022#6.2.4",
         "source": src("6.2.4", "6 AI system life cycle", "6.2 AI system life cycle stages and processes", "6.2.4 Verification and Validation"),
         "text": ("During verification and validation: organisations should review test and validation results to be aware of events and conditions leading to risks according to the risk treatment plan."),
         "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
         "applicability": {"object_type": "process", "lifecycle_phase": "verification and validation"},
         "references": ["ISO/IEC 23894"], "terms_used": ["verification", "validation", "artificial intelligence system"]},
        {"id": "ISO/IEC 22989:2022#6.2.5",
         "source": src("6.2.5", "6 AI system life cycle", "6.2 AI system life cycle stages and processes", "6.2.5 Deployment"),
         "text": ("During deployment: organisations should review and improve processes and controls for risk management and potentially update the risk treatment plan."),
         "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
         "applicability": {"object_type": "process", "lifecycle_phase": "deployment"},
         "references": ["ISO/IEC 23894"], "terms_used": ["artificial intelligence system"]},
        {"id": "ISO/IEC 22989:2022#6.2.6",
         "source": src("6.2.6", "6 AI system life cycle", "6.2 AI system life cycle stages and processes", "6.2.6 Operation and monitoring"),
         "text": ("During operation and monitoring: organisations should monitor AI systems to assure and improve the quality and effectiveness of the risk management process."),
         "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
         "applicability": {"object_type": "process", "lifecycle_phase": "operation and monitoring"},
         "references": ["ISO/IEC 23894"], "terms_used": ["artificial intelligence system"]},
        {"id": "ISO/IEC 22989:2022#6.2.7",
         "source": src("6.2.7", "6 AI system life cycle", "6.2 AI system life cycle stages and processes", "6.2.7 Continuous validation"),
         "text": ("Continuous validation should also be used to enable continuous improvement of risk management processes."),
         "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
         "applicability": {"object_type": "process", "lifecycle_phase": "continuous validation"},
         "references": ["ISO/IEC 23894"], "terms_used": ["continuous learning"]},
        {"id": "ISO/IEC 22989:2022#6.2.8",
         "source": src("6.2.8", "6 AI system life cycle", "6.2 AI system life cycle stages and processes", "6.2.8 Re-evaluation"),
         "text": ("During re-evaluation: results of the system in operation should be evaluated and assessed against the objectives and identified risks; organisations should monitor events and conditions leading to risks as described in the risk treatment plan."),
         "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
         "applicability": {"object_type": "process", "lifecycle_phase": "re-evaluation"},
         "references": ["ISO/IEC 23894"], "terms_used": ["artificial intelligence system"]},
    ]


# ── informative (Clause 5 concepts + Clause 6-9 architecture) ─────────────
def build_informative():
    return [
        {"id": "ISO/IEC 22989:2022#5.1",
         "source": src("5.1", "5 AI concepts", "5.1 General"),
         "text": ("AI systems share features that distinguish them from conventional systems: interactive (inputs from sensors or human interaction, outputs to actuators or humans); contextual (drawing on multiple structured and unstructured sources); oversight-variable (operating with varying degrees of human control); and adaptive (some systems utilise dynamic real-time data and retrain on new data)."),
         "statement_type": "note", "content_type": "informative",
         "related_requirements": [], "terms_used": ["artificial intelligence system"]},
        {"id": "ISO/IEC 22989:2022#5.2",
         "source": src("5.2", "5 AI concepts", "5.2 From strong and weak AI to general and narrow AI"),
         "text": ("Narrow AI solves defined tasks for a specific problem; general AI (AGI) addresses a broad range of tasks. All current AI systems are narrow. Weak AI processes symbols without understanding; strong AI truly understands. These philosophical distinctions are mostly irrelevant to AI practitioners."),
         "statement_type": "rationale", "content_type": "informative",
         "related_requirements": [], "terms_used": ["general AI", "narrow AI"]},
        {"id": "ISO/IEC 22989:2022#5.11",
         "source": src("5.11", "5 AI concepts", "5.11 Machine learning concepts"),
         "text": ("Machine learning paradigms: supervised (labelled data), unsupervised (unlabelled data), semi-supervised (both), reinforcement (reward signals from environment), transfer (knowledge from one domain applied to another). Training data should represent the target; validation data tunes hyperparameters; test data provides unbiased final evaluation. Retraining updates a trained model with new data. Common ML algorithms include neural networks, Bayesian networks, decision trees and SVMs."),
         "statement_type": "note", "content_type": "informative",
         "related_requirements": [], "terms_used": ["machine learning", "supervised learning", "unsupervised learning", "reinforcement learning", "training data", "validation data", "test data", "hyperparameter"]},
        {"id": "ISO/IEC 22989:2022#5.15",
         "source": src("5.15", "5 AI concepts", "5.15 Trustworthiness"),
         "text": ("AI trustworthiness characteristics: robustness (performance under any circumstances); reliability (consistent correct outputs during operation, supported by backup/fault tolerance); resilience (recovery from incidents, degraded operation may be acceptable); controllability (external agent can intervene, control hierarchy must be defined); explainability (important decision factors expressible in human-understandable terms, easier for rule-based/decision-tree than deep neural networks); predictability (reliable objective assumptions about output, statistical guarantees preferred over subjective human prediction); transparency (appropriate system information — goals, limitations, design choices, data sources — available to relevant stakeholders); bias and fairness (some bias is essential for ML; unwanted bias from human cognition, data or engineering should be detected and mitigated)."),
         "statement_type": "note", "content_type": "informative",
         "related_requirements": [], "terms_used": ["trustworthiness", "robustness", "reliability", "resilience", "controllability", "explainability", "predictability", "transparency", "bias"]},
        {"id": "ISO/IEC 22989:2022#5.16",
         "source": src("5.16", "5 AI concepts", "5.16 AI verification and validation"),
         "text": ("Verification confirms a system was built correctly and fulfils specified requirements. Validation confirms requirements for a specific intended use are fulfilled. Systems range from: completely verifiable; partially verifiable and partially validatable; unverifiable but validatable; unverifiable and partially validatable; to unverifiable and unvalidatable. The verifiability/validatability class is a key AI system characterisation."),
         "statement_type": "note", "content_type": "informative",
         "related_requirements": ["ISO/IEC 22989:2022#6.2.4"],
         "terms_used": ["verification", "validation", "artificial intelligence system"]},
        {"id": "ISO/IEC 22989:2022#5.18",
         "source": src("5.18", "5 AI concepts", "5.18 Societal impact"),
         "text": ("AI risk level is determined by: type of action space (recommendations vs direct action); presence/type of external supervision (automated or manual); ethical relevance of the task/domain; transparency of decisions; and degree of automation. Low risk: recommendations only, no ethical relevance. High risk: direct impact on human lives, no supervision, opaque decision-making. Domain-specific legal requirements and standards can impose additional constraints."),
         "statement_type": "note", "content_type": "informative",
         "related_requirements": [], "terms_used": ["artificial intelligence system"]},
        {"id": "ISO/IEC 22989:2022#5.19",
         "source": src("5.19", "5 AI concepts", "5.19 AI stakeholder roles"),
         "text": ("AI stakeholder roles: AI provider (provides AI system to customer); AI producer (designs and builds AI systems); AI customer (acquires AI systems for deployment); AI partner (provides services/resources to producers); AI subject (individual or group affected by AI outputs); relevant authorities (regulatory or oversight power over AI). An organization can hold multiple roles simultaneously."),
         "statement_type": "note", "content_type": "informative",
         "related_requirements": [], "terms_used": ["artificial intelligence system"]},
        {"id": "ISO/IEC 22989:2022#6.1",
         "source": src("6.1", "6 AI system life cycle", "6.1 AI system life cycle model"),
         "text": ("AI system life cycle stages: Inception (feasibility, risk assessment, requirements); Design and development (architecture, code, training data, risk treatment); Verification and validation (testing, acceptance); Deployment (release to target environment); Operation and monitoring (running, repair, update, support); Continuous validation (for systems with continuous learning); Re-evaluation (assess results, refine objectives/requirements); Retirement (decommission or replace). AI development is more iterative than conventional systems — operational experience is typically needed to meet objectives."),
         "statement_type": "rationale", "content_type": "informative",
         "related_requirements": ["ISO/IEC 22989:2022#6.2.2"],
         "terms_used": ["artificial intelligence system", "life cycle", "continuous learning", "training data"]},
        {"id": "ISO/IEC 22989:2022#7",
         "source": src("7", "7 AI system functional overview"),
         "text": ("Functionally, an AI system processes data and information, applies knowledge and learning to generate predictions, decisions and actions. Primary output is a prediction; decisions and actions can follow. Knowledge is encoded in models via training. AI systems may use specialised hardware (GPU, TPU, NPU, FPGA, ASIC) and can be deployed in cloud or edge environments."),
         "statement_type": "note", "content_type": "informative",
         "related_requirements": [], "terms_used": ["artificial intelligence system", "machine learning model", "training", "inference", "prediction"]},
        {"id": "ISO/IEC 22989:2022#9",
         "source": src("9", "9 Fields of AI"),
         "text": ("Key AI application fields: computer vision and image recognition (classifying objects/patterns in images/video); natural language processing (understanding and generating human language — including NLU, NLG, NER, sentiment analysis, machine translation, speech recognition/synthesis, OCR); data mining (extracting patterns from large datasets); planning (composing action sequences to achieve goals); plus cross-cutting applications such as fraud detection, autonomous vehicles and predictive maintenance."),
         "statement_type": "note", "content_type": "informative",
         "related_requirements": [], "terms_used": ["computer vision", "natural language processing", "data mining", "planning"]},
    ]


# ── main ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    doc = fitz.open(PDF_PATH)
    terminology  = build_terminology(doc)
    requirements = build_requirements()
    informative  = build_informative()

    payload = {
        "standard": STANDARD,
        "edition":  EDITION,
        "title":    "Information technology — Artificial intelligence — Artificial intelligence concepts and terminology",
        "note":     "Part establishes AI terminology (Clause 3: 113 terms across 7 categories + Clause 4 abbreviations) and describes AI concepts (Clauses 5-10). requirements capture should-clauses from the lifecycle (Clause 6.2) and jurisdictional guidance (5.17); informative covers conceptual explanations. text is paraphrased for internal indexing; authoritative wording is the official ISO/IEC 22989:2022.",
        "requirements":      requirements,
        "informative":       informative,
        "terminology":       terminology,
        "drafting_patterns": [],
    }

    out = Path(__file__).resolve().parents[1] / "data" / "standards" / "iso_iec_22989_2022.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Wrote {out.name}  ({out.stat().st_size // 1024}KB)")
    print(f"  requirements: {len(requirements)}")
    print(f"  informative:  {len(informative)}")
    print(f"  terminology:  {len(terminology)}")
