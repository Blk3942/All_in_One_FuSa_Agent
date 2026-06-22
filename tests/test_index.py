"""混合语义检索索引测试。

锁定任务②成果：chunk 切分、索引构建（全量/增量）、混合检索、
模型版本元数据、稠密后端降级。

默认快速、离线：conftest 设 FUSA_DISABLE_DENSE=1，全部走纯 TF-IDF，不加载模型。
真正验证 bge-m3 稠密路径的用例标 @pytest.mark.slow，需 `pytest -m slow` 触发。
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT), str(ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)


def _tmp_index(tmp_path):
    from fusa_agent.capabilities.retrieval.index import HybridIndex

    return HybridIndex(index_dir=tmp_path)


def test_chunker_covers_all_kinds():
    """chunk 应覆盖 requirement / term / informative，并带稳定锚点。"""
    from fusa_agent.capabilities.retrieval.chunker import chunk_standard_file
    from config.settings import STANDARDS_DIR

    chunks = chunk_standard_file(STANDARDS_DIR / "iso_26262-3_2018.json")
    assert chunks, "26262-3 应产出 chunk"
    kinds = {c.kind for c in chunks}
    assert "requirement" in kinds
    # 每个 chunk 都有稳定 chunk_id 与非空检索文本
    assert all(c.chunk_id and c.index_text.strip() for c in chunks)


def test_build_and_search(tmp_path):
    """全量构建后能检索到语义相关条款。"""
    idx = _tmp_index(tmp_path)
    stats = idx.build_index()
    assert stats["n_chunks"] > 100

    results = idx.search("robustness of the system", top_k=3)
    assert results, "应返回检索结果"
    # robustness 应命中含该词的条款/术语
    assert any("robust" in r["chunk"].text.lower() for r in results)


def test_standard_filter(tmp_path):
    """standard 过滤应只返回该来源标准的 chunk。"""
    idx = _tmp_index(tmp_path)
    idx.build_index()
    results = idx.search("hazard analysis", top_k=5, standard="ISO 26262-3")
    assert results
    assert all(r["chunk"].standard == "ISO 26262-3" for r in results)


def test_incremental_add(tmp_path):
    """增量入索引：chunk 数应增加，老数据保留。"""
    from fusa_agent.capabilities.retrieval.chunker import Chunk

    idx = _tmp_index(tmp_path)
    idx.build_index()
    before = len(idx.chunks)

    new = Chunk(
        chunk_id="TEST-001",
        text="The system shall provide a fallback safe state on sensor failure.",
        kind="requirement",
        standard="TEST-STD",
        anchor="TEST-STD#1.1",
    )
    idx.add_to_index([new])
    assert len(idx.chunks) == before + 1
    # 新增内容可被检索到
    hits = idx.search("fallback safe state", top_k=3, standard="TEST-STD")
    assert any(h["chunk"].chunk_id == "TEST-001" for h in hits)


def test_model_version_metadata(tmp_path):
    """索引应记录模型版本元数据，并能据此判断是否需重建。"""
    idx = _tmp_index(tmp_path)
    idx.build_index()
    assert "model_version" in idx.meta
    # 同一 embedder 不应触发重建
    assert idx.needs_rebuild() is False


def test_graceful_degradation_without_bge(tmp_path):
    """稠密后端关闭时应降级为纯 TF-IDF，检索仍可用。

    默认测试环境 conftest 已设 FUSA_DISABLE_DENSE=1，故走降级路径。
    """
    idx = _tmp_index(tmp_path)
    stats = idx.build_index()
    assert stats["dense_backend"] is False
    results = idx.search("quality management system", top_k=3, alpha=0.5)
    assert isinstance(results, list)


@pytest.mark.slow
def test_dense_cross_lingual_recall(tmp_path, monkeypatch):
    """[slow] bge-m3 稠密路径：纯中文查询应能语义命中英文条款。

    仅在 `pytest -m slow`（或 FUSA_RUN_DENSE=1）时运行，会加载 ~2GB 模型。
    """
    monkeypatch.delenv("FUSA_DISABLE_DENSE", raising=False)
    from fusa_agent.capabilities.retrieval.embedder import Embedder

    if not Embedder.backend_available():
        pytest.skip("sentence-transformers / bge-m3 不可用")

    idx = _tmp_index(tmp_path)
    stats = idx.build_index()
    assert stats["dense_backend"] is True

    # 纯中文查询，目标条款是英文（字面无重叠，只能靠语义）
    results = idx.search("训练数据要有代表性", top_k=5, alpha=0.8)
    assert results
    # 应命中 training data 相关条款，且主要由稠密分贡献
    top = results[0]
    assert top["dense"] > top["sparse"], "跨语言命中应主要来自稠密语义分"
    assert any("training data" in r["chunk"].text.lower() for r in results)
