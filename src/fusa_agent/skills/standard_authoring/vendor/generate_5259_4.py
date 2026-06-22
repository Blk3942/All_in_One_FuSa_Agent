"""Generate iso_iec_5259-4_2024.json from extracted PDF knowledge.
All text is paraphrased — authoritative wording is the official ISO/IEC 5259-4:2024.
"""
import json, sys
sys.path.insert(0, "src")
from pathlib import Path

STANDARD = "ISO/IEC 5259-4"
EDITION = "2024"
TITLE = (
    "Artificial intelligence — Data quality for analytics and machine learning (ML) — "
    "Part 4: Data quality process framework"
)
NOTE = (
    "Part 4 定义数据质量过程框架(DQPF)与各ML范式的数据质量过程指南。"
    "requirements 收录 Clause 5/6/7 的 should(recommendation) 条款；"
    "informative 包含框架组件说明、过程阶段指南、标注方法与角色定义；"
    "术语(3.1–3.7)与缩略语(Clause 4)收入 terminology。"
    "text 为面向内部索引的凝练改写，权威措辞以官方 ISO/IEC 5259-4:2024 为准。"
)

CP = lambda *segs: list(segs)
SRC = lambda cid, *cp: {"standard": STANDARD, "edition": EDITION, "clause_path": list(cp), "clause_id": cid}
APPL = {"object_type": "process"}

# ============================================================
# REQUIREMENTS (should-dominated, 1 shall)
# ============================================================
requirements = [
    {
        "id": "ISO/IEC 5259-4:2024#5",
        "source": SRC("5", "5 Data quality process principles"),
        "text": (
            "The data quality process for analytics and ML should be based on general principles used throughout "
            "the data life cycle model. Organizations should define and document general data quality principles "
            "covering: data and datasets appropriate to the ML or analytics task; use of a data quality model based "
            "on data quality characteristics; validation of data quality using measurements and specified targets; "
            "verifying at each stage the process meets targets and requirements; correctness and robustness under "
            "adversarial testing; alignment with organizational security, privacy, fairness and ethics requirements; "
            "protection of annotator and participant health and well-being; and documentation of progress and adherence "
            "to principles and requirements."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": ["ISO/IEC 5259-1"],
        "terms_used": ["data quality", "data quality model", "data quality characteristic", "data quality measure", "data life cycle"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#6.6",
        "source": SRC("6.6", "6 Data quality process framework", "6.6 Using the DQPF"),
        "text": (
            "Users of this document should apply the data quality process framework in conjunction with the selected "
            "data quality processes described in this document. Data quality planning in DQPF can map to processes "
            "under the data planning stage in the data life cycle; data quality evaluation can map to the data quality "
            "assessment process under data preparation. Data meeting requirements is essential to training, testing, "
            "validating ML models and to analytics tasks — if training/testing/validation data do not meet requirements, "
            "trained model outputs can likewise fail."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "data life cycle", "data quality measure"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#7.2",
        "source": SRC("7.2", "7 Data quality process for ML", "7.2 Data requirements"),
        "text": (
            "During data requirements activities, the organization should: identify the ML task and approach; "
            "understand requirements for the data including representativeness of the target population, data quality "
            "requirements, data quantity and diversity; identify data quality characteristics from ISO/IEC 5259-2 "
            "appropriate for the task, establish target values for measures, and determine assessment methods; "
            "identify potential data sources; and document requirements, data quality model, measures and targets."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": ["ISO/IEC 5259-2"],
        "terms_used": ["data quality", "data quality model", "data quality characteristic", "data quality measure", "target population"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#7.3",
        "source": SRC("7.3", "7 Data quality process for ML", "7.3 Data planning"),
        "text": (
            "During data planning, the organization should: identify data acquisition methods (collection, generation, "
            "synthesis, reuse); plan data preparation processes considering data formats, transformations, splits, "
            "labelling requirements and tools; plan data quality assessment including methods, tools and acceptance "
            "criteria; identify risks to data quality and mitigation strategies; allocate resources and timeline; "
            "identify roles and responsibilities; and document the data quality plan."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "data quality plan", "data quality measure"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#7.5.6",
        "source": SRC("7.5.6", "7 Data quality process for ML", "7.5 Data preparation", "7.5.6 Data labelling"),
        "text": (
            "During data labelling for supervised and semi-supervised ML, the organization should: define labelling "
            "requirements clearly; determine labelling methods (manual, semi-automated, fully automated, crowdsourcing, "
            "expert annotation); establish quality control mechanisms; ensure labellers have appropriate training and "
            "expertise; use tools that maintain labeller health and well-being; ensure label consistency across "
            "labellers and over time; document labelling guidelines, tools used and quality control results; "
            "and address ambiguities in labelling instructions."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": ["ISO/IEC 5259-4:2024#8"],
        "terms_used": ["data label", "quality requirement"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#7.5.8",
        "source": SRC("7.5.8", "7 Data quality process for ML", "7.5 Data preparation", "7.5.8 Data quality assessment"),
        "text": (
            "During data quality assessment, the organization should: apply data quality measures selected during "
            "data requirements; assess whether results meet targets established in the data quality plan; identify "
            "and document issues; determine root causes of quality issues; assess impact of issues on the ML task; "
            "decide whether to proceed to data provisioning or apply data quality improvement; and document "
            "assessment results and decisions."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": ["ISO/IEC 5259-2"],
        "terms_used": ["data quality", "data quality measure", "data quality plan"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#7.5.9",
        "source": SRC("7.5.9", "7 Data quality process for ML", "7.5 Data preparation", "7.5.9 Data quality improvement"),
        "text": (
            "Data quality improvement methods should address issues identified during assessment. Methods include: "
            "data cleaning (handling missing values, removing duplicates, correcting errors, addressing outliers); "
            "data transformation (normalization, feature engineering, encoding categorical variables); "
            "data augmentation (generating synthetic data, oversampling underrepresented classes); "
            "re-acquisition or re-labelling; and filtering or removal of low-quality data items. "
            "The organization should document methods applied, parameters used, and re-assess quality after improvement."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data quality", "data item", "data label"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#8.2",
        "source": SRC("8.2", "8 Data labelling methods and process", "8.2 Data labelling principles"),
        "text": (
            "Data labelling principles should include: labelling guidelines are clear, unambiguous and accessible to "
            "all labellers; labellers receive training and support; labelling is consistent across labellers and over "
            "time; labels accurately reflect the intended semantics; quality control mechanisms ensure label quality; "
            "labeller health and well-being are protected; and the labelling process is auditable and reproducible."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data label"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#8.4",
        "source": SRC("8.4", "8 Data labelling methods and process", "8.4 Data labelling process"),
        "text": (
            "The data labelling process should include: specification of labelling requirements and guidelines; "
            "definition of participant roles (labellers, reviewers, managers); selection of labelling tools or platforms; "
            "establishment of labelling tasks with clear instructions; assignment of tasks to labellers; "
            "control of the labelling process (monitoring progress, consistency checks); quality checking of labelling "
            "results (sampling, inter-labeller agreement, expert review); and revision of labels based on quality checks. "
            "Labelling specifications should define label schemas, annotation formats, edge cases handling, and quality "
            "acceptance criteria."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [],
        "terms_used": ["data label", "quality requirement"]
    },
]

# ============================================================
# INFORMATIVE
# ============================================================
informative = [
    {
        "id": "ISO/IEC 5259-4:2024#6.1",
        "source": SRC("6.1", "6 Data quality process framework", "6.1 General"),
        "text": (
            "The data quality process framework (DQPF) enables organizations to manage data quality so data meet "
            "requirements. Outcomes include: data quality strategy; data quality plan; data quality requirements "
            "(including a model, measures and targets); data quality work products (measurement results, failure "
            "reports, improvement/augmentation methods applied); guidance on process improvement; and approval for "
            "data use in the analytics or ML project. The DQPF components are: planning (establish management plans "
            "by analysing requirements and determining methods); evaluation (measure and monitor quality, provide "
            "results for plans); improvement (implement cleaning, transforms, augmentation, scaling); and validation "
            "(evaluate measures and processes to ensure data meet requirements, provide feedback for improvement)."
        ),
        "statement_type": "rationale", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-4:2024#6.6"],
        "terms_used": ["data quality", "data quality plan", "data quality model", "data quality measure"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#7.1",
        "source": SRC("7.1", "7 Data quality process for ML", "7.1 General"),
        "text": (
            "The data quality process provides guidance for ensuring data used for ML meets requirements, based on "
            "the DQPF. The process should be tailored based on: the ML task (image processing, forecasting, NLP); "
            "the ML approach; ML processes; domain of application; data types; data sources; anticipated data quality "
            "issues; regulatory requirements; and organizational context. The process maps to the data life cycle "
            "stages: data requirements, data planning, data acquisition, data preparation, data provisioning, and "
            "data decommissioning."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-4:2024#7.2", "ISO/IEC 5259-4:2024#7.3"],
        "terms_used": ["data quality", "data life cycle"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#7.5.1",
        "source": SRC("7.5.1", "7 Data quality process for ML", "7.5 Data preparation", "7.5.1 General"),
        "text": (
            "Data preparation transforms raw acquired data into datasets suitable for ML training, testing, validation "
            "or production use. Activities include data cleaning, transformation, encoding, labelling, annotation, "
            "dataset composition (splitting into training/validation/test sets), quality assessment and improvement, "
            "and de-identification. The specific activities depend on the ML approach (supervised, unsupervised, "
            "semi-supervised, reinforcement learning)."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [],
        "terms_used": ["raw data", "data label", "data quality"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#7.5.7",
        "source": SRC("7.5.7", "7 Data quality process for ML", "7.5 Data preparation", "7.5.7 Data annotation"),
        "text": (
            "Data annotation adds metadata to data items, providing additional context or information. Common annotation "
            "types include: bounding boxes (rectangular regions enclosing objects); segmentation masks (pixel-level "
            "object boundaries); key-points (points of interest on objects); text tags or attributes; and stand-off "
            "annotation (layered over primary data, serialized separately). Annotations should be consistent, accurate, "
            "and follow defined schemas. Quality control for annotation follows similar principles to labelling."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [],
        "terms_used": ["data item", "bounding box", "segmentation", "key-point", "stand-off annotation"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#7.5.10",
        "source": SRC("7.5.10", "7 Data quality process for ML", "7.5 Data preparation", "7.5.10 Data de-identification"),
        "text": (
            "Data de-identification reduces identifiability of personally identifiable information (PII) principals "
            "by removing or transforming identifying data items. Techniques include: data masking (replacing values "
            "with pseudonyms or generic values); anonymization (irreversibly removing identifying information); "
            "pseudonymization (replacing with pseudonyms, reversible with additional information); generalization "
            "(replacing specific values with broader categories); and noise addition or perturbation. The organization "
            "should balance de-identification with data utility and assess residual re-identification risk."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [],
        "terms_used": ["data item"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#8.3",
        "source": SRC("8.3", "8 Data labelling methods and process", "8.3 Data labelling methods"),
        "text": (
            "Data labelling methods include: manual labelling (human annotators assign labels based on guidelines); "
            "semi-automated labelling (tools assist humans, e.g. pre-labelling with ML models, active learning); "
            "fully automated labelling (ML models generate labels, typically requiring human review); "
            "crowdsourcing (distributed to a large pool of labellers, requires quality control); "
            "expert annotation (domain experts label specialized data, typically more expensive); "
            "and programmatic labelling (labels generated via rules or heuristics). Method selection depends on "
            "data complexity, volume, domain expertise requirements, budget and timeline."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-4:2024#8.2", "ISO/IEC 5259-4:2024#8.4"],
        "terms_used": ["data label"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#9",
        "source": SRC("9", "9 Roles of participants"),
        "text": (
            "Data quality roles include: data planner (defines data requirements, quality model, measures, targets, "
            "plans); data originator (party that created the data, may have rights); data collector (gathers data "
            "from sources, ensures collection quality); data engineer (implements data pipelines, transformations, "
            "quality checks); data holder (has legal control to authorize data processing); and data user "
            "(authorized to perform processing under data holder's control). Roles may overlap in smaller organizations "
            "or be distributed across teams in larger ones. Clear role definition and responsibility assignment "
            "is essential for effective data quality management."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [],
        "terms_used": ["data quality", "data quality model", "data quality measure", "data originator", "data holder", "data user"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#10",
        "source": SRC("10", "10 Data quality process for semi-supervised ML"),
        "text": (
            "Semi-supervised ML uses both labelled and unlabelled data. Data quality process considerations include: "
            "ensuring sufficient high-quality labelled data for initial model training; selecting representative "
            "unlabelled data for pseudo-labelling; validating pseudo-labels (confidence thresholding, human review); "
            "monitoring quality drift as more pseudo-labels are added; balancing labelled and unlabelled data proportions; "
            "and iterative quality assessment as the model is retrained. Unlabelled data quality characteristics "
            "(completeness, representativeness, diversity) remain important even without labels."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [],
        "terms_used": ["data quality", "data label"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#11",
        "source": SRC("11", "11 Data quality process for reinforcement learning"),
        "text": (
            "Reinforcement learning data consists of environment states, actions, rewards and transitions. Data quality "
            "considerations include: ensuring diverse coverage of the state-action space; accurate recording of "
            "environment states and agent actions; correct reward signal computation; handling partial observability "
            "and missing data; managing non-stationarity (environment changes over time); addressing exploration-exploitation "
            "tradeoffs in data collection; and validating simulator fidelity if synthetic data are used. "
            "Data preparation includes trajectory segmentation, reward shaping and experience replay buffer management."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [],
        "terms_used": ["data quality", "fidelity"]
    },
    {
        "id": "ISO/IEC 5259-4:2024#12",
        "source": SRC("12", "12 Data quality process for analytics"),
        "text": (
            "For analytics (non-ML data analysis), data quality processes include: data requirements (identify analytical "
            "questions, required data, quality characteristics); data planning (determine acquisition, storage, "
            "processing methods); data acquisition (data loading from sources, ETL processes, data storage setup); "
            "data preparation (data cleaning for missing values, outliers, inconsistencies; data transformation for "
            "aggregation, normalization, feature engineering; data quality assessment; and improvement if needed); "
            "data provisioning (making prepared data available to analysts); and data decommissioning (archival or "
            "deletion per retention policies). Analytics data quality emphasizes accuracy, completeness, consistency, "
            "timeliness and relevance for the analytical purpose."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [],
        "terms_used": ["data quality", "data quality characteristic", "data item"]
    },
]

# ============================================================
# TERMINOLOGY
# ============================================================
terminology = [
    {"id": "ISO/IEC 5259-4:2024#3.1", "source": SRC("3.1", "3 Terms and definitions"), "term": "outsourcing", "definition": "subcontracting of an activity by an organization to an external organization", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#3.2", "source": SRC("3.2", "3 Terms and definitions"), "term": "stand-off annotation", "definition": "annotation layered over primary data and serialized in a document separate from that containing the primary data", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#3.3", "source": SRC("3.3", "3 Terms and definitions"), "term": "cloud service", "definition": "one or more capabilities offered via cloud computing invoked using a defined interface", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#3.4", "source": SRC("3.4", "3 Terms and definitions"), "term": "data originator", "definition": "party that created the data and that can have rights; can be distinct from persons mentioned in, described by, or associated with the data", "abbreviation": None, "synonyms": [], "see_also": ["data holder", "data user"]},
    {"id": "ISO/IEC 5259-4:2024#3.5", "source": SRC("3.5", "3 Terms and definitions"), "term": "bounding box", "definition": "rectangular region enclosing annotated object", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#3.6", "source": SRC("3.6", "3 Terms and definitions"), "term": "segmentation", "definition": "process of separating the objects of interest from their surroundings; can be applicable to 2D, 3D, raster or vector data", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#3.7", "source": SRC("3.7", "3 Terms and definitions"), "term": "key-point", "definition": "point of interest on an object", "abbreviation": None, "synonyms": [], "see_also": []},
    # Clause 4 abbreviations
    {"id": "ISO/IEC 5259-4:2024#4-AI", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "artificial intelligence", "definition": "", "abbreviation": "AI", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-AQL", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "acceptance quality limit", "definition": "", "abbreviation": "AQL", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-DLC", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "data life cycle", "definition": "", "abbreviation": "DLC", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-DQPF", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "data quality process framework", "definition": "", "abbreviation": "DQPF", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-IoT", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "internet of things", "definition": "", "abbreviation": "IoT", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-JPEG", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "joint photographic experts group", "definition": "", "abbreviation": "JPEG", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-JSON", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "JavaScript object notation", "definition": "", "abbreviation": "JSON", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-ML", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "machine learning", "definition": "", "abbreviation": "ML", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-MPEG", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "moving picture experts group", "definition": "", "abbreviation": "MPEG", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-PII", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "personally identifiable information", "definition": "", "abbreviation": "PII", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-4:2024#4-XML", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "extensible markup language", "definition": "", "abbreviation": "XML", "synonyms": [], "see_also": []},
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

OUT = Path("data/standards/iso_iec_5259-4_2024.json")
OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {len(requirements)} reqs, {len(informative)} informative, {len(terminology)} terms → {OUT}")
print(f"File size: {OUT.stat().st_size} bytes")
