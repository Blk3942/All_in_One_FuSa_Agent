"""一次性脚本：从 桌面/BRAND/ 提取各公司 logo 到项目 assets，统一命名并适度缩放。

来源：C:/Users/<user>/Desktop/BRAND/<公司>/logo/*.png（中文文件名）
产物：assets/ppt_themes/logos/<brand>_<variant>.png（透明底）

命名规范（renderer 的 brand.logo 字段引用）：
  CATARC    蓝色.png → catarc_blue.png   黑.png → catarc_black.png
  IQ        原色.png → iq_color.png       黑白.png → iq_mono.png
  SenseAuto 原色.png → senseauto_color.png
  SGS       SGS_Logo.png → sgs_color.png

超大 logo（如 IQ 4000×4000）等比缩到最长边 ≤ MAX_EDGE，控制嵌入体积。
重跑幂等（覆盖）。运行：python scripts/import_brand_logos.py
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image

MAX_EDGE = 640  # 最长边像素上限

# 桌面 BRAND 目录（兼容不同用户名）
SRC_ROOT = Path(os.path.expanduser("~")) / "Desktop" / "BRAND"
OUT = Path(__file__).resolve().parents[1] / "assets" / "ppt_themes" / "logos"

# (源公司目录, 源文件名, 目标文件名)
MAPPING = [
    ("CATARC", "蓝色.png", "catarc_blue.png"),
    ("CATARC", "黑.png", "catarc_black.png"),
    ("IQ", "原色.png", "iq_color.png"),
    ("IQ", "黑白.png", "iq_mono.png"),
    ("SenseAuto", "原色.png", "senseauto_color.png"),
    ("SGS", "SGS_Logo.png", "sgs_color.png"),
]

# 需要额外生成「白色剪影版」的 logo（供深色主题使用，原版在深底上对比不足）
# 目标名 <stem>_white.png；保留 alpha，RGB 全置白。
WHITE_VARIANTS = [
    "catarc_blue.png",
    "iq_color.png",
    "senseauto_color.png",
    "sgs_color.png",
]


def _downscale(img: Image.Image) -> Image.Image:
    longest = max(img.size)
    if longest <= MAX_EDGE:
        return img
    scale = MAX_EDGE / longest
    new = (round(img.width * scale), round(img.height * scale))
    return img.resize(new, Image.LANCZOS)


def _white_silhouette(img: Image.Image) -> Image.Image:
    """保留 alpha，RGB 全置白——用于深底主题的 logo 可见性。"""
    alpha = img.getchannel("A")
    white = Image.new("RGBA", img.size, (255, 255, 255, 0))
    white.putalpha(alpha)
    return white


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if not SRC_ROOT.exists():
        raise SystemExit(f"未找到 BRAND 源目录：{SRC_ROOT}")
    done, missing = [], []
    for company, src_name, dst_name in MAPPING:
        src = SRC_ROOT / company / "logo" / src_name
        if not src.exists():
            missing.append(str(src))
            continue
        img = Image.open(src).convert("RGBA")
        img = _downscale(img)
        img.save(OUT / dst_name)
        done.append(f"{company}/{src_name} -> {dst_name} {img.size}")
        # 白色剪影版（深底主题用）
        if dst_name in WHITE_VARIANTS:
            stem = dst_name.rsplit(".", 1)[0]
            white_name = f"{stem}_white.png"
            _white_silhouette(img).save(OUT / white_name)
            done.append(f"  └ 白色剪影 -> {white_name}")
    print(f"提取 {len(done)} 个 logo -> {OUT}")
    for d in done:
        print("  ", d)
    if missing:
        print("缺失（跳过）：")
        for m in missing:
            print("  ", m)


if __name__ == "__main__":
    main()
