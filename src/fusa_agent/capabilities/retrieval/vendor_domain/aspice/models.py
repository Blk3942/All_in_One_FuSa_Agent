"""Automotive SPICE（PAM/PRM）评估模型的数据模型。

ASPICE 不是"规范性需求型"标准，而是过程评估模型（PAM）+ 过程参考模型（PRM），
内容是二维的：

- 过程维度（PRM）：过程组 → 过程（目的/Outcomes）→ Base Practice → 输出信息项；
- 能力维度：能力等级 CL0–5 → 过程属性（PA）→ Achievements → Generic Practice（GP）。

本模块复用上层 ``models.SourceRef`` 作为来源锚点；术语与指南分别复用
``TerminologyStore`` / ``InformativeStore``。
"""
from __future__ import annotations

from dataclasses import dataclass, field

from ..models import SourceRef


@dataclass
class Outcome:
    """过程结果（Process outcome）：过程成功执行后可观察到的成果。"""

    id: str   # 过程内序号，如 "1"
    text: str


@dataclass
class Process:
    """过程参考模型中的一个过程（如 SYS.2）。"""

    id: str            # 过程标识，如 "SYS.2"
    name: str          # 过程名，如 "System Requirements Analysis"
    group: str         # 过程组缩写，如 "SYS"
    group_name: str    # 过程组全称
    category: str      # primary | supporting | organizational
    purpose: str
    outcomes: list[Outcome] = field(default_factory=list)
    output_information_items: list[str] = field(default_factory=list)  # 过程级输出信息项 id
    source: SourceRef | None = None


@dataclass
class BasePractice:
    """L1 性能指标——基础实践（Base Practice，如 SYS.2.BP1）。

    BP 是评估指标而非 ``shall`` 需求；通过 ``related_outcomes`` 映射到过程结果。
    """

    id: str            # 如 "SYS.2.BP1"
    process_id: str    # 所属过程 id，如 "SYS.2"
    title: str         # BP 粗体标题
    text: str
    related_outcomes: list[str] = field(default_factory=list)       # 覆盖的 outcome id
    output_information_items: list[str] = field(default_factory=list)  # 输出信息项 id
    notes: list[str] = field(default_factory=list)
    source: SourceRef | None = None


@dataclass
class Achievement:
    """过程属性达成项（Process attribute achievement）。"""

    id: str   # PA 内序号，如 "1"
    text: str


@dataclass
class GenericPractice:
    """通用实践（Generic Practice，如 GP 2.1.1），是能力维度的评估指标。"""

    id: str            # 如 "GP 2.1.1"
    pa_id: str         # 所属过程属性 id，如 "PA 2.1"
    title: str
    text: str
    related_achievements: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class ProcessAttribute:
    """过程属性（Process Attribute，如 PA 2.1），归属某能力等级。"""

    id: str                 # 如 "PA 2.1"
    capability_level: int   # 0..5
    name: str
    scope: str
    achievements: list[Achievement] = field(default_factory=list)
    generic_practices: list[GenericPractice] = field(default_factory=list)
    output_information_items: list[str] = field(default_factory=list)
    source: SourceRef | None = None


@dataclass
class InformationItem:
    """输出信息项特征（Annex B，如 13-25 Verification results）。

    可复用型目录：同一信息项可被多个过程/PA 引用为输出证据。
    """

    id: str            # 如 "13-25"
    name: str          # 如 "Verification results"
    characteristics: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    source: SourceRef | None = None
