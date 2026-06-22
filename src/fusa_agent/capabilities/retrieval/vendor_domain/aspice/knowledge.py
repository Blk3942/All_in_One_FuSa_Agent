"""Automotive SPICE（PAM/PRM）知识库聚合入口。

将过程维度、能力维度、信息项目录、术语与指南组合为统一访问层，
并提供跨维度追溯能力：

- processes          过程维度（PRM）：过程 + Outcomes
- base_practices     L1 性能指标（Base Practice）
- process_attributes 能力维度：过程属性（PA）+ Generic Practice（GP）
- information_items  输出信息项特征目录（Annex B）
- terminology        术语 / 缩略语（复用通用术语库）
- guidance           资料性指南 / 图 / 关键概念（复用 InformativeStore）

所有记录均带来源锚点（SourceRef），保证可追溯。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..stores import InformativeStore, TerminologyStore
from .models import BasePractice, InformationItem
from .stores import (
    BasePracticeStore,
    InformationItemStore,
    ProcessAttributeStore,
    ProcessStore,
)


@dataclass
class AspiceKnowledgeBase:
    """Automotive SPICE 评估模型知识库。"""

    processes: ProcessStore = field(default_factory=ProcessStore)
    base_practices: BasePracticeStore = field(default_factory=BasePracticeStore)
    process_attributes: ProcessAttributeStore = field(
        default_factory=ProcessAttributeStore
    )
    information_items: InformationItemStore = field(
        default_factory=InformationItemStore
    )
    terminology: TerminologyStore = field(default_factory=TerminologyStore)
    guidance: InformativeStore = field(default_factory=InformativeStore)

    def context_for_process(self, process_id: str) -> dict[str, Any]:
        """汇集某过程的完整上下文：过程本体 + Base Practices + 涉及的输出信息项。"""
        process = self.processes.get(process_id)
        if process is None:
            raise KeyError(f"未找到过程: {process_id}")

        bps = self.base_practices.for_process(process_id)
        item_ids: list[str] = []
        for bp in bps:
            for iid in bp.output_information_items:
                if iid not in item_ids:
                    item_ids.append(iid)
        items = [ii for ii in (self.information_items.get(i) for i in item_ids) if ii]

        return {
            "process": process,
            "base_practices": bps,
            "information_items": items,
        }

    def outcome_coverage(self, process_id: str) -> dict[str, list[BasePractice]]:
        """返回某过程每个 outcome 由哪些 Base Practice 覆盖（追溯校验用）。"""
        process = self.processes.get(process_id)
        if process is None:
            raise KeyError(f"未找到过程: {process_id}")
        coverage: dict[str, list[BasePractice]] = {o.id: [] for o in process.outcomes}
        for bp in self.base_practices.for_process(process_id):
            for oid in bp.related_outcomes:
                coverage.setdefault(oid, []).append(bp)
        return coverage

    def information_items_for(self, process_id: str) -> list[InformationItem]:
        """返回某过程涉及的全部输出信息项特征（去重）。"""
        return self.context_for_process(process_id)["information_items"]
