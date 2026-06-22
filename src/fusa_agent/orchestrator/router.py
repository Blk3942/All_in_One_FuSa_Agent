"""编排层 —— 意图识别与技能路由（supervisor 模式骨架）。

当前为基于关键词的轻量路由占位；后续可替换为 LLM 意图识别 + LangGraph
多步骤工作流编排（例如「写安全计划并生成评审 PPT」拆解为
doc_generation -> ppt_generation 的串行流）。
"""
from __future__ import annotations

from typing import Any

from ..skills.base import Skill, SkillResult


def _load_skills() -> dict[str, Skill]:
    """按需加载已实现的技能（延迟导入，避免可选依赖在导入期报错）。"""
    skills: dict[str, Skill] = {}
    try:
        from ..skills.doc_generation.skill import DocGenerationSkill

        skills["doc_generation"] = DocGenerationSkill()
    except Exception as exc:  # noqa: BLE001
        print(f"[WARN] doc_generation 未就绪: {exc}")
    try:
        from ..skills.ppt_generation.skill import PptGenerationSkill

        skills["ppt_generation"] = PptGenerationSkill()
    except Exception as exc:  # noqa: BLE001
        print(f"[WARN] ppt_generation 未就绪: {exc}")
    return skills


# 关键词 -> 技能名（占位路由；后续替换为 LLM 意图识别）
_KEYWORDS = {
    "ppt": "ppt_generation",
    "幻灯": "ppt_generation",
    "汇报": "ppt_generation",
    "演示": "ppt_generation",
    "文档": "doc_generation",
    "文件": "doc_generation",
    "渲染": "doc_generation",
    "work-product": "doc_generation",
}


class Orchestrator:
    """技能路由编排器。"""

    def __init__(self) -> None:
        self.skills = _load_skills()

    def route(self, intent: str) -> str | None:
        """根据意图文本匹配技能名。"""
        text = intent.lower()
        for kw, skill_name in _KEYWORDS.items():
            if kw in text:
                return skill_name
        return None

    def run(self, skill_name: str, request: dict[str, Any]) -> SkillResult:
        skill = self.skills.get(skill_name)
        if skill is None:
            return SkillResult(
                skill=skill_name, ok=False, message=f"技能未就绪或不存在：{skill_name}"
            )
        return skill.run(request)
