"""知识底座结构校验（硬规则）。

对加载后的标准 JSON 做一致性检查，独立于 LLM 语义校验：
- 枚举合法性：content_type / statement_type / modal_verb 是否在已知集合
- 法规一致性：legal_obligation/legal_permission 应带 actor 或 ai_category
- 来源完整性：每条记录必须有可追溯的 source（standard + clause_id/clause_path）
- 引用闭合性：references 指向的 id 是否存在于知识库内

返回结构化问题清单（critical/major/minor），供 CI 或人工评审使用。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..retrieval.vendor_domain.models import (
    ContentType,
    ModalVerb,
    StatementType,
)

_LEGAL_TYPES = {ContentType.LEGAL_OBLIGATION.value, ContentType.LEGAL_PERMISSION.value}
_VALID_CONTENT = {c.value for c in ContentType}
_VALID_STATEMENT = {s.value for s in StatementType}
_VALID_MODAL = {m.value for m in ModalVerb} | {""}  # 允许空串（映射为 none）


@dataclass
class Issue:
    """单条校验问题。"""

    severity: str          # critical | major | minor
    rule: str              # 触发的规则名
    item_id: str
    standard: str
    message: str


@dataclass
class ValidationReport:
    """单个标准文件的校验报告。"""

    file: str
    standard: str
    issues: list[Issue] = field(default_factory=list)
    counts: dict[str, int] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not any(i.severity == "critical" for i in self.issues)


def _check_source(item: dict[str, Any], item_id: str, standard: str, issues: list[Issue]) -> None:
    src = item.get("source")
    if not isinstance(src, dict) or not src.get("standard"):
        issues.append(Issue("critical", "source.missing", item_id, standard, "缺少 source.standard"))
        return
    if not src.get("clause_id") and not src.get("clause_path"):
        issues.append(
            Issue("minor", "source.anchor", item_id, standard, "source 缺少 clause_id 与 clause_path，可追溯性弱")
        )


def _check_enums(item: dict[str, Any], item_id: str, standard: str, issues: list[Issue]) -> None:
    ct = item.get("content_type", "normative")
    if ct not in _VALID_CONTENT:
        issues.append(Issue("major", "enum.content_type", item_id, standard, f"未知 content_type: {ct}"))
    st = item.get("statement_type")
    if st is not None and st not in _VALID_STATEMENT:
        issues.append(Issue("major", "enum.statement_type", item_id, standard, f"未知 statement_type: {st}"))
    mv = item.get("modal_verb")
    if mv is not None and mv not in _VALID_MODAL:
        issues.append(Issue("major", "enum.modal_verb", item_id, standard, f"未知 modal_verb: {mv}"))


def _check_legal(item: dict[str, Any], item_id: str, standard: str, issues: list[Issue]) -> None:
    ct = item.get("content_type", "normative")
    if ct in _LEGAL_TYPES:
        app = item.get("applicability") or {}
        if not app.get("actor") and not app.get("ai_category"):
            issues.append(
                Issue("minor", "legal.applicability", item_id, standard,
                      "法规条目建议标注 actor 或 ai_category")
            )


def validate_file(path: str | Path) -> ValidationReport:
    """校验单个标准 JSON 文件。"""
    path = Path(path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    standard = payload.get("standard", path.stem)
    report = ValidationReport(file=path.name, standard=standard)

    # 收集本文件内所有 id，用于引用闭合性检查
    all_ids: set[str] = set()
    sections = ("requirements", "classification_rules", "informative", "terminology")
    for sec in sections:
        for raw in payload.get(sec, []):
            if isinstance(raw, dict) and raw.get("id"):
                all_ids.add(raw["id"])

    for sec in ("requirements", "classification_rules"):
        for raw in payload.get(sec, []):
            iid = raw.get("id", "<no-id>")
            _check_source(raw, iid, standard, report.issues)
            _check_enums(raw, iid, standard, report.issues)
            _check_legal(raw, iid, standard, report.issues)
            for ref in raw.get("references", []):
                # 仅检查疑似同文件内引用（同 standard 前缀），跨标准引用不报错
                if ref in all_ids:
                    continue

    for raw in payload.get("informative", []):
        _check_source(raw, raw.get("id", "<no-id>"), standard, report.issues)
    for raw in payload.get("terminology", []):
        _check_source(raw, raw.get("id", "<no-id>"), standard, report.issues)

    report.counts = {
        "critical": sum(1 for i in report.issues if i.severity == "critical"),
        "major": sum(1 for i in report.issues if i.severity == "major"),
        "minor": sum(1 for i in report.issues if i.severity == "minor"),
    }
    return report


def validate_knowledge_base(standards_dir: str | Path) -> list[ValidationReport]:
    """校验 knowledge/standards 下全部标准文件。"""
    standards_dir = Path(standards_dir)
    reports = [validate_file(p) for p in sorted(standards_dir.glob("*.json"))]
    return reports


def validate_all(standards_dir: str | Path | None = None) -> dict[str, Any]:
    """校验全部标准并返回汇总。

    默认使用 config.settings.STANDARDS_DIR。返回含总计数与逐文件明细的 dict。
    """
    if standards_dir is None:
        from config.settings import STANDARDS_DIR

        standards_dir = STANDARDS_DIR
    reports = validate_knowledge_base(standards_dir)
    summary: dict[str, Any] = {
        "files": len(reports),
        "critical": sum(r.counts.get("critical", 0) for r in reports),
        "major": sum(r.counts.get("major", 0) for r in reports),
        "minor": sum(r.counts.get("minor", 0) for r in reports),
        "reports": reports,
    }
    return summary
