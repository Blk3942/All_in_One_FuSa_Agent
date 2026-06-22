"""Generate iso_iec_5259-5_2025.json from extracted PDF knowledge.
All text is paraphrased — authoritative wording is the official ISO/IEC 5259-5:2025.
"""
import json, sys
sys.path.insert(0, "src")
from pathlib import Path

STANDARD = "ISO/IEC 5259-5"
EDITION = "2025"
TITLE = (
    "Artificial intelligence — Data quality for analytics and machine learning (ML) — "
    "Part 5: Data quality governance framework"
)
NOTE = (
    "Part 5 定义数据质量治理框架，供组织治理机构指导和监督数据质量管理实施。"
    "requirements 收录 Clause 6/7/8 的 should(recommendation) 条款（治理机构与管理层职责）；"
    "informative 包含治理框架组件说明、指导原则与战略规划指南；"
    "术语(3.1–3.12)与缩略语(Clause 4)收入 terminology。"
    "text 为面向内部索引的凝练改写，权威措辞以官方 ISO/IEC 5259-5:2025 为准。"
)

CP = lambda *segs: list(segs)
SRC = lambda cid, *cp: {"standard": STANDARD, "edition": EDITION, "clause_path": list(cp), "clause_id": cid}
APPL = {"object_type": "governance"}

# ============================================================
# REQUIREMENTS (should-dominated)
# ============================================================
requirements = [
    {
        "id": "ISO/IEC 5259-5:2025#6.2",
        "source": SRC("6.2", "6 Data quality governance framework", "6.2 DQ guiding principles"),
        "text": (
            "Data quality guiding principles should express the desired behaviour of relevant individuals and groups "
            "across the organization to produce data with specific data quality characteristics for analytics and ML. "
            "Principles should align with the organization's values and culture. Examples of principles in relation to "
            "framework elements include: accountability (clear ownership and responsibility); transparency (processes "
            "are documented and auditable); continuous improvement (iterative quality enhancement); fitness for purpose "
            "(data meet requirements for intended use); and stakeholder engagement (involving data producers, users and "
            "consumers in quality management)."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "data quality characteristic", "principle"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#7.1",
        "source": SRC("7.1", "7 Responsibilities of governing body", "7.1 Understand the strategic importance of data quality"),
        "text": (
            "The governing body should understand the importance of data quality to achieve ML-supported organizational "
            "business objectives and should ensure the organization understands data quality as a critical success factor. "
            "The governing body should recognize that poor data quality can lead to incorrect ML model outputs, "
            "regulatory non-compliance, reputational damage and financial loss."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#7.2",
        "source": SRC("7.2", "7 Responsibilities of governing body", "7.2 Establish enabling environment for data quality governance"),
        "text": (
            "The governing body should establish an enabling environment by: defining roles and responsibilities for "
            "data quality governance (e.g. data quality committee, data stewards, data owners); ensuring appropriate "
            "authority and resources are assigned to governance roles; fostering a culture that values data quality; "
            "establishing communication channels and escalation paths; and ensuring alignment with broader IT and "
            "organizational governance frameworks. Awareness should be developed about the purpose and objectives of "
            "data quality governance and stakeholder roles and responsibilities."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "data steward", "data owner"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#7.3",
        "source": SRC("7.3", "7 Responsibilities of governing body", "7.3 Formulate data quality strategies"),
        "text": (
            "The governing body should formulate data quality strategies aligned with organizational objectives. "
            "Strategies should: define vision and goals for data quality in analytics and ML; identify priority areas "
            "for data quality improvement; determine approaches for addressing data quality risks; establish metrics "
            "for measuring data quality governance effectiveness; and align with organizational AI and digital "
            "transformation strategies. Strategies should be documented, communicated and periodically reviewed."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "strategy"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#7.4",
        "source": SRC("7.4", "7 Responsibilities of governing body", "7.4 Business planning for data quality"),
        "text": (
            "The governing body should ensure business planning incorporates data quality considerations. Planning "
            "should: allocate budget and resources for data quality initiatives; prioritize data quality projects "
            "based on business value and risk; establish timelines and milestones; identify required skills and "
            "competencies; and integrate data quality planning into broader business and ML project planning. "
            "Business cases for data quality investments should demonstrate expected benefits and ROI."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#7.5",
        "source": SRC("7.5", "7 Responsibilities of governing body", "7.5 Data quality risk management capability"),
        "text": (
            "The governing body should ensure the organization has data quality risk management capability. This includes: "
            "identifying data quality risks to analytics and ML initiatives; assessing likelihood and impact of risks; "
            "implementing risk mitigation strategies; monitoring residual risks; and integrating data quality risk "
            "management into the organization's overall risk management framework. The governing body should receive "
            "regular reports on data quality risks and mitigation effectiveness."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#7.6",
        "source": SRC("7.6", "7 Responsibilities of governing body", "7.6 Set policies to ensure data quality"),
        "text": (
            "The governing body should set policies to ensure data quality, covering: data quality objectives and "
            "acceptance criteria; roles and responsibilities for data quality; data quality assessment and measurement "
            "approaches; data quality improvement processes; compliance with relevant regulations and standards; "
            "data provenance and lineage documentation; and consequences for non-compliance with data quality policies. "
            "Policies should be documented, approved by the governing body, communicated to all relevant stakeholders, "
            "and periodically reviewed and updated."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "data provenance"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#7.7",
        "source": SRC("7.7", "7 Responsibilities of governing body", "7.7 Establish oversight mechanisms"),
        "text": (
            "The governing body should establish oversight mechanisms to monitor data quality governance effectiveness. "
            "Mechanisms should include: regular reporting on data quality metrics and KPIs; audits of data quality "
            "processes and outcomes; review of data quality incidents and corrective actions; assessment of compliance "
            "with data quality policies; and periodic evaluation of the data quality governance framework itself. "
            "The governing body should use monitoring information to direct adjustments to strategies, policies and "
            "resource allocation."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "monitor"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#8.1",
        "source": SRC("8.1", "8 Responsibilities of management", "8.1 Implement data quality strategies"),
        "text": (
            "Management should implement data quality strategies formulated by the governing body. Implementation "
            "includes: translating strategies into operational plans and initiatives; assigning responsibilities to "
            "teams and individuals; allocating resources; establishing timelines and milestones; and monitoring progress "
            "and reporting to the governing body. Management should ensure alignment between strategic direction and "
            "day-to-day execution."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "strategy"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#8.2",
        "source": SRC("8.2", "8 Responsibilities of management", "8.2 Establish and enforce comprehensive data quality policies"),
        "text": (
            "Management should establish detailed operational policies that support governing body's high-level policies, "
            "and should enforce compliance. This includes: developing procedures and guidelines for data quality "
            "activities; communicating policies to all relevant personnel; providing training on policies and procedures; "
            "monitoring compliance; addressing non-compliance through corrective actions; and reporting policy "
            "effectiveness to the governing body."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#8.3",
        "source": SRC("8.3", "8 Responsibilities of management", "8.3 Implement data quality management processes"),
        "text": (
            "Management should implement data quality management processes as described in ISO/IEC 5259-3 and ISO/IEC 5259-4. "
            "This includes: establishing data quality requirements; planning data quality activities; implementing data "
            "acquisition and preparation processes; conducting data quality assessments; applying data quality improvement "
            "methods; and documenting all activities and outcomes. Management should ensure processes are repeatable, "
            "auditable and continuously improved."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": ["ISO/IEC 5259-3", "ISO/IEC 5259-4"],
        "terms_used": ["data quality", "quality requirement"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#8.4",
        "source": SRC("8.4", "8 Responsibilities of management", "8.4 Establishing internal risk control as part of management process"),
        "text": (
            "Management should establish internal risk controls for data quality risks. Controls should: identify and "
            "assess data quality risks at project and operational levels; implement preventive and detective controls; "
            "monitor control effectiveness; respond to data quality incidents; and report risks and incidents to the "
            "governing body. Risk controls should be integrated into data life cycle processes and regularly reviewed "
            "for adequacy and effectiveness."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "data life cycle"]
    },
]

# ============================================================
# INFORMATIVE
# ============================================================
informative = [
    {
        "id": "ISO/IEC 5259-5:2025#5",
        "source": SRC("5", "5 Data quality governance in the context of analytics and ML"),
        "text": (
            "Data quality governance provides direction and oversight of data quality management for analytics and ML. "
            "Ambiguous responsibilities for data (multiple parties creating, holding, processing data across "
            "organizational boundaries) necessitate clear governance. The purpose is to: establish accountability; "
            "align data quality with business objectives; manage data quality risks; ensure compliance with regulations; "
            "and enable effective decision-making. Justification includes: ML model performance dependence on data "
            "quality; reputational and financial risks of poor quality; regulatory requirements for data governance; "
            "and competitive advantage from high-quality data. Governance complements management: governance directs "
            "and oversees (setting strategy, policy, oversight); management implements and executes (operational processes, "
            "day-to-day activities)."
        ),
        "statement_type": "rationale", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-5:2025#7.1"],
        "terms_used": ["data quality", "data governance", "data holder"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#6.1",
        "source": SRC("6.1", "6 Data quality governance framework", "6.1 General"),
        "text": (
            "The data quality governance framework (Figure 1) comprises six elements: DQ guiding principles (express "
            "desired behaviours); strategies and policies for DQ (high-level direction and rules); business planning "
            "for DQ (resource allocation and prioritization); DQ accountabilities (roles and responsibilities); "
            "DQ risk management (identify and mitigate risks); and management processes for DQ (operational "
            "implementation per ISO/IEC 5259-3 and 5259-4). The framework aligns with broader IT governance "
            "(ISO/IEC 38500) and data governance (ISO/IEC 38505-1) frameworks. The governing body directs and oversees; "
            "management implements under oversight; stakeholders (data originators, holders, users, stewards) have "
            "defined roles."
        ),
        "statement_type": "rationale", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-5:2025#6.2"],
        "terms_used": ["data quality", "data governance", "principle", "strategy", "data originator", "data holder", "data user", "data steward"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#6.3-6.4",
        "source": SRC("6.3", "6 Data quality governance framework", "6.3 Strategies and policies for DQ / 6.4 Business planning for DQ"),
        "text": (
            "Strategies for DQ translate organizational objectives into data quality goals and approaches. Policies "
            "provide binding rules and standards for data quality activities. Business planning translates strategies "
            "into actionable plans with resources, timelines and priorities. These elements ensure alignment between "
            "strategic intent and operational execution, and provide the basis for resource allocation and performance "
            "measurement."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-5:2025#7.3", "ISO/IEC 5259-5:2025#7.4"],
        "terms_used": ["data quality", "strategy"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#6.5-6.6",
        "source": SRC("6.5", "6 Data quality governance framework", "6.5 DQ accountabilities / 6.6 DQ risk management"),
        "text": (
            "DQ accountabilities define who is responsible for what aspects of data quality. Clear accountability "
            "prevents gaps and overlaps, enables escalation and ensures ownership. Key roles include data owners "
            "(overall accountability for datasets), data stewards (operational responsibility for quality processes), "
            "data quality committee (oversight and coordination), and data users (responsible for using data appropriately). "
            "DQ risk management identifies, assesses and mitigates risks to data quality and risks from poor-quality data. "
            "Risk management integrates with organizational risk management frameworks and informs prioritization of "
            "quality improvement efforts."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-5:2025#7.2", "ISO/IEC 5259-5:2025#7.5"],
        "terms_used": ["data quality", "data owner", "data steward", "data user"]
    },
    {
        "id": "ISO/IEC 5259-5:2025#6.7",
        "source": SRC("6.7", "6 Data quality governance framework", "6.7 Management processes for DQ"),
        "text": (
            "Management processes for DQ are the operational processes described in ISO/IEC 5259-3 (management requirements) "
            "and ISO/IEC 5259-4 (process framework). Governance provides direction and oversight for these processes; "
            "management implements them. The governance framework ensures processes are: aligned with strategies and "
            "policies; adequately resourced; subject to accountability; risk-managed; and continuously improved based "
            "on oversight findings."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-5:2025#8.3"],
        "terms_used": ["data quality", "data governance"]
    },
]

# ============================================================
# TERMINOLOGY
# ============================================================
terminology = [
    {"id": "ISO/IEC 5259-5:2025#3.1", "source": SRC("3.1", "3 Terms and definitions"), "term": "data governance", "definition": "system by which the current and future use of data is governed", "abbreviation": None, "synonyms": ["governance of data"], "see_also": ["data quality"]},
    {"id": "ISO/IEC 5259-5:2025#3.2", "source": SRC("3.2", "3 Terms and definitions"), "term": "data owner", "definition": "organization that is in the position to obtain, create, and have significant control over the content, access and distribution of data; does not necessarily have a legal status with respect to data", "abbreviation": None, "synonyms": [], "see_also": ["data holder", "data steward"]},
    {"id": "ISO/IEC 5259-5:2025#3.3", "source": SRC("3.3", "3 Terms and definitions"), "term": "data steward", "definition": "role within an organization responsible for ensuring that data-related work is performed according to policies and practices as established through data governance", "abbreviation": None, "synonyms": [], "see_also": ["data owner", "data governance"]},
    {"id": "ISO/IEC 5259-5:2025#3.4", "source": SRC("3.4", "3 Terms and definitions"), "term": "direct", "definition": "communicate desired purposes and outcomes; within governance of IT, involves setting objectives, strategies, and policies to be adopted by the organization", "abbreviation": None, "synonyms": [], "see_also": ["evaluate", "monitor"]},
    {"id": "ISO/IEC 5259-5:2025#3.5", "source": SRC("3.5", "3 Terms and definitions"), "term": "evaluate", "definition": "examine the use of data and determine conformance with stated strategies and objectives", "abbreviation": None, "synonyms": [], "see_also": ["direct", "monitor"]},
    {"id": "ISO/IEC 5259-5:2025#3.6", "source": SRC("3.6", "3 Terms and definitions"), "term": "governing body", "definition": "person or group of people who are accountable for the performance and conformance of the organization", "abbreviation": None, "synonyms": [], "see_also": ["data governance"]},
    {"id": "ISO/IEC 5259-5:2025#3.7", "source": SRC("3.7", "3 Terms and definitions"), "term": "governance of IT", "definition": "system by which the current and future use of IT is directed and controlled; involves evaluating and directing the use of IT to support the organization and monitoring this use to achieve plans", "abbreviation": None, "synonyms": [], "see_also": ["data governance"]},
    {"id": "ISO/IEC 5259-5:2025#3.8", "source": SRC("3.8", "3 Terms and definitions"), "term": "monitor", "definition": "review as a basis for appropriate decisions and adjustments; involves routinely obtaining information about progress against plans and periodic examination of achievements against strategies", "abbreviation": None, "synonyms": [], "see_also": ["direct", "evaluate"]},
    {"id": "ISO/IEC 5259-5:2025#3.9", "source": SRC("3.9", "3 Terms and definitions"), "term": "principle", "definition": "fundamental truth, proposition or assumption that serves as foundations for a set of beliefs or behaviours or for a chain of reasoning", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-5:2025#3.10", "source": SRC("3.10", "3 Terms and definitions"), "term": "strategy", "definition": "organization's overall plan of development, describing the effective use of resources in support of the organization in its future activities", "abbreviation": None, "synonyms": [], "see_also": ["principle"]},
    {"id": "ISO/IEC 5259-5:2025#3.11", "source": SRC("3.11", "3 Terms and definitions"), "term": "risk", "definition": "effect of uncertainty on objectives", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-5:2025#3.12", "source": SRC("3.12", "3 Terms and definitions"), "term": "stakeholder", "definition": "person or organization that can affect, be affected by, or perceive themselves to be affected by a decision or activity", "abbreviation": None, "synonyms": [], "see_also": []},
    # Clause 4 abbreviations
    {"id": "ISO/IEC 5259-5:2025#4-AI", "source": SRC("4", "4 Abbreviated terms"), "term": "artificial intelligence", "definition": "", "abbreviation": "AI", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-5:2025#4-DLC", "source": SRC("4", "4 Abbreviated terms"), "term": "data life cycle", "definition": "", "abbreviation": "DLC", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-5:2025#4-DQ", "source": SRC("4", "4 Abbreviated terms"), "term": "data quality", "definition": "", "abbreviation": "DQ", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-5:2025#4-IT", "source": SRC("4", "4 Abbreviated terms"), "term": "information technology", "definition": "", "abbreviation": "IT", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-5:2025#4-ML", "source": SRC("4", "4 Abbreviated terms"), "term": "machine learning", "definition": "", "abbreviation": "ML", "synonyms": [], "see_also": []},
]

# ============================================================
# BUILD & WRITE
# ============================================================
payload = {
    "standard": STANDARD,
    "edition": EDITION,
    "title": TITLE,
    "note": NOTE,
    "requirements": requirements,
    "informative": informative,
    "terminology": terminology,
    "drafting_patterns": [],
}

OUT = Path("data/standards/iso_iec_5259-5_2025.json")
OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {len(requirements)} reqs, {len(informative)} informative, {len(terminology)} terms → {OUT}")
print(f"File size: {OUT.stat().st_size} bytes")
