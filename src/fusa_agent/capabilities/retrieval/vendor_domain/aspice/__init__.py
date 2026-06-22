"""Automotive SPICE（PAM/PRM）评估模型领域知识。

针对过程评估模型这类"非需求型"标准的二维结构（过程维度 + 能力维度）提供
专用数据模型与知识库；术语与指南复用通用领域库。
"""
from .knowledge import AspiceKnowledgeBase
from .loader import (
    load_aspice_knowledge_base,
    load_into,
    save_aspice_knowledge_base,
)
from .models import (
    Achievement,
    BasePractice,
    GenericPractice,
    InformationItem,
    Outcome,
    Process,
    ProcessAttribute,
)
from .stores import (
    BasePracticeStore,
    InformationItemStore,
    ProcessAttributeStore,
    ProcessStore,
)

__all__ = [
    "AspiceKnowledgeBase",
    "load_aspice_knowledge_base",
    "load_into",
    "save_aspice_knowledge_base",
    "Process",
    "Outcome",
    "BasePractice",
    "ProcessAttribute",
    "Achievement",
    "GenericPractice",
    "InformationItem",
    "ProcessStore",
    "BasePracticeStore",
    "ProcessAttributeStore",
    "InformationItemStore",
]
