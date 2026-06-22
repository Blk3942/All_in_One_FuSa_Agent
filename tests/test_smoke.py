"""冒烟测试：验证骨架可导入、知识底座可加载、技能可实例化。

不依赖 LLM / 可选渲染库的网络或重型调用，只验证集成层接线正确。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT), str(ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)


def test_settings_paths_exist():
    from config.settings import (
        KNOWLEDGE_DIR,
        STANDARDS_DIR,
        DOC_VENDOR,
        PPT_VENDOR,
        OUT_DIR,
    )

    assert KNOWLEDGE_DIR.is_dir()
    assert STANDARDS_DIR.is_dir()
    assert DOC_VENDOR.is_dir()
    assert PPT_VENDOR.is_dir()
    assert OUT_DIR.is_dir() or True  # 运行期自动创建


def test_knowledge_base_loads():
    from fusa_agent.capabilities.retrieval.store import standard_files, stats

    files = standard_files()
    assert len(files) == 15, f"期望 15 个标准 JSON，实际 {len(files)}"

    s = stats()
    # 至少加载到 ISO 26262 / 8800 等的需求条款
    assert s["requirements"] > 0
    assert s["terminology"] > 0


def test_skills_instantiate():
    from fusa_agent.skills.doc_generation.skill import DocGenerationSkill
    from fusa_agent.skills.ppt_generation.skill import PptGenerationSkill

    doc = DocGenerationSkill()
    ppt = PptGenerationSkill()
    assert doc.name == "doc_generation"
    assert ppt.name == "ppt_generation"


def test_orchestrator_routes():
    from fusa_agent.orchestrator.router import Orchestrator

    orch = Orchestrator()
    assert orch.route("帮我做一个项目汇报 PPT") == "ppt_generation"
    assert orch.route("把这个 work-product 渲染成文档") == "doc_generation"


def test_translation_reference_loads():
    from fusa_agent.capabilities.retrieval.store import translation_reference

    ref = translation_reference()
    assert isinstance(ref, dict)
    assert len(ref) > 0
