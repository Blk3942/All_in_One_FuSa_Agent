"""知识切块：把知识库记录转为带稳定元数据的检索 chunk。

每个 chunk 是检索的最小单元，携带：
- chunk_id：稳定唯一标识（= 记录 id，保证增量更新可定位）
- text：用于编码/检索的正文（英文原文 + 中文，合并以兼顾中英查询）
- kind：requirement | classification | informative | term
- 元数据：standard / edition / clause_id / anchor / content_type ...

设计要点：chunk 与来源记录一一对应，新增/更新 knowledge 时按 chunk_id
增量入索引即可，无需重算全量。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .vendor_domain.knowledge import StandardKnowledgeBase

@dataclass
class Chunk:
    """检索最小单元。"""

    chunk_id: str
    text: str                       # 编码/检索正文
    kind: str                       # requirement|classification|informative|term
    standard: str = ""
    edition: str | None = None
    clause_id: str | None = None
    anchor: str = ""                # 稳定锚点，如 ISO 26262-6:2018#7.4.3
    content_type: str = ""
    text_cn: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def index_text(self) -> str:
        """稀疏检索用文本：正文 + 锚点/条款号（让条款号可被精确命中）。"""
        extra = " ".join(p for p in (self.anchor, self.clause_id or "") if p)
        return f"{self.text}\n{extra}".strip()

    def to_dict(self) -> dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "text": self.text,
            "kind": self.kind,
            "standard": self.standard,
            "edition": self.edition,
            "clause_id": self.clause_id,
            "anchor": self.anchor,
            "content_type": self.content_type,
            "text_cn": self.text_cn,
            "meta": self.meta,
        }


def _combined_text(*parts: str | None) -> str:
    """合并英文原文与中文译文，兼顾中英查询召回。"""
    return "\n".join(p.strip() for p in parts if p and p.strip())


def chunks_from_kb(kb: StandardKnowledgeBase) -> list[Chunk]:
    """把整个知识库展开为 chunk 列表。"""
    out: list[Chunk] = []

    for r in kb.requirements.all():
        kind = "classification" if r.content_type.value in ("legal_obligation", "legal_permission") and str(r.id).find("classification") >= 0 else "requirement"
        out.append(
            Chunk(
                chunk_id=r.id,
                text=_combined_text(r.text, r.text_cn),
                kind=kind,
                standard=r.source.standard,
                edition=r.source.edition,
                clause_id=r.source.clause_id,
                anchor=r.source.anchor,
                content_type=r.content_type.value,
                text_cn=r.text_cn,
                meta={
                    "statement_type": r.statement_type.value,
                    "modal_verb": r.modal_verb.value,
                    "asil": r.applicability.asil,
                    "actor": r.applicability.actor,
                    "ai_category": r.applicability.ai_category,
                    "terms_used": r.terms_used,
                },
            )
        )

    for i in kb.informative.all():
        out.append(
            Chunk(
                chunk_id=i.id,
                text=_combined_text(i.text, i.text_cn),
                kind="informative",
                standard=i.source.standard,
                edition=i.source.edition,
                clause_id=i.source.clause_id,
                anchor=i.source.anchor,
                content_type=i.content_type.value,
                text_cn=i.text_cn,
                meta={"statement_type": i.statement_type.value},
            )
        )

    for t in kb.terminology.all():
        term_text = _combined_text(
            f"{t.term}: {t.definition}",
            f"{t.term_cn}: {t.definition_cn}" if t.term_cn or t.definition_cn else None,
        )
        out.append(
            Chunk(
                chunk_id=t.id,
                text=term_text,
                kind="term",
                standard=t.source.standard,
                edition=t.source.edition,
                clause_id=t.source.clause_id,
                anchor=t.source.anchor,
                content_type="definition",
                text_cn=t.term_cn,
                meta={"term": t.term, "abbreviation": t.abbreviation},
            )
        )

    # 过滤空文本
    return [c for c in out if c.text.strip()]


def chunk_standard_file(path) -> list[Chunk]:
    """从单个标准 JSON 文件构建 chunk（增量入索引的基本单位）。"""
    from .vendor_domain.loader import load_into

    kb = StandardKnowledgeBase()
    load_into(kb, path)
    return chunks_from_kb(kb)
