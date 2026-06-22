"""pytest 全局配置。

默认让测试走纯 TF-IDF 路径（不加载 bge-m3 模型），保证测试秒级、离线、
与是否安装模型无关。需要真正验证稠密语义检索时，用：

    pytest -m slow                       # 只跑依赖模型的慢测试
    FUSA_RUN_DENSE=1 pytest -m slow      # 同上（显式允许加载模型）

设计：
- 在任何 fusa_agent 模块导入前设好 FUSA_DISABLE_DENSE，确保 backend 探测走降级路径。
- 标记为 @pytest.mark.slow 的用例默认跳过，除非显式 `-m slow` 选中。
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT), str(ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

# 默认禁用稠密后端：测试不加载模型。FUSA_RUN_DENSE=1 时解除。
if os.environ.get("FUSA_RUN_DENSE", "").strip() not in ("1", "true", "True"):
    os.environ["FUSA_DISABLE_DENSE"] = "1"


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers", "slow: 依赖 bge-m3 模型加载的测试（默认跳过，用 -m slow 运行）"
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """未显式选择 slow 时，跳过 slow 用例。"""
    selected = config.getoption("-m")
    if "slow" in selected:
        return  # 用户显式要求跑 slow
    skip_slow = pytest.mark.skip(reason="默认跳过模型加载测试；用 -m slow 运行")
    for item in items:
        if "slow" in item.keywords:
            item.add_marker(skip_slow)
