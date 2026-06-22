"""技能抽象基类。

所有技能（标准编写/校验、文档生成、PPT 生成、工具开发）统一实现该接口：
输入需求 -> 调用共享能力 -> 产出 + 可追溯性记录。

设计原则：
- 技能不直接持有知识，统一通过 capabilities 访问知识底座（唯一真相源）。
- 每次产出都返回 SkillResult，内含产物路径与可追溯性记录（输出 ↔ 条款 ↔ 经验来源）。
"""
from __future__ import annotations

import abc
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class TraceLink:
    """单条可追溯性记录：某产物片段引用了哪个标准条款 / 经验来源。"""

    output_ref: str                      # 产物内的定位（章节/段落/单元格）
    standard_clause: str | None = None   # 引用的标准条款，如 "ISO 26262-3:2018 第6.4.1条"
    experience_ref: str | None = None    # 引用的经验来源（历史 HARA/FMEA/评审意见 ID）
    note: str = ""


@dataclass
class SkillResult:
    """技能执行结果。"""

    skill: str
    ok: bool
    outputs: list[Path] = field(default_factory=list)   # 产物文件路径（位于 out/）
    traces: list[TraceLink] = field(default_factory=list)
    message: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


class Skill(abc.ABC):
    """技能基类。子类实现 name / description / run。"""

    name: str = "skill"
    description: str = ""

    def __init__(self, *, out_dir: Path | None = None) -> None:
        from config.settings import OUT_DIR

        self.out_dir = Path(out_dir) if out_dir else OUT_DIR
        self.out_dir.mkdir(parents=True, exist_ok=True)

    @abc.abstractmethod
    def run(self, request: dict[str, Any]) -> SkillResult:
        """执行技能。request 为结构化输入，返回 SkillResult。"""
        raise NotImplementedError

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Skill {self.name}>"
