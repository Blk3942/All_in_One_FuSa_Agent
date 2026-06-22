"""一次性脚本：把页 15 的 8800×AI/ML 质量体系融合图「保真重绘」为 CATARC 深蓝品牌色。

做法：不改动任何几何/文字/连线，只按颜色族重映射调色板——
原图各语义色 → CATARC 同类蓝色分层，使配图与深蓝主题统一。

源色族（取自原图调色板）→ 目标 CATARC 色：
  浅蓝流程块 #DEEBF7 族   → #E5ECF6（CATARC primary_light，略加深边界感）
  绿色安全分析 #92D050      → #4567A2（CATARC 钢蓝，安全分析强调）
  黄色批注 #FFF2CC/#FFFF00  → #CBD8EA（淡蓝灰，弱化为同色系批注）
  红色 AI 路径连线          → #0D3873（CATARC 主色，突出 AI 主线）
  黑色文字/线               → #15203A（CATARC 蓝调近黑，柔和不刺眼）
  白色背景                  → 保留

输入：data/work-products/ppt/media/quality_fusion_diagram.png
输出：assets/ppt_themes/media/quality_fusion_catarc.png
重跑幂等。运行：python scripts/recolor_fusion_diagram.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "work-products" / "ppt" / "media" / "quality_fusion_diagram.png"
OUT = ROOT / "assets" / "ppt_themes" / "media" / "quality_fusion_catarc.png"

# (源色中心 RGB, 容差, 目标 RGB)；按列表顺序优先匹配
# 关键：所有「含文字的填充块」都映射到浅蓝色调，保证原黑色文字依旧可读。
RULES = [
    # 红色 AI 路径连线（细线无文字）→ CATARC 主色，作为 AI 主线强调
    ((200, 40, 40), 90, (13, 56, 115)),
    # 绿色安全分析块（含文字）→ 浅钢蓝填充（深字可读，仍区别于普通流程块）
    ((146, 208, 80), 80, (201, 214, 234)),
    # 纯黄高亮（含文字）→ 淡蓝
    ((255, 255, 0), 60, (220, 230, 244)),
    # 浅黄批注 #FFF2CC（含文字）→ 极淡蓝
    ((255, 242, 204), 40, (234, 240, 248)),
]

# 浅蓝流程块族（多个相近浅蓝）统一目标
LIGHT_BLUE_TARGET = (229, 236, 246)   # #E5ECF6


def _recolor(arr: np.ndarray) -> np.ndarray:
    rgb = arr[:, :, :3].astype(np.int16)
    out = arr.copy()
    assigned = np.zeros(arr.shape[:2], dtype=bool)

    # 1) 规则色族
    for center, tol, target in RULES:
        c = np.array(center, dtype=np.int16)
        dist = np.abs(rgb - c).sum(axis=2)
        mask = (dist <= tol) & (~assigned)
        out[mask, 0], out[mask, 1], out[mask, 2] = target
        assigned |= mask

    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]

    # 2) 浅蓝流程块族：偏蓝且整体偏亮（B≥R，且较亮，蓝绿接近）
    light_blue = (~assigned) & (b >= r) & (b > 150) & (np.abs(g - b) < 45) & (r > 120)
    out[light_blue, 0], out[light_blue, 1], out[light_blue, 2] = LIGHT_BLUE_TARGET
    assigned |= light_blue

    # 3) 近黑文字/线（低亮度）→ CATARC 蓝调近黑
    dark = (~assigned) & (r < 90) & (g < 90) & (b < 90)
    out[dark, 0], out[dark, 1], out[dark, 2] = (21, 32, 58)
    assigned |= dark

    # 4) 近白背景保留；其余中性灰偏蓝化一点点（轻微）
    nearwhite = (~assigned) & (r > 235) & (g > 235) & (b > 235)
    assigned |= nearwhite
    # 剩余（边框灰等）→ CATARC 浅分隔线，保持层次
    rest = ~assigned
    out[rest, 0], out[rest, 1], out[rest, 2] = (210, 220, 234)
    return out


def main() -> None:
    if not SRC.exists():
        raise SystemExit(f"源图不存在：{SRC}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(SRC).convert("RGBA")
    arr = np.array(im)
    out = _recolor(arr)
    Image.fromarray(out, "RGBA").save(OUT)
    print(f"重绘完成 -> {OUT}  尺寸 {im.size}")


if __name__ == "__main__":
    main()
