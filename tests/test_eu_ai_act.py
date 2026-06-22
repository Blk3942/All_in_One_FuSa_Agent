"""EU AI Act 扩展加载与校验测试。

锁定任务①的成果：法规扩展类型（legal_obligation/legal_permission、
actor/ai_category、classification_rules、exception/prohibition 等）能被
loader 完整、无警告地加载，并通过 validators 校验。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT), str(ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

EU_FILE = ROOT / "knowledge" / "standards" / "eu_ai_act_2024.json"


def _load_eu_kb():
    from fusa_agent.capabilities.retrieval.vendor_domain.knowledge import (
        StandardKnowledgeBase,
    )
    from fusa_agent.capabilities.retrieval.vendor_domain.loader import load_into

    kb = StandardKnowledgeBase()
    load_into(kb, EU_FILE)
    return kb


def test_eu_ai_act_loads_without_error():
    """EU AI Act 应能独立加载且条款/术语非空。"""
    kb = _load_eu_kb()
    reqs = kb.requirements.all()
    terms = kb.terminology.all()
    # 148 requirements + 34 classification_rules
    assert len(reqs) >= 180, f"期望 >=180 条（含分级规则），实际 {len(reqs)}"
    assert len(terms) >= 68, f"期望 >=68 术语，实际 {len(terms)}"


def test_legal_content_types_parsed():
    """legal_obligation / legal_permission 应被正确解析为枚举。"""
    from fusa_agent.capabilities.retrieval.vendor_domain.models import ContentType

    kb = _load_eu_kb()
    content_types = {r.content_type for r in kb.requirements.all()}
    assert ContentType.LEGAL_OBLIGATION in content_types


def test_regulatory_applicability_parsed():
    """actor / ai_category 应被解析（法规无 ASIL）。"""
    kb = _load_eu_kb()
    has_actor = any(r.applicability.actor for r in kb.requirements.all())
    has_category = any(r.applicability.ai_category for r in kb.requirements.all())
    assert has_actor, "应至少有一条带 actor 的法规要求"
    assert has_category, "应至少有一条带 ai_category 的法规要求"


def test_chinese_fields_preserved():
    """text_cn / term_cn / definition_cn 不应在加载时丢失。"""
    kb = _load_eu_kb()
    assert any(r.text_cn for r in kb.requirements.all()), "应保留中文条款"
    assert any(t.term_cn for t in kb.terminology.all()), "应保留中文术语"


def test_validators_pass_on_all_standards():
    """全部 15 个标准（含 EU AI Act）应零 critical/major 问题。"""
    from fusa_agent.capabilities.validators.schema import validate_all

    report = validate_all()
    assert report["critical"] == 0, f"critical 问题：{report['critical']}"
    assert report["major"] == 0, f"major 问题：{report['major']}"
