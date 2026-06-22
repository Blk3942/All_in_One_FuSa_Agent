"""Automotive SPICE 专用知识库（Store）。

复用上层 ``stores.base.BaseStore`` 的增/查/删/遍历能力，
新增针对过程维度与能力维度的检索辅助方法。
"""
from __future__ import annotations

from ..stores.base import BaseStore
from .models import BasePractice, InformationItem, Process, ProcessAttribute


class ProcessStore(BaseStore[Process]):
    """过程维度库（PRM）。"""

    def _key(self, record: Process) -> str:
        return record.id

    def by_group(self, group: str) -> list[Process]:
        target = group.upper()
        return [p for p in self if p.group.upper() == target]

    def by_category(self, category: str) -> list[Process]:
        return [p for p in self if p.category == category]

    def search(self, query: str, *, limit: int = 10) -> list[Process]:
        q = query.lower()
        hits = [
            p
            for p in self
            if q in p.id.lower() or q in p.name.lower() or q in p.purpose.lower()
        ]
        return hits[:limit]


class BasePracticeStore(BaseStore[BasePractice]):
    """基础实践库（L1 性能指标）。"""

    def _key(self, record: BasePractice) -> str:
        return record.id

    def for_process(self, process_id: str) -> list[BasePractice]:
        return [bp for bp in self if bp.process_id == process_id]

    def for_outcome(self, process_id: str, outcome_id: str) -> list[BasePractice]:
        return [
            bp
            for bp in self
            if bp.process_id == process_id and outcome_id in bp.related_outcomes
        ]

    def search(self, query: str, *, limit: int = 10) -> list[BasePractice]:
        q = query.lower()
        hits = [bp for bp in self if q in bp.title.lower() or q in bp.text.lower()]
        return hits[:limit]


class ProcessAttributeStore(BaseStore[ProcessAttribute]):
    """能力维度库（过程属性 + 通用实践）。"""

    def _key(self, record: ProcessAttribute) -> str:
        return record.id

    def by_level(self, level: int) -> list[ProcessAttribute]:
        return [pa for pa in self if pa.capability_level == level]

    def up_to_level(self, level: int) -> list[ProcessAttribute]:
        """返回达到某能力等级所需的全部过程属性（含较低等级）。"""
        return [pa for pa in self if 1 <= pa.capability_level <= level]

    def search(self, query: str, *, limit: int = 10) -> list[ProcessAttribute]:
        q = query.lower()
        hits = [pa for pa in self if q in pa.id.lower() or q in pa.name.lower()]
        return hits[:limit]


class InformationItemStore(BaseStore[InformationItem]):
    """输出信息项特征库（Annex B）。"""

    def _key(self, record: InformationItem) -> str:
        return record.id

    def search(self, query: str, *, limit: int = 10) -> list[InformationItem]:
        q = query.lower()
        hits = [
            ii
            for ii in self
            if q in ii.id.lower()
            or q in ii.name.lower()
            or any(q in c.lower() for c in ii.characteristics)
        ]
        return hits[:limit]
