"""规范性要求库。"""
from __future__ import annotations

from ..models import ModalVerb, Requirement, StatementType
from .base import BaseStore


class RequirementsStore(BaseStore[Requirement]):
    """存放 shall / should / may 等规范性条款，强调精确召回与可追溯。"""

    def _key(self, record: Requirement) -> str:
        return record.id

    def by_standard(self, standard: str) -> list[Requirement]:
        return [r for r in self if r.source.standard == standard]

    def by_asil(self, level: str) -> list[Requirement]:
        target = level.upper()
        return [r for r in self if target in (a.upper() for a in r.applicability.asil)]

    def by_statement_type(self, statement_type: StatementType) -> list[Requirement]:
        return [r for r in self if r.statement_type == statement_type]

    def mandatory(self) -> list[Requirement]:
        """仅返回强制要求（shall）。"""
        return [r for r in self if r.modal_verb == ModalVerb.SHALL]

    def search(self, query: str, *, limit: int = 10) -> list[Requirement]:
        # TODO: 接入精确/语义检索；规范性内容更适合关键词+结构化精确召回。
        q = query.lower()
        hits = [r for r in self if q in r.text.lower()]
        return hits[:limit]
