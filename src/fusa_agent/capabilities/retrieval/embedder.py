"""Embedding 后端（单点封装，换模型只改这里）。

设计：
- 统一接口 Embedder.encode(texts) -> np.ndarray (n, dim)，已 L2 归一化（点积=余弦）。
- 默认后端 bge-m3（sentence-transformers）；未安装时 available()=False，
  由上层混合检索优雅降级为纯 TF-IDF，保证骨架离线即可跑。
- model_name / model_version 暴露给索引做元数据打标，换模型即触发重建。

可扩展性要点：新增/更换模型只改 _DEFAULT_MODEL 或传入 model_name；
chunk 编码彼此独立，新增 knowledge 走增量编码，无需重算全量。
"""
from __future__ import annotations

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy as np

# 默认模型：bge-m3（中英双语，非对称检索友好）
_DEFAULT_MODEL = os.environ.get("FUSA_EMBED_MODEL", "BAAI/bge-m3")


class Embedder:
    """稠密向量编码器（懒加载模型）。"""

    def __init__(self, model_name: str = _DEFAULT_MODEL) -> None:
        self.model_name = model_name
        self._model = None
        self._dim: int | None = None

    # --- 能力探测 ---
    @staticmethod
    def backend_available() -> bool:
        """稠密后端是否可用（不缓存：尊重运行期环境变量切换）。

        FUSA_DISABLE_DENSE=1 时强制关闭（测试/CI 走纯 TF-IDF，不加载模型）。
        否则探测 sentence-transformers（模型权重首次会按需下载）。
        """
        if os.environ.get("FUSA_DISABLE_DENSE", "").strip() in ("1", "true", "True"):
            return False
        try:
            import sentence_transformers  # noqa: F401

            return True
        except Exception:
            return False

    def _ensure_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
            # 兼容新旧 sentence-transformers：方法在新版改名为 get_embedding_dimension
            get_dim = getattr(
                self._model, "get_embedding_dimension", None
            ) or self._model.get_sentence_embedding_dimension
            self._dim = int(get_dim())
        return self._model

    @property
    def model_version(self) -> str:
        """用于索引元数据：后端 + 模型名，换任一即触发重建。"""
        try:
            import sentence_transformers as st

            ver = st.__version__
        except Exception:
            ver = "none"
        return f"sentence-transformers=={ver}|{self.model_name}"

    @property
    def dim(self) -> int | None:
        return self._dim

    def encode(self, texts: list[str], *, is_query: bool = False) -> "np.ndarray":
        """编码为 L2 归一化向量。is_query 仅为对称接口预留（bge-m3 无需前缀）。"""
        import numpy as np

        if not texts:
            return np.zeros((0, self._dim or 1024), dtype="float32")
        model = self._ensure_model()
        vecs = model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=len(texts) > 256,
        )
        return vecs.astype("float32")
