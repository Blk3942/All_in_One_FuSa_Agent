"""混合语义检索索引：TF-IDF（精确/稀疏） + bge-m3（语义/稠密）。

落地约定（对应需求）：
- 索引落在 knowledge/index/ ，记录模型版本元数据（meta.json）。
- 提供全量与增量两个入口：build_index() / add_to_index(items)。
- search() 融合稀疏分（条款号、术语精确）与稠密分（跨措辞、中英语义）。
- bge-m3 不可用时自动降级为纯 TF-IDF，骨架离线可跑；装好模型后重建即获语义。

可扩展性：
- 新增 knowledge -> add_to_index（仅编码新 chunk，老向量不动）。
- 换 embedding 模型 -> meta 的 model_version 改变，build_index 全量重建。
"""
from __future__ import annotations

import json
import pickle
from dataclasses import asdict
from pathlib import Path
from typing import Any

from config.settings import INDEX_DIR, STANDARDS_DIR
from .chunker import Chunk, chunk_standard_file
from .embedder import Embedder

_META = "meta.json"
_CHUNKS = "chunks.jsonl"
_DENSE = "dense.npy"
_TFIDF = "tfidf.pkl"


class HybridIndex:
    """TF-IDF + 稠密向量的混合索引。"""

    def __init__(self, index_dir: Path = INDEX_DIR, *, embedder: Embedder | None = None) -> None:
        self.dir = Path(index_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.embedder = embedder or Embedder()
        self.chunks: list[Chunk] = []
        self._dense = None          # np.ndarray (n, dim) | None
        self._tfidf_vectorizer = None
        self._tfidf_matrix = None   # scipy sparse (n, vocab)
        self.meta: dict[str, Any] = {}

    # ---------- 构建 ----------
    def build_index(self, chunks: list[Chunk] | None = None) -> dict[str, Any]:
        """全量构建（换模型 / 首次）。chunks 省略时扫描 knowledge/standards。"""
        if chunks is None:
            chunks = self._collect_all_chunks()
        self.chunks = list(chunks)
        self._fit_tfidf()
        self._encode_dense()
        self._write()
        return self.stats()

    def add_to_index(self, items: list[Chunk]) -> dict[str, Any]:
        """增量追加（新增 knowledge）。老向量不重算，仅编码新 chunk。

        注意：TF-IDF 词表会随语料增长，为保持稀疏分一致性，追加后重拟合
        TF-IDF（代价小，纯 CPU），稠密向量仅对新 chunk 编码后拼接。
        """
        import numpy as np

        if not items:
            return self.stats()
        self._ensure_loaded()

        # 稠密：只编码新增
        if self.embedder.backend_available():
            new_vecs = self.embedder.encode([c.text for c in items])
            if self._dense is None or len(self.chunks) == 0:
                self._dense = new_vecs
            else:
                self._dense = np.vstack([self._dense, new_vecs])

        self.chunks.extend(items)
        # 稀疏：重拟合（词表变化）
        self._fit_tfidf()
        self._write()
        return self.stats()

    # ---------- 检索 ----------
    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        alpha: float = 0.5,
        standard: str | None = None,
    ) -> list[dict[str, Any]]:
        """混合检索。alpha=稠密权重（0=纯TF-IDF，1=纯语义）。

        standard 给定时按来源标准过滤（精确定位场景）。
        返回 [{score, dense, sparse, chunk}] 降序。
        """
        import numpy as np

        self._ensure_loaded()
        if not self.chunks:
            return []

        sparse = self._sparse_scores(query)
        dense = self._dense_scores(query)
        # 无稠密后端则退化为纯 TF-IDF
        eff_alpha = alpha if dense is not None else 0.0
        dense_arr = dense if dense is not None else np.zeros(len(self.chunks), dtype="float32")
        combined = (1 - eff_alpha) * sparse + eff_alpha * dense_arr

        order = np.argsort(-combined)
        results: list[dict[str, Any]] = []
        for i in order:
            ch = self.chunks[i]
            if standard and ch.standard != standard:
                continue
            results.append(
                {
                    "score": float(combined[i]),
                    "dense": float(dense_arr[i]),
                    "sparse": float(sparse[i]),
                    "chunk": ch,
                }
            )
            if len(results) >= top_k:
                break
        return results

    # ---------- 内部 ----------
    def _collect_all_chunks(self) -> list[Chunk]:
        out: list[Chunk] = []
        for p in sorted(STANDARDS_DIR.glob("*.json")):
            out.extend(chunk_standard_file(p))
        return out

    def _fit_tfidf(self) -> None:
        from sklearn.feature_extraction.text import TfidfVectorizer

        texts = [c.index_text for c in self.chunks]
        # char n-gram 兼顾中英文（中文无空格分词），并保留词级
        self._tfidf_vectorizer = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(2, 4), min_df=1, max_features=50000
        )
        self._tfidf_matrix = self._tfidf_vectorizer.fit_transform(texts)

    def _encode_dense(self) -> None:
        if not self.embedder.backend_available():
            self._dense = None
            return
        self._dense = self.embedder.encode([c.text for c in self.chunks])

    def _sparse_scores(self, query: str):
        import numpy as np
        from sklearn.metrics.pairwise import linear_kernel

        if self._tfidf_vectorizer is None:
            return np.zeros(len(self.chunks), dtype="float32")
        qv = self._tfidf_vectorizer.transform([query])
        scores = linear_kernel(qv, self._tfidf_matrix).ravel()
        return scores.astype("float32")

    def _dense_scores(self, query: str):
        if self._dense is None or not self.embedder.backend_available():
            return None
        qv = self.embedder.encode([query], is_query=True)[0]
        return (self._dense @ qv).astype("float32")  # 已归一化，点积=余弦

    # ---------- 持久化 ----------
    def _write(self) -> None:
        import numpy as np

        (self.dir / _CHUNKS).write_text(
            "\n".join(json.dumps(asdict(c), ensure_ascii=False) for c in self.chunks),
            encoding="utf-8",
        )
        if self._dense is not None:
            np.save(self.dir / _DENSE, self._dense)
        elif (self.dir / _DENSE).exists():
            (self.dir / _DENSE).unlink()
        with open(self.dir / _TFIDF, "wb") as f:
            pickle.dump((self._tfidf_vectorizer, self._tfidf_matrix), f)

        self.meta = {
            "n_chunks": len(self.chunks),
            "dense_backend": self.embedder.backend_available(),
            "model_version": self.embedder.model_version,
            "dim": getattr(self.embedder, "dim", None),
            "tfidf": "char_wb(2,4)",
        }
        (self.dir / _META).write_text(
            json.dumps(self.meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _ensure_loaded(self) -> None:
        if self.chunks:
            return
        self.load()

    def load(self) -> bool:
        """从磁盘加载已有索引。无索引返回 False。"""
        import numpy as np

        cf = self.dir / _CHUNKS
        if not cf.exists():
            return False
        self.chunks = [
            Chunk(**json.loads(line)) for line in cf.read_text(encoding="utf-8").splitlines() if line
        ]
        if (self.dir / _DENSE).exists():
            self._dense = np.load(self.dir / _DENSE)
        if (self.dir / _TFIDF).exists():
            with open(self.dir / _TFIDF, "rb") as f:
                self._tfidf_vectorizer, self._tfidf_matrix = pickle.load(f)
        mf = self.dir / _META
        if mf.exists():
            self.meta = json.loads(mf.read_text(encoding="utf-8"))
        return True

    def needs_rebuild(self) -> bool:
        """索引模型版本与当前 embedder 不一致时，应全量重建。"""
        return self.meta.get("model_version") != self.embedder.model_version

    def stats(self) -> dict[str, Any]:
        return {
            "n_chunks": len(self.chunks),
            "dense_backend": self.embedder.backend_available(),
            "model_version": self.embedder.model_version,
            "index_dir": str(self.dir),
        }
