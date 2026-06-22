"""术语定义库。"""
from __future__ import annotations

from ..models import TermDefinition
from .base import BaseStore


class TerminologyStore(BaseStore[TermDefinition]):
    """跨标准术语定义库；同一术语在不同标准可能有不同定义，故按 id 存储。"""

    def _key(self, record: TermDefinition) -> str:
        return record.id

    def lookup(self, term: str) -> list[TermDefinition]:
        """按术语名/缩写/同义词查找（可能命中多个标准的不同定义）。"""
        target = term.strip().lower()
        return [
            d
            for d in self
            if d.term.lower() == target
            or (d.abbreviation is not None and d.abbreviation.lower() == target)
            or target in (s.lower() for s in d.synonyms)
        ]

    def by_standard(self, standard: str) -> list[TermDefinition]:
        return [d for d in self if d.source.standard == standard]

    def search(self, query: str, *, limit: int = 10) -> list[TermDefinition]:
        q = query.lower()
        hits = [d for d in self if q in d.term.lower() or q in d.definition.lower()]
        return hits[:limit]
