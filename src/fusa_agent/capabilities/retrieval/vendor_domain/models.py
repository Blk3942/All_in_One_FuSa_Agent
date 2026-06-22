"""功能安全标准知识的数据模型。

定义标准条款提取所需的枚举与记录结构，是四个领域库共享的基础。
所有记录均携带来源锚点（SourceRef）以保证可追溯性。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ContentType(str, Enum):
    """ISO/IEC Directives 对内容性质的划分，并扩展法规性质。"""

    NORMATIVE = "normative"      # 规范性：符合标准必须遵守
    INFORMATIVE = "informative"  # 资料性：仅供理解，不构成要求
    # 法规扩展（如 EU AI Act）：法律义务 / 法律许可，性质等同规范性
    LEGAL_OBLIGATION = "legal_obligation"  # 法律义务（强制）
    LEGAL_PERMISSION = "legal_permission"  # 法律许可（豁免/允许）


class StatementType(str, Enum):
    """条款语句类型。"""

    REQUIREMENT = "requirement"        # 要求（shall）
    RECOMMENDATION = "recommendation"  # 推荐（should）
    PERMISSION = "permission"          # 许可（may）
    CAPABILITY = "capability"          # 可能性/能力（can）
    NOTE = "note"                      # 注
    EXAMPLE = "example"                # 示例
    DEFINITION = "definition"          # 术语定义
    RATIONALE = "rationale"            # 理由/背景
    # 法规扩展（如 EU AI Act）
    EXCEPTION = "exception"            # 豁免/例外条款
    WORK_PRODUCT = "work_product"      # 工作成果/文档要求（如 Annex IV 技术文档）
    PROHIBITION = "prohibition"        # 禁止行为（Art.5）
    CLASSIFICATION = "classification"  # 分类规则（Art.6-7 / Annex III）


class ModalVerb(str, Enum):
    """情态动词——区分规范性强度的关键信号。"""

    SHALL = "shall"
    SHOULD = "should"
    MAY = "may"
    CAN = "can"
    NONE = "none"
    # 法规扩展（EU AI Act 等）
    SHALL_NOT = "shall not"            # 禁止
    IS_EMPOWERED_TO = "is empowered to"  # 授权（委托立法等）


@dataclass
class SourceRef:
    """来源锚点：保证每条记录可回溯到具体标准条款。"""

    standard: str                                         # 如 "ISO 26262-6"
    edition: str | None = None                            # 如 "2018"
    clause_path: list[str] = field(default_factory=list)  # 章节层级路径
    clause_id: str | None = None                          # 如 "7.4.3"

    @property
    def anchor(self) -> str:
        """生成稳定锚点，如 'ISO 26262-6:2018#7.4.3'。"""
        base = self.standard
        if self.edition:
            base = f"{base}:{self.edition}"
        if self.clause_id:
            base = f"{base}#{self.clause_id}"
        return base


@dataclass
class Applicability:
    """适用范围：用于按 ASIL/SIL、生命周期阶段等过滤。

    法规（如 EU AI Act）无 ASIL/SIL，改用 actor（角色义务主体）+
    ai_category（AI 风险分类）描述适用对象。
    """

    asil: list[str] = field(default_factory=list)  # 如 ["B", "C", "D"]
    sil: list[str] = field(default_factory=list)   # IEC 61508 的 SIL
    lifecycle_phase: str | None = None
    object_type: str | None = None                 # process | product | method
    # 法规扩展（EU AI Act 等）
    actor: str | None = None        # provider | deployer | importer | distributor ...
    ai_category: str | None = None  # prohibited | high-risk | GPAI | limited-risk ...


@dataclass
class Requirement:
    """规范性条款（requirement / recommendation / permission）。"""

    id: str
    source: SourceRef
    text: str
    statement_type: StatementType = StatementType.REQUIREMENT
    modal_verb: ModalVerb = ModalVerb.SHALL
    content_type: ContentType = ContentType.NORMATIVE
    applicability: Applicability = field(default_factory=Applicability)
    references: list[str] = field(default_factory=list)  # 引用的其它条款 id
    terms_used: list[str] = field(default_factory=list)  # 涉及的术语
    text_cn: str | None = None  # 中文条款（如 EU AI Act 译文 / GB/T 句式）


@dataclass
class InformativeItem:
    """资料性内容（NOTE / EXAMPLE / Rationale）。"""

    id: str
    source: SourceRef
    text: str
    statement_type: StatementType = StatementType.NOTE
    content_type: ContentType = ContentType.INFORMATIVE
    related_requirements: list[str] = field(default_factory=list)
    terms_used: list[str] = field(default_factory=list)
    text_cn: str | None = None  # 中文译文（如 EU AI Act / GB/T 句式）


@dataclass
class TermDefinition:
    """术语定义（跨标准，可能存在同名不同义）。"""

    id: str
    source: SourceRef
    term: str
    definition: str
    abbreviation: str | None = None
    synonyms: list[str] = field(default_factory=list)
    see_also: list[str] = field(default_factory=list)  # 关联术语 id
    term_cn: str | None = None        # 中文术语
    definition_cn: str | None = None  # 中文定义


@dataclass
class DraftingPattern:
    """写作句式 / 措辞模板，用于生成符合规范的新条款。"""

    id: str
    name: str
    template: str                                   # 含占位符，如 "{subject} shall {action}."
    statement_type: StatementType = StatementType.REQUIREMENT
    placeholders: list[str] = field(default_factory=list)
    example: str | None = None
    source: SourceRef | None = None
    notes: str | None = None
