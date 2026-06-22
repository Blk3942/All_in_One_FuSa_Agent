"""知识检索能力 —— 平台统一的标准知识库访问入口。

复用 fusa_standard_tool 的领域加载器（vendor_domain），把 knowledge/standards
下的全部标准 JSON 一次性聚合为一个 StandardKnowledgeBase，供所有技能共享。

当前提供精确检索（按 requirement_id / 术语 / 关键词）。语义检索（向量库）
作为后续增量：在 knowledge/index 下构建索引后于此处接入，对外接口不变。
"""
from __future__ import annotations

import functools
from pathlib import Path
from typing import Any

from config.settings import STANDARDS_DIR, TRANSLATION_DIR

from .vendor_domain.knowledge import StandardKnowledgeBase
from .vendor_domain.loader import load_into


def standard_files() -> list[Path]:
    """knowledge/standards 下的全部标准 JSON。"""
    return sorted(STANDARDS_DIR.glob("*.json"))


@functools.lru_cache(maxsize=1)
def get_knowledge_base() -> StandardKnowledgeBase:
    """加载并缓存全部标准为统一知识库（进程级单例）。"""
    kb = StandardKnowledgeBase()
    for path in standard_files():
        try:
            load_into(kb, path)
        except Exception as exc:  # noqa: BLE001 - 单个标准损坏不应阻断整体
            print(f"[WARN] 跳过无法加载的标准 {path.name}: {exc}")
    return kb


def context_for(requirement_id: str) -> dict[str, Any]:
    """取某条要求的完整上下文（要求本体 + 资料 + 术语 + 引用）。"""
    return get_knowledge_base().context_for(requirement_id)


def search_terms(name: str) -> list[Any]:
    """跨标准术语查找。"""
    return get_knowledge_base().terminology.lookup(name)


def translation_reference() -> dict[str, Any]:
    """中文翻译参考库（情态/句式/术语映射）。"""
    import json

    path = TRANSLATION_DIR / "chinese_standard_translation_reference.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def stats() -> dict[str, int]:
    """知识库规模概览。"""
    kb = get_knowledge_base()
    return {
        "standard_files": len(standard_files()),
        "requirements": len(kb.requirements.all()),
        "informative": len(kb.informative.all()),
        "terminology": len(kb.terminology.all()),
        "drafting_patterns": len(kb.drafting.all()),
    }


# ---------- 语义检索（混合：TF-IDF + bge-m3）----------

@functools.lru_cache(maxsize=1)
def get_index():
    """加载已构建的混合索引（进程级单例）。索引不存在时返回未加载实例。"""
    from .index import HybridIndex

    idx = HybridIndex()
    idx.load()
    return idx


def build_index() -> dict[str, Any]:
    """全量构建索引（首次 / 换模型）。扫描 knowledge/standards 全部 chunk。"""
    from .index import HybridIndex

    get_index.cache_clear()
    idx = HybridIndex()
    result = idx.build_index()
    get_index.cache_clear()
    return result


def search(query: str, *, top_k: int = 5, alpha: float = 0.5,
           standard: str | None = None) -> list[dict[str, Any]]:
    """混合语义检索。alpha=稠密权重（0=纯关键词，1=纯语义）。

    供所有技能复用的统一检索入口。索引缺失时返回空列表（提示先 build_index）。
    """
    idx = get_index()
    if not idx.chunks:
        return []
    return idx.search(query, top_k=top_k, alpha=alpha, standard=standard)
