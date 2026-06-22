"""资料性内容库。"""
from __future__ import annotations

from ..models import InformativeItem, StatementType
from .base import BaseStore


class InformativeStore(BaseStore[InformativeItem]):
    """存放 NOTE / EXAMPLE / Rationale 等资料性内容，供解释与措辞参考。"""

    def _key(self, record: InformativeItem) -> str:
        return record.id

    def by_statement_type(self, statement_type: StatementType) -> list[InformativeItem]:
        return [i for i in self if i.statement_type == statement_type]

    def for_requirement(self, requirement_id: str) -> list[InformativeItem]:
        """返回与某条要求关联的资料性内容。"""
        return [i for i in self if requirement_id in i.related_requirements]

    def search(self, query: str, *, limit: int = 10) -> list[InformativeItem]:
        # TODO: 资料性内容更适合语义检索；当前为子串匹配占位。
        q = query.lower()
        hits = [i for i in self if q in i.text.lower()]
        return hits[:limit]
