"""Automotive SPICE 知识的 JSON 持久化：加载 / 保存。

数据文件格式（顶层）::

    {
      "standard": "Automotive SPICE",
      "edition": "4.0",
      "title": "...",
      "note": "提取说明",
      "processes": [ {...}, ... ],
      "base_practices": [ {...}, ... ],
      "process_attributes": [ {...}, ... ],
      "information_items": [ {...}, ... ],
      "terminology": [ {...}, ... ],
      "guidance": [ {...}, ... ]
    }

各记录字段与 aspice/models.py 中的 dataclass 对应；
``terminology`` / ``guidance`` 复用上层 loader 的解析函数。
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from ..loader import informative_from_dict, term_from_dict
from ..models import SourceRef
from .knowledge import AspiceKnowledgeBase
from .models import (
    Achievement,
    BasePractice,
    GenericPractice,
    InformationItem,
    Outcome,
    Process,
    ProcessAttribute,
)


def _source_from_dict(data: dict[str, Any] | None) -> SourceRef | None:
    if not data:
        return None
    return SourceRef(
        standard=data["standard"],
        edition=data.get("edition"),
        clause_path=list(data.get("clause_path", [])),
        clause_id=data.get("clause_id"),
    )


def process_from_dict(data: dict[str, Any]) -> Process:
    return Process(
        id=data["id"],
        name=data["name"],
        group=data["group"],
        group_name=data.get("group_name", ""),
        category=data.get("category", ""),
        purpose=data.get("purpose", ""),
        outcomes=[Outcome(id=str(o["id"]), text=o["text"]) for o in data.get("outcomes", [])],
        output_information_items=list(data.get("output_information_items", [])),
        source=_source_from_dict(data.get("source")),
    )


def base_practice_from_dict(data: dict[str, Any]) -> BasePractice:
    return BasePractice(
        id=data["id"],
        process_id=data["process_id"],
        title=data.get("title", ""),
        text=data.get("text", ""),
        related_outcomes=[str(o) for o in data.get("related_outcomes", [])],
        output_information_items=list(data.get("output_information_items", [])),
        notes=list(data.get("notes", [])),
        source=_source_from_dict(data.get("source")),
    )


def process_attribute_from_dict(data: dict[str, Any]) -> ProcessAttribute:
    return ProcessAttribute(
        id=data["id"],
        capability_level=int(data["capability_level"]),
        name=data.get("name", ""),
        scope=data.get("scope", ""),
        achievements=[
            Achievement(id=str(a["id"]), text=a["text"]) for a in data.get("achievements", [])
        ],
        generic_practices=[
            GenericPractice(
                id=gp["id"],
                pa_id=gp.get("pa_id", data["id"]),
                title=gp.get("title", ""),
                text=gp.get("text", ""),
                related_achievements=[str(x) for x in gp.get("related_achievements", [])],
                notes=list(gp.get("notes", [])),
            )
            for gp in data.get("generic_practices", [])
        ],
        output_information_items=list(data.get("output_information_items", [])),
        source=_source_from_dict(data.get("source")),
    )


def information_item_from_dict(data: dict[str, Any]) -> InformationItem:
    return InformationItem(
        id=data["id"],
        name=data.get("name", ""),
        characteristics=list(data.get("characteristics", [])),
        notes=list(data.get("notes", [])),
        source=_source_from_dict(data.get("source")),
    )


def load_into(kb: AspiceKnowledgeBase, path: str | Path) -> AspiceKnowledgeBase:
    """将一个 ASPICE JSON 数据文件加载进既有知识库。"""
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    for raw in payload.get("processes", []):
        kb.processes.upsert(process_from_dict(raw))
    for raw in payload.get("base_practices", []):
        kb.base_practices.upsert(base_practice_from_dict(raw))
    for raw in payload.get("process_attributes", []):
        kb.process_attributes.upsert(process_attribute_from_dict(raw))
    for raw in payload.get("information_items", []):
        kb.information_items.upsert(information_item_from_dict(raw))
    for raw in payload.get("terminology", []):
        kb.terminology.upsert(term_from_dict(raw))
    for raw in payload.get("guidance", []):
        kb.guidance.upsert(informative_from_dict(raw))
    return kb


def load_aspice_knowledge_base(*paths: str | Path) -> AspiceKnowledgeBase:
    """从一个或多个 ASPICE JSON 数据文件构建知识库。"""
    kb = AspiceKnowledgeBase()
    for path in paths:
        load_into(kb, path)
    return kb


def save_aspice_knowledge_base(
    kb: AspiceKnowledgeBase,
    path: str | Path,
    *,
    standard: str = "Automotive SPICE",
    edition: str | None = "4.0",
    title: str = "",
    note: str = "",
) -> None:
    """将 ASPICE 知识库导出为 JSON 数据文件。"""
    payload: dict[str, Any] = {
        "standard": standard,
        "edition": edition,
        "title": title,
        "note": note,
        "processes": [asdict(p) for p in kb.processes.all()],
        "base_practices": [asdict(bp) for bp in kb.base_practices.all()],
        "process_attributes": [asdict(pa) for pa in kb.process_attributes.all()],
        "information_items": [asdict(ii) for ii in kb.information_items.all()],
        "terminology": [asdict(t) for t in kb.terminology.all()],
        "guidance": [asdict(g) for g in kb.guidance.all()],
    }
    Path(path).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
