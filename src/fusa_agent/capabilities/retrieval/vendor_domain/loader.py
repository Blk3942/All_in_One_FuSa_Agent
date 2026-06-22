"""标准知识的 JSON 持久化：加载 / 保存。

数据文件格式（顶层）::

    {
      "standard": "ISO 26262-2",
      "edition": "2018",
      "title": "...",
      "note": "提取说明（如 text 为改写而非原文）",
      "requirements": [ {...}, ... ],
      "informative": [ {...}, ... ],
      "terminology": [ {...}, ... ],
      "drafting_patterns": [ {...}, ... ]
    }

各记录的字段与 models.py 中的 dataclass 对应。
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .knowledge import StandardKnowledgeBase
from .models import (
    Applicability,
    ContentType,
    DraftingPattern,
    InformativeItem,
    ModalVerb,
    Requirement,
    SourceRef,
    StatementType,
    TermDefinition,
)


def _source_from_dict(data: dict[str, Any]) -> SourceRef:
    return SourceRef(
        standard=data["standard"],
        edition=data.get("edition"),
        clause_path=list(data.get("clause_path", [])),
        clause_id=data.get("clause_id"),
    )


def _applicability_from_dict(data: dict[str, Any] | None) -> Applicability:
    data = data or {}
    return Applicability(
        asil=list(data.get("asil", [])),
        sil=list(data.get("sil", [])),
        lifecycle_phase=data.get("lifecycle_phase"),
        object_type=data.get("object_type"),
        actor=data.get("actor"),
        ai_category=data.get("ai_category"),
    )


def _statement_type(value: Any, default: str = "requirement") -> StatementType:
    """稳健解析语句类型：未知值回退到 default（不阻断加载）。"""
    try:
        return StatementType(value if value else default)
    except ValueError:
        return StatementType(default)


def _modal_verb(value: Any) -> ModalVerb:
    """稳健解析情态动词：空串/缺失 -> none；未知值 -> none。"""
    try:
        return ModalVerb(value if value else "none")
    except ValueError:
        return ModalVerb.NONE


def _content_type(value: Any, default: str = "normative") -> ContentType:
    try:
        return ContentType(value if value else default)
    except ValueError:
        return ContentType(default)


def requirement_from_dict(data: dict[str, Any]) -> Requirement:
    return Requirement(
        id=data["id"],
        source=_source_from_dict(data["source"]),
        text=data["text"],
        text_cn=data.get("text_cn"),
        statement_type=_statement_type(data.get("statement_type"), "requirement"),
        modal_verb=_modal_verb(data.get("modal_verb")),
        content_type=_content_type(data.get("content_type"), "normative"),
        applicability=_applicability_from_dict(data.get("applicability")),
        references=list(data.get("references", [])),
        terms_used=list(data.get("terms_used", [])),
    )


def informative_from_dict(data: dict[str, Any]) -> InformativeItem:
    return InformativeItem(
        id=data["id"],
        source=_source_from_dict(data["source"]),
        text=data["text"],
        text_cn=data.get("text_cn"),
        statement_type=_statement_type(data.get("statement_type"), "note"),
        content_type=_content_type(data.get("content_type"), "informative"),
        related_requirements=list(data.get("related_requirements", [])),
        terms_used=list(data.get("terms_used", [])),
    )


def term_from_dict(data: dict[str, Any]) -> TermDefinition:
    return TermDefinition(
        id=data["id"],
        source=_source_from_dict(data["source"]),
        term=data["term"],
        term_cn=data.get("term_cn"),
        definition=data["definition"],
        definition_cn=data.get("definition_cn"),
        abbreviation=data.get("abbreviation"),
        synonyms=list(data.get("synonyms", [])),
        see_also=list(data.get("see_also", [])),
    )


def pattern_from_dict(data: dict[str, Any]) -> DraftingPattern:
    source = data.get("source")
    return DraftingPattern(
        id=data["id"],
        name=data["name"],
        template=data["template"],
        statement_type=StatementType(data.get("statement_type", "requirement")),
        placeholders=list(data.get("placeholders", [])),
        example=data.get("example"),
        source=_source_from_dict(source) if source else None,
        notes=data.get("notes"),
    )


def load_into(kb: StandardKnowledgeBase, path: str | Path) -> StandardKnowledgeBase:
    """将一个 JSON 数据文件加载进既有知识库（可多次调用以合并多个标准）。"""
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    for raw in payload.get("requirements", []):
        kb.requirements.upsert(requirement_from_dict(raw))
    # 法规分级规则（如 EU AI Act Art.5–7 / Annex III）：复用 requirement schema，
    # 与规范性要求一并纳入 requirements 库，可经 content_type/applicability 区分。
    for raw in payload.get("classification_rules", []):
        kb.requirements.upsert(requirement_from_dict(raw))
    for raw in payload.get("informative", []):
        kb.informative.upsert(informative_from_dict(raw))
    for raw in payload.get("terminology", []):
        kb.terminology.upsert(term_from_dict(raw))
    for raw in payload.get("drafting_patterns", []):
        kb.drafting.upsert(pattern_from_dict(raw))
    return kb


def load_knowledge_base(*paths: str | Path) -> StandardKnowledgeBase:
    """从一个或多个 JSON 数据文件构建知识库。"""
    kb = StandardKnowledgeBase()
    for path in paths:
        load_into(kb, path)
    return kb


def save_knowledge_base(
    kb: StandardKnowledgeBase,
    path: str | Path,
    *,
    standard: str = "",
    edition: str | None = None,
    title: str = "",
    note: str = "",
) -> None:
    """将知识库导出为 JSON 数据文件。"""
    payload: dict[str, Any] = {
        "standard": standard,
        "edition": edition,
        "title": title,
        "note": note,
        "requirements": [asdict(r) for r in kb.requirements.all()],
        "informative": [asdict(i) for i in kb.informative.all()],
        "terminology": [asdict(t) for t in kb.terminology.all()],
        "drafting_patterns": [asdict(p) for p in kb.drafting.all()],
    }
    Path(path).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
