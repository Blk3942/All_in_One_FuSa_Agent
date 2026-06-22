"""功能安全标准知识库聚合入口。

将四个领域库组合为统一访问层，并提供跨库追溯能力：
- requirements   规范性要求（shall/should/may）
- informative    资料性内容（NOTE/EXAMPLE/Rationale）
- terminology    跨标准术语定义
- drafting       写作句式 / 措辞模板

设计要点：所有记录均带来源锚点（SourceRef），保证可追溯。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .models import Requirement, TermDefinition
from .stores import (
    DraftingPatternsStore,
    InformativeStore,
    RequirementsStore,
    TerminologyStore,
)


@dataclass
class StandardKnowledgeBase:
    """四库聚合的标准知识库。"""

    requirements: RequirementsStore = field(default_factory=RequirementsStore)
    informative: InformativeStore = field(default_factory=InformativeStore)
    terminology: TerminologyStore = field(default_factory=TerminologyStore)
    drafting: DraftingPatternsStore = field(default_factory=DraftingPatternsStore)

    def context_for(self, requirement_id: str) -> dict[str, Any]:
        """汇集某条要求的完整上下文：要求本体 + 关联资料 + 涉及术语。

        供 RAG 检索增强与可追溯生成使用。
        """
        requirement = self.requirements.get(requirement_id)
        if requirement is None:
            raise KeyError(f"未找到要求: {requirement_id}")

        terms: list[TermDefinition] = []
        for term_name in requirement.terms_used:
            terms.extend(self.terminology.lookup(term_name))

        return {
            "requirement": requirement,
            "informative": self.informative.for_requirement(requirement_id),
            "terms": terms,
            "references": requirement.references,
        }

    def resolve_references(self, requirement_id: str) -> list[Requirement]:
        """解析某条要求引用到的其它要求（同库内）。"""
        requirement = self.requirements.get(requirement_id)
        if requirement is None:
            return []
        resolved = (self.requirements.get(ref) for ref in requirement.references)
        return [r for r in resolved if r is not None]

    # TODO: 接入持久化（JSON/DB）与统一检索（精确 + 语义）。
