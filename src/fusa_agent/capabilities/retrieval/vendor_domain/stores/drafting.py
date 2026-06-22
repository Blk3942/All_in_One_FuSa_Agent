"""写作句式 / 措辞模板库。"""
from __future__ import annotations

from ..models import DraftingPattern, StatementType
from .base import BaseStore


class DraftingPatternsStore(BaseStore[DraftingPattern]):
    """沉淀符合 ISO/IEC Directives 的条款句式模板，供生成新标准时复用。"""

    def _key(self, record: DraftingPattern) -> str:
        return record.id

    def by_statement_type(self, statement_type: StatementType) -> list[DraftingPattern]:
        return [p for p in self if p.statement_type == statement_type]

    def render(self, pattern_id: str, **values: str) -> str:
        """用给定占位符值渲染模板。"""
        pattern = self.get(pattern_id)
        if pattern is None:
            raise KeyError(f"未找到模板: {pattern_id}")
        # TODO: 校验 values 是否覆盖 pattern.placeholders 并符合措辞规则。
        return pattern.template.format(**values)

    def search(self, query: str, *, limit: int = 10) -> list[DraftingPattern]:
        q = query.lower()
        hits = [p for p in self if q in p.name.lower() or q in p.template.lower()]
        return hits[:limit]
