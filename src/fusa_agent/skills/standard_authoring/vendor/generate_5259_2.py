"""Generate iso_iec_5259-2_2024.json from extracted PDF knowledge.
All text is paraphrased — authoritative wording is the official ISO/IEC 5259-2:2024.
"""
import json, sys
sys.path.insert(0, "src")
from pathlib import Path

STANDARD = "ISO/IEC 5259-2"
EDITION = "2024"
TITLE = (
    "Artificial intelligence — Data quality for analytics and machine learning (ML) — "
    "Part 2: Data quality measures"
)
NOTE = (
    "Part 2 定义数据质量特性、度量与报告指南。requirements 按子条款抽取 shall(requirement)/should(recommendation) 条款；"
    "informative 包含 Clause 5 概念框架、23 个数据质量特性(definition)、Clause 7 实施流程、Clause 8 报告框架及 Annex A–E 摘要；"
    "术语(3.1–3.25)与缩略语(Clause 4)收入 terminology。"
    "text 为面向内部索引的凝练改写，权威措辞以官方 ISO/IEC 5259-2:2024 为准。"
)

CP = lambda *segs: list(segs)  # clause_path helper
SRC = lambda cid, *cp: {"standard": STANDARD, "edition": EDITION, "clause_path": list(cp), "clause_id": cid}
APPL = {"object_type": "process"}

# ============================================================
# REQUIREMENTS
# ============================================================
requirements = [
    {
        "id": "ISO/IEC 5259-2:2024#6.1-a",
        "source": SRC("6.1", "6 Data quality characteristics and quality measures", "6.1 General"),
        "text": (
            "Any quality measure, when using modified or newly defined, shall select data quality characteristics "
            "defined in this document and shall provide the rationale for changes in accordance with ISO/IEC 25024:2015, Clause 2."
        ),
        "statement_type": "requirement", "modal_verb": "shall", "content_type": "normative",
        "applicability": APPL, "references": ["ISO/IEC 25024:2015#2"], "terms_used": ["data quality characteristic"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.1-b",
        "source": SRC("6.1", "6 Data quality characteristics and quality measures", "6.1 General"),
        "text": (
            "The organization should document the target data for each data quality measure. "
            "The data quality measures and measurement functions in this document should be used when appropriate."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [], "terms_used": ["target data", "data quality measure", "measurement function"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#5.2-a",
        "source": SRC("5.2", "5 Data quality components and data quality models", "5.2 Data quality model"),
        "text": (
            "Organizations should use the data quality characteristics and data quality measures described in this "
            "document whenever possible. Organizations may design their own data quality model by extending the "
            "data quality characteristics and data quality measures to fit their data requirements."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": [], "terms_used": ["data quality model", "data quality measure"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#8.3",
        "source": SRC("8.3", "8 Data quality reporting", "8.3 Guidance to organizations"),
        "text": (
            "When preparing data quality reports for an ML or analytics task, the organization should: "
            "identify the persons responsible for preparing, reviewing and approving data quality reports; "
            "identify the appropriate stakeholders that should receive copies; determine at which points in the "
            "data quality life cycle reports should be initiated or revised and the appropriate interval between "
            "revisions; ensure that data quality reports are covered in data planning; determine the scope of "
            "target data covered; gather the data quality requirements; document the data quality model including "
            "constituting characteristics; document the selected measures and their target values; document any "
            "measures developed according to Annex A; document all transforms made to the target data; document "
            "an assessment of whether the target data meet requirements; and document a plan for improving data "
            "quality if requirements are not met."
        ),
        "statement_type": "recommendation", "modal_verb": "should", "content_type": "normative",
        "applicability": APPL, "references": ["ISO/IEC 5259-2:2024#A"],
        "terms_used": ["target data", "data quality model", "data quality measure", "quality requirement"]
    },
]

# ============================================================
# INFORMATIVE
# ============================================================
informative = [
    # ---- Clause 5 Concept Framework ----
    {
        "id": "ISO/IEC 5259-2:2024#5.1",
        "source": SRC("5.1", "5 Data quality components and data quality models", "5.1 Data quality components in data life cycle"),
        "text": (
            "Data quality components (characteristics, measures, reports) are aligned with the data life cycle model "
            "of ISO/IEC 5259-1. A data quality model is a defined set of data quality characteristics providing a "
            "framework for requirements, implementation and evaluation. Data quality measures are variables whose "
            "values result from measurement of characteristics, used to assess whether data meet requirements and "
            "to monitor and report quality. Target data subject to measurement can be raw or processed, and serve "
            "as training, testing, validation, production or output data. Datasets take three forms: collections of "
            "data items, data records, or data frames. Target data may be unlabelled or labelled. "
            "Data quality reports document requirements, the model of characteristics, measures, measurement "
            "results and an assessment of whether data meet requirements."
        ),
        "statement_type": "rationale", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality model", "data quality measure", "target data", "data quality characteristic"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#5.2",
        "source": SRC("5.2", "5 Data quality components and data quality models", "5.2 Data quality model"),
        "text": (
            "A data quality model brings together data quality subjects, data quality characteristics and data quality "
            "requirements for the context of data use. A data usage scope describes how and where data can be used "
            "in an analytics or ML task. A data quality subject represents an entity affected by data quality. "
            "A data quality characteristic is a category of attributes that bear on quality (e.g. accuracy, completeness, "
            "precision). A data quality requirement describes properties or attributes with acceptance criteria "
            "(quantitative or qualitative). When one characteristic affects another, trade-offs balance importance and "
            "impact; the cost of quality management should be weighed against the priority of requirements. "
            "Data quality should be assessed by comparing measurement results against established targets; failures "
            "to meet requirements should be mitigated (see ISO/IEC 5259-3 for the management system)."
        ),
        "statement_type": "rationale", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-2:2024#5.2-a"],
        "terms_used": ["data quality model", "data quality characteristic", "quality requirement", "data quality subject", "measurement result", "data quality measure"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#5.2-legacy",
        "source": SRC("5.2", "5 Data quality components and data quality models", "5.2 Data quality model"),
        "text": (
            "ISO 8000-8 defines three data quality characteristics as syntactic (format), semantic (meaning) and "
            "pragmatic (usefulness). ISO/IEC 25012 defines a general data quality model for data in structured "
            "format within a computer system, with 15 characteristics: accuracy, completeness, consistency, "
            "credibility, currentness, accessibility, compliance, confidentiality, efficiency, precision, traceability, "
            "understandability, availability, portability and recoverability. This document describes how ISO/IEC 25012 "
            "characteristics apply to analytics and ML, and defines additional characteristics for higher-quality ML "
            "models (see Figure 3). Annex E provides a comparison between the two sets."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality model", "data quality characteristic", "data quality measure"]
    },

    # ---- Clause 6.1 General ----
    {
        "id": "ISO/IEC 5259-2:2024#6.1",
        "source": SRC("6.1", "6 Data quality characteristics and quality measures", "6.1 General"),
        "text": (
            "Each data quality characteristic is associated with one or more data quality measures for quantification. "
            "A data quality measure is a variable whose value results from a measurement function. In analytics and ML, "
            "the overall quality of a dataset (e.g. correct reflection of underlying distribution) can be just as important "
            "as the quality of individual data values — even if every value is accurate, an unrepresentative dataset can "
            "cause incorrect analysis or a model that fails to meet requirements. Characteristics for statistical measures "
            "(e.g. accessibility, accuracy, consistency, currentness, understandability, relevance, timeliness) as defined "
            "by UNSD and EUROSTAT can also be used to assess dataset quality."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-2:2024#6.1-a", "ISO/IEC 5259-2:2024#6.1-b"],
        "terms_used": ["data quality measure", "measurement function", "data quality characteristic", "dataset"]
    },

    # ---- 6.2 Inherent data quality characteristics (5) ----
    {
        "id": "ISO/IEC 5259-2:2024#6.2.1",
        "source": SRC("6.2.1", "6 Data quality characteristics and quality measures", "6.2 Inherent data quality characteristics", "6.2.1 Accuracy"),
        "text": (
            "Accuracy: the degree to which data items have the correct data values or labels. ISO/IEC 25012 "
            "distinguishes syntactic accuracy (closeness to syntactically correct values in a domain) and semantic "
            "accuracy (closeness to semantically correct values). Low accuracy in training or production data can "
            "cause ML models to be incorrect or produce incorrect inferences. For supervised classification, factors "
            "affecting labelling accuracy include correctness of label values, labelled tags and label sequence contents. "
            "Measures include syntactic/semantic data accuracy, data accuracy assurance, risk of dataset inaccuracy, "
            "data model accuracy, data accuracy range, and data label accuracy (Acc-ML-1 through Acc-ML-7)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "measurement function"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.2.2",
        "source": SRC("6.2.2", "6 Data quality characteristics and quality measures", "6.2 Inherent data quality characteristics", "6.2.2 Completeness"),
        "text": (
            "Completeness: data having values for all expected attributes and entity instances. ML algorithms "
            "can fail when encountering empty data items in training, validation or testing data, and trained "
            "models can fail when production data contains null values. Completeness measures help practitioners "
            "decide whether imputation is needed (see ISO/IEC 5259-4). In ML-based image classification, completeness "
            "means checking unlabelled samples; for object detection, checking completeness of labelled bounding boxes. "
            "Measures include value completeness, value occurrence completeness, feature completeness, record "
            "completeness, and label completeness (Com-ML-1 through Com-ML-5)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "empty data item", "data value"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.2.3",
        "source": SRC("6.2.3", "6 Data quality characteristics and quality measures", "6.2 Inherent data quality characteristics", "6.2.3 Consistency"),
        "text": (
            "Consistency: data being coherent with other data and free of contradictions. ML is literal in its "
            "interpretation — duplicate records can cause over-weighting of features, and contradictions between "
            "features in training data can cause below-requirement model performance. Labels assigned to similar "
            "data items must be consistent to avoid performance degradation. Measures include data record consistency "
            "(ratio of duplicate records), data label consistency, data format consistency and semantic consistency "
            "(Con-ML-1 through Con-ML-4)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data label", "data record"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.2.4",
        "source": SRC("6.2.4", "6 Data quality characteristics and quality measures", "6.2 Inherent data quality characteristics", "6.2.4 Credibility"),
        "text": (
            "Credibility: the degree to which data are regarded as believable by users in a specific context. "
            "Applicable to single data items, data records and entire datasets. Data can be perturbed during "
            "processing by authorized or unauthorized parties; unauthorized perturbation of training or production "
            "data to manipulate inferences is an emerging ML security concern. Legitimate preparation processes "
            "(normalization, feature splitting/combining) maintain credibility. Data provenance records can improve "
            "perceived credibility. Measures include values credibility, source credibility, data dictionary credibility "
            "and data model credibility (Cre-ML-1 through Cre-ML-4)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data provenance", "data record"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.2.5",
        "source": SRC("6.2.5", "6 Data quality characteristics and quality measures", "6.2 Inherent data quality characteristics", "6.2.5 Currentness"),
        "text": (
            "Currentness: data being of the right age relative to use. For ML, this means an appropriate age range. "
            "Economic data not corrected for inflation or exchange rates can produce incorrect models; shifts in "
            "regulations and social norms make pre-shift data unrepresentative. Data-drift issues can be addressed "
            "by ensuring currentness. Dataset currentness is a composite of overall time period covered, time since "
            "the last data item and the update cycle. Measures include feature currentness (ratio of feature items "
            "within the required age range) and record currentness (Cur-ML-1, Cur-ML-2)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data record", "data item"]
    },

    # ---- 6.3 Inherent and system-dependent (6) ----
    {
        "id": "ISO/IEC 5259-2:2024#6.3.1",
        "source": SRC("6.3.1", "6 Data quality characteristics and quality measures", "6.3 Inherent and system-dependent data quality characteristics", "6.3.1 Accessibility"),
        "text": (
            "Accessibility: the degree to which data can be accessed in a specific context, especially by people "
            "needing assistive technology or special configuration. For analytics and ML, seamless access to "
            "datasets and easy deployment through appropriate tools should be provided. Measures include user "
            "accessibility, data format accessibility and data accessibility ratio (Acs-ML-1 through Acs-ML-3)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data record"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.3.2",
        "source": SRC("6.3.2", "6 Data quality characteristics and quality measures", "6.3 Inherent and system-dependent data quality characteristics", "6.3.2 Compliance"),
        "text": (
            "Compliance: data meeting regulations, standards, conventions or other rules. Personal data used for "
            "analytics or ML can be subject to legal and regulatory requirements; data users can have their own "
            "compliance requirements and certification schemes. Measure: data item compliance (Cmp-ML-1), the "
            "degree to which data items meet compliance requirements."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data item"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.3.3",
        "source": SRC("6.3.3", "6 Data quality characteristics and quality measures", "6.3 Inherent and system-dependent data quality characteristics", "6.3.3 Efficiency"),
        "text": (
            "Efficiency: the degree to which data can be processed and provide expected performance levels using "
            "appropriate amounts and types of resources. Data format efficiency matters when sharing large training "
            "datasets (e.g. CSV, HDF, JSON); optimal dataset size in memory reduces training cost. Measures include "
            "data format efficiency, data processing efficiency and risk of wasted space (Eff-ML-1 through Eff-ML-3)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data format"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.3.4",
        "source": SRC("6.3.4", "6 Data quality characteristics and quality measures", "6.3 Inherent and system-dependent data quality characteristics", "6.3.4 Precision"),
        "text": (
            "Precision: data being exact or providing discrimination (e.g. number of decimal places for a real number). "
            "In ML, precision of data values affects feature weights — a feature with values at 99.4 can achieve "
            "greater weight than the same value rounded to 99, while rounded-up values can have greater weight "
            "than more precise ones. Data users should consider the overall effect on the trained model when "
            "specifying precision requirements. Measure: precision of data values (Pre-ML-1)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data value"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.3.5",
        "source": SRC("6.3.5", "6 Data quality characteristics and quality measures", "6.3 Inherent and system-dependent data quality characteristics", "6.3.5 Traceability"),
        "text": (
            "Traceability: the degree to which data has attributes providing an audit trail of access to the data "
            "and any changes made in a specific context. Measures include traceability of data values, user access "
            "traceability and data values traceability (Tra-ML-1 through Tra-ML-3)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data value"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.3.6",
        "source": SRC("6.3.6", "6 Data quality characteristics and quality measures", "6.3 Inherent and system-dependent data quality characteristics", "6.3.6 Understandability"),
        "text": (
            "Understandability: users being able to read and interpret the data, including appropriate use of symbols, "
            "units and languages. ML models can fail if units for features are used inappropriately. Understandability "
            "supports AI system explainability and helps stakeholders interact with production data. For NLP tasks, "
            "inappropriate language and symbols cause failures. While measures are quantitative, qualitative human "
            "judgements are also part of understandability. Measures include symbols understandability, semantic "
            "understandability, data values understandability and data representation understandability "
            "(Und-ML-1 through Und-ML-4)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data value"]
    },

    # ---- 6.4 System-dependent (3) ----
    {
        "id": "ISO/IEC 5259-2:2024#6.4.1",
        "source": SRC("6.4.1", "6 Data quality characteristics and quality measures", "6.4 System-dependent data quality characteristics", "6.4.1 Availability"),
        "text": (
            "Availability: the degree to which datasets can be retrieved by authorized users or applications for a "
            "specific analytics or ML task in the data acquisition stage of the data life cycle. "
            "Measure: data availability ratio (Ava-ML-1)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data life cycle"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.4.2",
        "source": SRC("6.4.2", "6 Data quality characteristics and quality measures", "6.4 System-dependent data quality characteristics", "6.4.2 Portability"),
        "text": (
            "Portability: the ability to move data from one system to another within a specified context while "
            "preserving quality. Analytics and ML data can be acquired on one system, quality-processed on a second, "
            "and transferred to a third for model training — if quality is not maintained across transfers, the trained "
            "model can fail. Portability requirements are system- and environment-dependent. Measures include data "
            "portability ratio and prospective data portability (Por-ML-1, Por-ML-2)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data life cycle"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.4.3",
        "source": SRC("6.4.3", "6 Data quality characteristics and quality measures", "6.4 System-dependent data quality characteristics", "6.4.3 Recoverability"),
        "text": (
            "Recoverability: the degree to which datasets can be maintained and preserved at a specific level of "
            "operations and quality even in the event of failure, for analytics and ML in data preparation and "
            "provisioning stages, especially with large-volume datasets. Measures include data recoverability ratio "
            "and feature recoverability ratio (Rec-ML-1, Rec-ML-2)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "feature"]
    },

    # ---- 6.5 Additional data quality characteristics (9) ----
    {
        "id": "ISO/IEC 5259-2:2024#6.5.1",
        "source": SRC("6.5.1", "6 Data quality characteristics and quality measures", "6.5 Additional data quality characteristics", "6.5.1 Auditability"),
        "text": (
            "Auditability: the characteristic that all or part of a dataset has undergone an audit or that data "
            "are available to relevant stakeholders for conducting audits. Auditing contributes to credibility "
            "and can be required for compliance. Measures include audited records ratio and auditable records "
            "ratio (Aud-ML-1, Aud-ML-2)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data record"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.5.2",
        "source": SRC("6.5.2", "6 Data quality characteristics and quality measures", "6.5 Additional data quality characteristics", "6.5.2 Balance"),
        "text": (
            "Balance: the distribution of samples across all features of a dataset. For X categories, samples per "
            "category should be evenly distributed. For image datasets, relevant features include labels, resolution, "
            "brightness, width-to-height ratio and size of bounding boxes. Imbalance can cause rare-instance "
            "discovery failure, noisy data from faintness/vagueness, or inconsistency in detected object sizes. "
            "The concept applies beyond images to all data types. Measures include brightness balance, resolution "
            "balance, balance between categories, bounding box height-to-width ratio balance, category/sample "
            "bounding box area balance, label proportion balance and label distribution balance "
            "(Bal-ML-1 through Bal-ML-8)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "feature", "bounding box", "data item"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.5.3",
        "source": SRC("6.5.3", "6 Data quality characteristics and quality measures", "6.5 Additional data quality characteristics", "6.5.3 Diversity"),
        "text": (
            "Diversity: the difference between samples in terms of target data. If most data records are alike, "
            "the model risks overfitting and reduced generalizability. Diversity represents the degree to which "
            "a dataset contains various ranges of different features, values, labels, clusters or sources. "
            "Generative data enhancement can improve diversity but fails if the original dataset has limited diversity. "
            "Diversity is closely related to representativeness and balance. Measures include label richness, "
            "relative label abundance and category size diversity (Div-ML-1 through Div-ML-3)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "overfitting", "data record", "cluster"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.5.4",
        "source": SRC("6.5.4", "6 Data quality characteristics and quality measures", "6.5 Additional data quality characteristics", "6.5.4 Effectiveness"),
        "text": (
            "Effectiveness: whether a dataset meets requirements for use in a specific ML task. For computer vision, "
            "this can be the lowest acceptable ratio of images meeting quality thresholds (e.g. brightness, resolution) "
            "to total images. For image classification, the lowest acceptable ratio of images in a category to total "
            "images. For object detection, the lowest acceptable ratio of images with bounding box area above a "
            "threshold. Measures include feature effectiveness, category size effectiveness and label effectiveness "
            "(Eft-ML-1 through Eft-ML-3)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "feature", "bounding box", "data label"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.5.5",
        "source": SRC("6.5.5", "6 Data quality characteristics and quality measures", "6.5 Additional data quality characteristics", "6.5.5 Identifiability"),
        "text": (
            "Identifiability: the capability to identify a PII principal directly or indirectly from a given set of "
            "personally identifiable information. Legal requirements in some jurisdictions can restrict activity "
            "involving identifiable data. De-identification processes can be applied to training, validation, "
            "testing and production data to reduce identifiability risk. Measure: identifiability ratio (Idn-ML-1), "
            "the ratio of data records that can be used for identifiability."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data record", "data item"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.5.6",
        "source": SRC("6.5.6", "6 Data quality characteristics and quality measures", "6.5 Additional data quality characteristics", "6.5.6 Relevance"),
        "text": (
            "Relevance: the degree to which a dataset (assuming accuracy, completeness, consistency etc.) is "
            "suitable for a given context. For ML, relevance means the selected features and their values are good "
            "predictors for the target variable. Features with no correlation to the target can be dropped to "
            "improve overall relevance. Measures include feature relevance (ratio of relevant features) and "
            "record relevance (Rel-ML-1, Rel-ML-2)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "feature", "data record"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.5.7",
        "source": SRC("6.5.7", "6 Data quality characteristics and quality measures", "6.5 Additional data quality characteristics", "6.5.7 Representativeness"),
        "text": (
            "Representativeness: the degree to which a dataset reflects the target population being studied. "
            "In supervised ML, training data are a subset of a larger population and production data are the "
            "target — when training data do not sufficiently represent production data, the model can fail. "
            "Representativeness is related to relevance: a non-representative dataset is unlikely to provide "
            "good predictors. Data biases can derive from the data selection or labelling process "
            "(see ISO/IEC TR 24027). Measure: representativeness ratio (Rep-ML-1), the ratio of target "
            "attributes found in the dataset to relevant attributes in the specific context."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data label", "target population"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.5.8",
        "source": SRC("6.5.8", "6 Data quality characteristics and quality measures", "6.5 Additional data quality characteristics", "6.5.8 Similarity"),
        "text": (
            "Similarity: the degree of similarity between samples in terms of interesting features, relevant for "
            "classification (supervised) and clustering (unsupervised) tasks. Both require adequate difference among "
            "samples to perform successfully. Models trained on highly similar images (e.g. from pixel shifts of "
            "few seeds) risk overfitting; data manipulation (rotation, shift) can improve generalizability but "
            "cannot compensate for severely limited seed data. Geometrically, a dataset of N records and M features "
            "is N vectors in M-dimensional space, where similarity associates to mutual vector positions. Measures "
            "include sample similarity, samples tightness (eigenvalue-based) and samples independency (PCA ratio) "
            "(Sim-ML-1 through Sim-ML-3)."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "overfitting", "cluster", "clustering algorithm", "feature"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#6.5.9",
        "source": SRC("6.5.9", "6 Data quality characteristics and quality measures", "6.5 Additional data quality characteristics", "6.5.9 Timeliness"),
        "text": (
            "Timeliness: the latency (ΔT1) between when a phenomenon occurs and when the recorded data are "
            "available for use. Differs from currentness (ΔT2, time since recording): if ΔT1 is too great, data "
            "may no longer be a good predictor. Critical for streaming data applications (e.g. securities "
            "transactions, reinforcement learning, near-real-time search queries). Measure: timeliness of "
            "data items (Tml-ML-1), the ratio of data items meeting timeliness requirements."
        ),
        "statement_type": "definition", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "data item"]
    },

    # ---- Clause 7 Implementation ----
    {
        "id": "ISO/IEC 5259-2:2024#7",
        "source": SRC("7", "7 Implementing a data quality model and data quality measures for an analytics or ML task"),
        "text": (
            "A general process for implementing a data quality model and measures includes: select appropriate "
            "data quality characteristics from this document; for each characteristic select and adapt measures "
            "until useful; if additional measures are needed, develop new ones following Annex A; revise requirements "
            "with acceptance criteria (threshold, range); apply measurement functions at appropriate data quality "
            "life cycle stages; assess whether each measurement result and the overall dataset meet requirements; "
            "apply improvement processes (see ISO/IEC 5259-4) if needed; and continuously monitor, improve and "
            "validate the quality process over the life cycle."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality model", "data quality measure", "measurement function", "data life cycle", "quality requirement"]
    },

    # ---- Clause 8 Reporting ----
    {
        "id": "ISO/IEC 5259-2:2024#8.1",
        "source": SRC("8.1", "8 Data quality reporting", "8.1 Data quality reporting framework"),
        "text": (
            "Data quality reporting provides documentation to stakeholders on data quality models, measures, "
            "measurement results and whether target data meet requirements. As data and quality change over time, "
            "reports should be revised on an appropriate schedule based on data quality risks. Reports should "
            "include the purpose, scope, revision schedule, criteria for concluding reporting, location and "
            "retention of reports, and detailed items covered in 8.3."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": ["ISO/IEC 5259-2:2024#8.3"],
        "terms_used": ["data quality model", "data quality measure", "measurement result", "target data", "quality requirement"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#8.2",
        "source": SRC("8.2", "8 Data quality reporting", "8.2 Data quality measure information"),
        "text": (
            "Figure 4 modifies the activity model from ISO 8000-8:2015 Annex D for analytics and ML, "
            "showing the structure of data quality measure information for quality reports. "
            "Data quality measure information includes documentation of measurement functions, target entities, "
            "properties and measurement results contextualized for the specific analytics or ML task."
        ),
        "statement_type": "note", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "measurement function", "measurement result"]
    },

    # ---- Annexes A–E ----
    {
        "id": "ISO/IEC 5259-2:2024#A",
        "source": SRC("A", "Annex A (informative) Design and document of a measurement function"),
        "text": (
            "Annex A provides a worked example of designing and documenting a measurement function for syntactic "
            "accuracy (Acc-I-1 from ISO/IEC 25024), showing how to refine the general measure into a context-specific "
            "version (Acc-I-1-IT-2) with detailed A (data values whose distance from domain is null) and B (number "
            "of domain values) components. Includes a comparison table demonstrating application to two databases."
        ),
        "statement_type": "example", "content_type": "informative",
        "related_requirements": [], "terms_used": ["measurement function", "data value"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#B",
        "source": SRC("B", "Annex B (informative) UML model of data quality measure framework"),
        "text": (
            "Annex B provides a UML class diagram showing the framework for data quality measures and their "
            "relationships, providing common vocabularies for the components of data quality measures "
            "(quality measure element, measurement function, quantity, quantity value, measurement result)."
        ),
        "statement_type": "example", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality measure", "measurement function", "quality measure element", "quantity", "quantity value", "measurement result"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#C",
        "source": SRC("C", "Annex C (informative) Overview of data quality characteristics"),
        "text": (
            "Annex C provides a consolidated table overview of all data quality characteristics defined in this "
            "document, grouped by category (inherent, inherent and system-dependent, system-dependent, additional), "
            "showing how measures are grouped and providing quick reference for organizations building a data "
            "quality model."
        ),
        "statement_type": "example", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality model", "data quality characteristic"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#D",
        "source": SRC("D", "Annex D (informative) Alternative groups of data quality characteristics"),
        "text": (
            "Annex D shows alternative groupings of data quality characteristics from different perspectives "
            "(e.g. by data life cycle stage relevance, by ML task type), enabling organizations to select "
            "characteristics most relevant to their specific analytics or ML context."
        ),
        "statement_type": "example", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality characteristic", "data life cycle"]
    },
    {
        "id": "ISO/IEC 5259-2:2024#E",
        "source": SRC("E", "Annex E (informative) Comparison between data quality characteristics of ISO/IEC 25012 and ISO/IEC 5259-2"),
        "text": (
            "Annex E provides a side-by-side comparison between the 15 data quality characteristics of "
            "ISO/IEC 25012 (accuracy through recoverability) and the corresponding characteristics in this "
            "document, noting where characteristics map directly and where additional characteristics specific "
            "to analytics and ML have been introduced. ISO/IEC 25012's confidentiality characteristic is not "
            "explicitly carried forward as a separate item in 5259-2."
        ),
        "statement_type": "example", "content_type": "informative",
        "related_requirements": [], "terms_used": ["data quality characteristic"]
    },
]

# ============================================================
# TERMINOLOGY
# ============================================================
terminology = [
    {"id": "ISO/IEC 5259-2:2024#3.1", "source": SRC("3.1", "3 Terms and definitions"), "term": "data", "definition": "re-interpretable representation of information in a formalized manner suitable for communication, interpretation, or processing", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#3.2", "source": SRC("3.2", "3 Terms and definitions"), "term": "data frame", "definition": "set of data records represented by a specific domain or purpose, with a shared structure of data items", "abbreviation": None, "synonyms": [], "see_also": ["data record", "data item"]},
    {"id": "ISO/IEC 5259-2:2024#3.3", "source": SRC("3.3", "3 Terms and definitions"), "term": "data type", "definition": "categorization of an abstract set of possible values, characteristics, and set of operations for an attribute", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#3.4", "source": SRC("3.4", "3 Terms and definitions"), "term": "data value", "definition": "content of data item", "abbreviation": None, "synonyms": [], "see_also": ["data item"]},
    {"id": "ISO/IEC 5259-2:2024#3.5", "source": SRC("3.5", "3 Terms and definitions"), "term": "empty data item", "definition": "data item whose data value has no value, i.e. Null or None", "abbreviation": None, "synonyms": [], "see_also": ["data item", "data value"]},
    {"id": "ISO/IEC 5259-2:2024#3.6", "source": SRC("3.6", "3 Terms and definitions"), "term": "entity", "definition": "concrete or abstract thing in the domain under consideration", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#3.7", "source": SRC("3.7", "3 Terms and definitions"), "term": "raw data", "definition": "data in its originally acquired, direct form from its source before subsequent processing", "abbreviation": None, "synonyms": [], "see_also": ["data"]},
    {"id": "ISO/IEC 5259-2:2024#3.8", "source": SRC("3.8", "3 Terms and definitions"), "term": "target data", "definition": "data used in an analytics or ML task whose quality is measured", "abbreviation": None, "synonyms": [], "see_also": ["data"]},
    {"id": "ISO/IEC 5259-2:2024#3.9", "source": SRC("3.9", "3 Terms and definitions"), "term": "target population", "definition": "population of interest in the analytics or ML project to which inferences are to be made", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#3.10", "source": SRC("3.10", "3 Terms and definitions"), "term": "data quality subject", "definition": "entity affected by data quality", "abbreviation": None, "synonyms": [], "see_also": ["entity"]},
    {"id": "ISO/IEC 5259-2:2024#3.11", "source": SRC("3.11", "3 Terms and definitions"), "term": "quality measure element", "definition": "measure defined in terms of a property and the measurement method for quantifying it, including optionally the transformation by a mathematical function", "abbreviation": None, "synonyms": [], "see_also": ["data quality measure"]},
    {"id": "ISO/IEC 5259-2:2024#3.12", "source": SRC("3.12", "3 Terms and definitions"), "term": "quantity", "definition": "property of a phenomenon, body, or substance, where the property has a magnitude that can be expressed as a number and a reference", "abbreviation": None, "synonyms": [], "see_also": ["quantity value"]},
    {"id": "ISO/IEC 5259-2:2024#3.13", "source": SRC("3.13", "3 Terms and definitions"), "term": "quantity value", "definition": "number and reference together expressing magnitude of a quantity", "abbreviation": None, "synonyms": [], "see_also": ["quantity"]},
    {"id": "ISO/IEC 5259-2:2024#3.14", "source": SRC("3.14", "3 Terms and definitions"), "term": "measurement function", "definition": "algorithm or calculation performed to combine one or more quality measure elements", "abbreviation": None, "synonyms": [], "see_also": ["quality measure element"]},
    {"id": "ISO/IEC 5259-2:2024#3.15", "source": SRC("3.15", "3 Terms and definitions"), "term": "measurement result", "definition": "set of quantity values being attributed to a measurand together with any other available relevant information", "abbreviation": None, "synonyms": [], "see_also": ["quantity value"]},
    {"id": "ISO/IEC 5259-2:2024#3.16", "source": SRC("3.16", "3 Terms and definitions"), "term": "measure (noun)", "definition": "variable to which a value is assigned as the result of measurement; the plural 'measures' refers collectively to base measures, derived measures and indicators", "abbreviation": None, "synonyms": [], "see_also": ["data quality measure"]},
    {"id": "ISO/IEC 5259-2:2024#3.17", "source": SRC("3.17", "3 Terms and definitions"), "term": "measure (verb)", "definition": "make a measurement", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#3.18", "source": SRC("3.18", "3 Terms and definitions"), "term": "bounding box", "definition": "rectangular region enclosing annotated object", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#3.19", "source": SRC("3.19", "3 Terms and definitions"), "term": "cluster", "definition": "automatically induced category of elements that are part of the dataset and that share common attributes", "abbreviation": None, "synonyms": [], "see_also": ["clustering algorithm"]},
    {"id": "ISO/IEC 5259-2:2024#3.20", "source": SRC("3.20", "3 Terms and definitions"), "term": "clustering algorithm", "definition": "algorithm which groups clusters from input data", "abbreviation": None, "synonyms": [], "see_also": ["cluster"]},
    {"id": "ISO/IEC 5259-2:2024#3.21", "source": SRC("3.21", "3 Terms and definitions"), "term": "overfitting", "definition": "creating a model which fits the training data too precisely and fails to generalize on new data, caused by learning from non-essential features, excessive noise, training-production distribution mismatch, or model over-complexity", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#3.22", "source": SRC("3.22", "3 Terms and definitions"), "term": "fidelity", "definition": "degree to which a model or simulation reproduces the state and behaviour of a real-world object or the perception of it in a measurable or perceivable manner", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#3.23", "source": SRC("3.23", "3 Terms and definitions"), "term": "maintainability", "definition": "ability of a functional unit, under given conditions of use, to be retained in, or restored to, a state in which it can perform a required function when maintenance is performed under given conditions and using stated procedures and resources", "abbreviation": None, "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#3.24", "source": SRC("3.24", "3 Terms and definitions"), "term": "reliability", "definition": "consistency with which an assessment measures", "abbreviation": None, "synonyms": [], "see_also": ["validity"]},
    {"id": "ISO/IEC 5259-2:2024#3.25", "source": SRC("3.25", "3 Terms and definitions"), "term": "validity", "definition": "extent to which an assessment achieves its aim by measuring what it is supposed to measure and producing results which can be used for their intended purpose", "abbreviation": None, "synonyms": [], "see_also": ["reliability"]},
    # -- Clause 4 abbreviated terms --
    {"id": "ISO/IEC 5259-2:2024#4-AI", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "artificial intelligence", "definition": "", "abbreviation": "AI", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#4-CSV", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "comma separated values", "definition": "", "abbreviation": "CSV", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#4-HDF", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "hierarchical data format", "definition": "", "abbreviation": "HDF", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#4-JSON", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "JavaScript object notation", "definition": "", "abbreviation": "JSON", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#4-ML", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "machine learning", "definition": "", "abbreviation": "ML", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#4-IP", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "internet protocol", "definition": "", "abbreviation": "IP", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#4-PII", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "personally identifiable information", "definition": "", "abbreviation": "PII", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#4-QM", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "quality measure", "definition": "", "abbreviation": "QM", "synonyms": [], "see_also": []},
    {"id": "ISO/IEC 5259-2:2024#4-UML", "source": SRC("4", "4 Symbols and abbreviated terms"), "term": "unified modelling language", "definition": "", "abbreviation": "UML", "synonyms": [], "see_also": []},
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

OUT = Path("data/standards/iso_iec_5259-2_2024.json")
OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {len(requirements)} reqs, {len(informative)} informative, {len(terminology)} terms → {OUT}")
print(f"File size: {OUT.stat().st_size} bytes")
